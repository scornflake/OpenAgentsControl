"""Batch inference utility for offline evaluation on SFT test JSONL data.

What this module does:
- Reads a line-delimited JSON file passed via ``--test``.
- Expects each row to be an object with a ``messages`` array in chat format
  (role/content dicts, typically from the SFT data pipeline).
- For each example, builds the prompt by dropping the final assistant turn if
  it exists (so generation is conditioned on prior context only).
- Calls an OpenAI-compatible Chat Completions endpoint and collects one reply.
- Writes a JSON array with ``id``, ``ticket``, ``gold``, and ``generated`` to
  ``<output-dir>/<model-name>.json``.

Input/output assumptions:
- Input: JSONL test set, commonly
  ``data/experiments/<exp>/sft/test.jsonl``.
- Output default: if ``--test`` matches the expected ``.../sft/test.jsonl``
  shape, output goes to ``data/experiments/<exp>/artifacts/generations/``.
- Output override: pass ``--output-dir`` to write elsewhere.

Runtime/API requirements:
- Python package dependency: ``openai`` (imported at runtime in ``main()``).
- API auth: ``OPENAI_API_KEY`` env var or explicit ``--api-key``.
- API endpoint: ``OPENAI_BASE_URL`` env var or explicit ``--base-url``
  (defaults to ``https://api.openai.com/v1``).
- Required CLI arg: ``--model`` (server/model identifier).

Configuration files required:
- None. This script does not read repository YAML/TOML/JSON config files for
  behavior. It is configured only by CLI arguments, environment variables, and
  the structure/content of the provided ``--test`` JSONL file.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import secrets
import threading
import time
from pathlib import Path
from typing import Any

from training.openai_endpoints import completion_token_limit_kwargs
from training.platinum_store import default_platinum_path, is_platinum_excluded, load_platinum
from training.train.hf_inference import generate_reply_from_messages, load_hf_model_and_tokenizer

LOCAL_HF_COMPLETION_TOKENS_PARAM = "local_hf"

# Stage 10 local merged-HF: cap thread pool (single GPU; lock serializes inference).
MERGED_HF_GENERATION_PARALLEL_DEFAULT = 2
MERGED_HF_GENERATION_PARALLEL_MAX = 2
# Match stage 9 web chat defaults (`chat_local._run_hf_web`).
MERGED_HF_REPETITION_PENALTY_DEFAULT = 1.15
MERGED_HF_TOP_P_DEFAULT = 0.9

GENERATION_SCHEMA_VERSION = 3
GENERATION_CACHE_VERSION = 1
GENERATION_REQUIRED_KEYS = (
    "schema_version",
    "id",
    "ticket",
    "gold",
    "generated",
    "ticket_id",
    "comment_idx",
    "dataset_name",
    "evaluation_id",
    "model_name",
    "prompt_hash",
    "gold_source",
)


def generation_cache_key(
    *,
    prompt_hash: str,
    model: str,
    temperature: float,
    max_tokens: int,
    completion_tokens_param: str,
    enable_thinking: bool,
    repetition_penalty: float | None = None,
    top_p: float | None = None,
) -> str:
    payload: dict[str, Any] = {
        "v": GENERATION_CACHE_VERSION,
        "prompt_hash": prompt_hash,
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "ctp": completion_tokens_param,
        "enable_thinking": enable_thinking,
    }
    if repetition_penalty is not None:
        payload["repetition_penalty"] = repetition_penalty
    if top_p is not None:
        payload["top_p"] = top_p
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def read_generation_cache(cache_dir: Path, key: str) -> str | None:
    path = cache_dir / key[:2] / f"{key}.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    reply = data.get("reply")
    return reply if isinstance(reply, str) else None


def write_generation_cache(cache_dir: Path, key: str, reply: str) -> None:
    path = cache_dir / key[:2] / f"{key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{secrets.token_hex(8)}.tmp"
    try:
        tmp.write_text(json.dumps({"reply": reply}, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def generate_reply(
    client: Any,
    model: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int,
    temperature: float,
    completion_tokens_param: str = "max_tokens",
    enable_thinking: bool = False,
) -> str:
    tok = completion_token_limit_kwargs(max_tokens, completion_tokens_param)
    # OpenAI-compatible thinking transport belongs to the endpoint/request layer.
    # If future endpoints need chat_template_kwargs or another shape, adapt it here
    # (or in endpoint definitions), not in experiment training_config.yaml.
    request_kwargs: dict[str, Any] = {}
    if enable_thinking:
        request_kwargs["extra_body"] = {"enable_thinking": True}
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        **tok,
        **request_kwargs,
    )
    choice = resp.choices[0].message
    content = choice.content
    return (content or "").strip()


def eval_ticket_text(example: dict[str, Any]) -> str:
    """Human-readable context for judging: prefer ticket_prompt, else all non-system pre-assistant content."""
    if "ticket_prompt" in example and isinstance(example["ticket_prompt"], str) and example["ticket_prompt"].strip():
        return example["ticket_prompt"].strip()
    msgs = example.get("messages")
    if not isinstance(msgs, list):
        return ""
    parts: list[str] = []
    for m in msgs:
        if not isinstance(m, dict):
            continue
        if m.get("role") == "assistant":
            break
        if m.get("role") == "system":
            continue
        c = m.get("content")
        if isinstance(c, str) and c.strip():
            parts.append(c.strip())
    return "\n\n".join(parts)


def gold_text(example: dict[str, Any]) -> str:
    msgs = example.get("messages")
    if not isinstance(msgs, list):
        return ""
    for i in range(len(msgs) - 1, -1, -1):
        m = msgs[i]
        if isinstance(m, dict) and m.get("role") == "assistant":
            c = m.get("content")
            return (c or "").strip() if isinstance(c, str) else ""
    return ""


def validate_generation_row(row: dict[str, Any]) -> None:
    for k in GENERATION_REQUIRED_KEYS:
        if k not in row:
            raise ValueError(f"missing generation field: {k}")
    if row.get("schema_version") != GENERATION_SCHEMA_VERSION:
        raise ValueError(f"invalid schema_version: {row.get('schema_version')!r}")
    if not isinstance(row.get("id"), int):
        raise ValueError("id must be int")
    for k in ("ticket", "gold", "generated", "dataset_name", "evaluation_id", "model_name", "prompt_hash", "gold_source"):
        if not isinstance(row.get(k), str):
            raise ValueError(f"{k} must be str")
    if row.get("gold_source") not in ("sft", "platinum"):
        raise ValueError("gold_source must be 'sft' or 'platinum'")
    if row.get("ticket_id") is not None and not isinstance(row.get("ticket_id"), int):
        raise ValueError("ticket_id must be int|null")
    if row.get("comment_idx") is not None and not isinstance(row.get("comment_idx"), int):
        raise ValueError("comment_idx must be int|null")


def run_generate_batch(
    *,
    test_path: Path,
    output_dir: Path,
    base_url: str,
    api_key: str,
    model: str,
    max_tokens: int = 1024,
    temperature: float = 0.0,
    completion_tokens_param: str = "max_tokens",
    dataset_name: str = "",
    evaluation_id: str = "",
    progress_label: str = "generate",
    progress_every: int = 25,
    parallel: int = 1,
    platinum_by_ticket: dict[int, Any] | None = None,
    enable_thinking: bool = False,
    cache_dir: Path | None = None,
) -> Path:
    if not api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)

    output_dir.mkdir(parents=True, exist_ok=True)

    test_data: list[dict[str, Any]] = []
    with test_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            test_data.append(json.loads(line))

    print(f"Generating with {model} ...")
    started = time.monotonic()

    def _fmt_elapsed() -> str:
        secs = int(max(0.0, time.monotonic() - started))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    if parallel < 1:
        raise SystemExit(f"generate-batch: --parallel must be >= 1 (got {parallel})")

    results_by_id: dict[int, dict[str, Any]] = {}
    total = len(test_data)

    def _generate_one(i: int, example: dict[str, Any]) -> dict[str, Any] | None:
        current = i + 1
        if platinum_by_ticket is not None and is_platinum_excluded(platinum_by_ticket, example.get("ticket_id")):
            return None
        msgs = example.get("messages")
        if not isinstance(msgs, list) or not msgs:
            return None
        if isinstance(msgs[-1], dict) and msgs[-1].get("role") == "assistant":
            prompt_messages = msgs[:-1]
        else:
            prompt_messages = msgs
        prompt_messages = [m for m in prompt_messages if isinstance(m, dict)]
        if not prompt_messages:
            return None
        ticket = eval_ticket_text(example)
        gold = gold_text(example)
        gold_source = "sft"
        tid = example.get("ticket_id")
        if platinum_by_ticket is not None and isinstance(tid, int):
            pr = platinum_by_ticket.get(tid)
            if pr is not None and not getattr(pr, "excluded", False):
                ideal = getattr(pr, "ideal_response", None)
                if isinstance(ideal, str):
                    gold = ideal.strip()
                    gold_source = "platinum"
        prompt_text = "\n".join(
            str(m.get("content", "")) for m in prompt_messages if isinstance(m.get("content"), str)
        )
        prompt_hash = hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()

        if cache_dir is not None:
            cache_key = generation_cache_key(
                prompt_hash=prompt_hash,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                completion_tokens_param=completion_tokens_param,
                enable_thinking=enable_thinking,
            )
            cached = read_generation_cache(cache_dir, cache_key)
            if cached is not None:
                reply = cached
            else:
                reply = generate_reply(
                    client,
                    model,
                    prompt_messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    completion_tokens_param=completion_tokens_param,
                    enable_thinking=enable_thinking,
                )
                write_generation_cache(cache_dir, cache_key, reply)
        else:
            reply = generate_reply(
                client,
                model,
                prompt_messages,
                max_tokens=max_tokens,
                temperature=temperature,
                completion_tokens_param=completion_tokens_param,
                enable_thinking=enable_thinking,
            )

        ticket_id = tid if isinstance(tid, int) else None
        comment_idx = example.get("comment_idx") if isinstance(example.get("comment_idx"), int) else None
        row = {
            "schema_version": GENERATION_SCHEMA_VERSION,
            "id": i,
            "ticket": ticket,
            "gold": gold,
            "generated": reply,
            "ticket_id": ticket_id,
            "comment_idx": comment_idx,
            "dataset_name": dataset_name or (str(example.get("__dataset_name")) if example.get("__dataset_name") else ""),
            "evaluation_id": evaluation_id,
            "model_name": model,
            "prompt_hash": prompt_hash,
            "gold_source": gold_source,
        }
        validate_generation_row(row)
        if current == 1 or current == total or (progress_every > 0 and current % progress_every == 0):
            print(f"{progress_label} {current}/{total} ({_fmt_elapsed()})")
        return row

    if parallel == 1:
        for i, example in enumerate(test_data):
            row = _generate_one(i, example)
            if row is not None:
                results_by_id[i] = row
    else:
        with ThreadPoolExecutor(max_workers=parallel) as executor:
            futures = [executor.submit(_generate_one, i, example) for i, example in enumerate(test_data)]
            for fut in as_completed(futures):
                row = fut.result()
                if row is not None:
                    results_by_id[int(row["id"])] = row

    results = [results_by_id[i] for i in sorted(results_by_id.keys())]

    safe_name = model.replace("/", "-").replace(":", "-")
    out_file = output_dir / f"{safe_name}.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Saved: {out_file}")
    return out_file


def merged_hf_cache_model_id(merged_hf_dir: Path) -> str:
    """Stable id for generation cache: resolved path + short hash of ``config.json``."""
    cfg = merged_hf_dir / "config.json"
    if not cfg.is_file():
        return str(merged_hf_dir.resolve())
    digest = hashlib.sha256(cfg.read_bytes()).hexdigest()[:16]
    return f"{merged_hf_dir.resolve()}#{digest}"


def _messages_for_hf_chat(msgs: list[Any]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for m in msgs:
        if not isinstance(m, dict):
            continue
        r = m.get("role")
        c = m.get("content")
        if not isinstance(r, str):
            continue
        if isinstance(c, str):
            out.append({"role": r, "content": c})
        elif c is not None:
            out.append({"role": r, "content": str(c)})
    return out


def run_generate_batch_merged_hf(
    *,
    merged_hf_dir: Path,
    model_name_for_rows: str,
    test_path: Path,
    output_dir: Path,
    max_tokens: int = 1024,
    temperature: float = 0.2,
    repetition_penalty: float = MERGED_HF_REPETITION_PENALTY_DEFAULT,
    top_p: float = MERGED_HF_TOP_P_DEFAULT,
    dataset_name: str = "",
    evaluation_id: str = "",
    progress_label: str = "generate",
    progress_every: int = 25,
    platinum_by_ticket: dict[int, Any] | None = None,
    enable_thinking: bool = False,
    cache_dir: Path | None = None,
    parallel: int = MERGED_HF_GENERATION_PARALLEL_DEFAULT,
) -> Path:
    """Generate via merged HuggingFace checkpoint (local GPU; optional thread pool, capped at 2)."""
    merged_hf_dir = merged_hf_dir.resolve()
    cfg_path = merged_hf_dir / "config.json"
    if not cfg_path.is_file():
        raise SystemExit(f"generate-batch (merged-hf): missing {cfg_path}")

    cache_model_id = merged_hf_cache_model_id(merged_hf_dir)

    if parallel < 1:
        raise SystemExit(f"generate-batch (merged-hf): parallel must be >= 1 (got {parallel})")
    n_workers = min(int(parallel), MERGED_HF_GENERATION_PARALLEL_MAX)

    output_dir.mkdir(parents=True, exist_ok=True)

    test_data: list[dict[str, Any]] = []
    with test_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            test_data.append(json.loads(line))

    print(f"Generating with merged HF {merged_hf_dir} ({model_name_for_rows}) ...")
    started = time.monotonic()

    def _fmt_elapsed() -> str:
        secs = int(max(0.0, time.monotonic() - started))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    model, tok = load_hf_model_and_tokenizer(merged_hf_dir, label="generate-batch")
    inference_lock = threading.Lock()

    results_by_id: dict[int, dict[str, Any]] = {}
    total = len(test_data)

    def _generate_one(i: int, example: dict[str, Any]) -> dict[str, Any] | None:
        current = i + 1
        if platinum_by_ticket is not None and is_platinum_excluded(platinum_by_ticket, example.get("ticket_id")):
            return None
        msgs = example.get("messages")
        if not isinstance(msgs, list) or not msgs:
            return None
        if isinstance(msgs[-1], dict) and msgs[-1].get("role") == "assistant":
            prompt_messages = msgs[:-1]
        else:
            prompt_messages = msgs
        prompt_messages = [m for m in prompt_messages if isinstance(m, dict)]
        if not prompt_messages:
            return None
        hf_messages = _messages_for_hf_chat(prompt_messages)
        if not hf_messages:
            return None

        ticket = eval_ticket_text(example)
        gold = gold_text(example)
        gold_source = "sft"
        tid = example.get("ticket_id")
        if platinum_by_ticket is not None and isinstance(tid, int):
            pr = platinum_by_ticket.get(tid)
            if pr is not None and not getattr(pr, "excluded", False):
                ideal = getattr(pr, "ideal_response", None)
                if isinstance(ideal, str):
                    gold = ideal.strip()
                    gold_source = "platinum"
        prompt_text = "\n".join(
            str(m.get("content", "")) for m in prompt_messages if isinstance(m.get("content"), str)
        )
        prompt_hash = hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()

        if cache_dir is not None:
            cache_key = generation_cache_key(
                prompt_hash=prompt_hash,
                model=cache_model_id,
                temperature=temperature,
                max_tokens=max_tokens,
                completion_tokens_param=LOCAL_HF_COMPLETION_TOKENS_PARAM,
                enable_thinking=enable_thinking,
                repetition_penalty=repetition_penalty,
                top_p=top_p,
            )
            cached = read_generation_cache(cache_dir, cache_key)
            if cached is not None:
                reply = cached
            else:
                with inference_lock:
                    cached2 = read_generation_cache(cache_dir, cache_key)
                    if cached2 is not None:
                        reply = cached2
                    else:
                        reply = generate_reply_from_messages(
                            model=model,
                            tok=tok,
                            messages=hf_messages,
                            max_new_tokens=max_tokens,
                            temperature=temperature,
                            enable_thinking=enable_thinking,
                            repetition_penalty=repetition_penalty,
                            top_p=top_p,
                        )
                        write_generation_cache(cache_dir, cache_key, reply)
        else:
            with inference_lock:
                reply = generate_reply_from_messages(
                    model=model,
                    tok=tok,
                    messages=hf_messages,
                    max_new_tokens=max_tokens,
                    temperature=temperature,
                    enable_thinking=enable_thinking,
                    repetition_penalty=repetition_penalty,
                    top_p=top_p,
                )

        ticket_id = tid if isinstance(tid, int) else None
        comment_idx = example.get("comment_idx") if isinstance(example.get("comment_idx"), int) else None
        row = {
            "schema_version": GENERATION_SCHEMA_VERSION,
            "id": i,
            "ticket": ticket,
            "gold": gold,
            "generated": reply,
            "ticket_id": ticket_id,
            "comment_idx": comment_idx,
            "dataset_name": dataset_name or (str(example.get("__dataset_name")) if example.get("__dataset_name") else ""),
            "evaluation_id": evaluation_id,
            "model_name": model_name_for_rows,
            "prompt_hash": prompt_hash,
            "gold_source": gold_source,
        }
        validate_generation_row(row)
        if current == 1 or current == total or (progress_every > 0 and current % progress_every == 0):
            print(f"{progress_label} {current}/{total} ({_fmt_elapsed()})")
        return row

    if n_workers == 1:
        for i, example in enumerate(test_data):
            row = _generate_one(i, example)
            if row is not None:
                results_by_id[i] = row
    else:
        with ThreadPoolExecutor(max_workers=n_workers) as executor:
            futures = [executor.submit(_generate_one, i, example) for i, example in enumerate(test_data)]
            for fut in as_completed(futures):
                row = fut.result()
                if row is not None:
                    results_by_id[int(row["id"])] = row

    results = [results_by_id[i] for i in sorted(results_by_id.keys())]

    safe_name = model_name_for_rows.replace("/", "-").replace(":", "-")
    out_file = output_dir / f"{safe_name}.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Saved: {out_file}")
    return out_file


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate assistant replies for each example via Chat Completions API.",
    )
    parser.add_argument(
        "--test",
        required=True,
        type=str,
        help="Messages JSONL for eval (e.g. data/experiments/<exp>/sft/test.jsonl)",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        help="OpenAI-compatible API base URL (default: OPENAI_BASE_URL or https://api.openai.com/v1)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="API key (default: OPENAI_API_KEY)",
    )
    parser.add_argument("--model", required=True, help="Model id on the server")
    parser.add_argument(
        "--max-tokens",
        default=1024,
        type=int,
        help="Max output tokens per example (default: 1024)",
    )
    parser.add_argument(
        "--temperature",
        default=0.0,
        type=float,
        help="Sampling temperature (default: 0.0 for deterministic eval)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        type=str,
        help="Default: data/experiments/<exp>/artifacts/generations when --test is .../sft/test.jsonl",
    )
    parser.add_argument(
        "--dataset-name",
        default="",
        help="Optional dataset label recorded in generation rows",
    )
    parser.add_argument(
        "--evaluation-id",
        default="",
        help="Optional evaluation id recorded in generation rows",
    )
    parser.add_argument(
        "--parallel",
        type=int,
        default=1,
        help="Max in-flight requests (default: 1)",
    )
    parser.add_argument(
        "--platinum-path",
        default="",
        type=str,
        help="Platinum JSONL (default: data/platinum/platinum.jsonl under server/)",
    )
    parser.add_argument(
        "--enable-thinking",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Pass enable_thinking to the OpenAI-compatible endpoint when supported.",
    )
    args = parser.parse_args()

    test_path = Path(args.test).resolve()
    if args.output_dir:
        out_dir = Path(args.output_dir).resolve()
    elif test_path.name == "test.jsonl" and test_path.parent.name == "sft":
        out_dir = test_path.parent.parent / "artifacts" / "generations"
    else:
        raise SystemExit(
            "generate-batch: pass --output-dir, or use --test at "
            "data/experiments/<exp>/sft/test.jsonl so output defaults to "
            "<exp>/artifacts/generations/"
        )
    here_gb = Path(__file__).resolve().parents[2]
    raw_pp = str(args.platinum_path).strip()
    platinum_path = Path(raw_pp).resolve() if raw_pp else default_platinum_path(here_gb)
    platinum = load_platinum(platinum_path)
    run_generate_batch(
        test_path=test_path,
        output_dir=out_dir,
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        completion_tokens_param="max_tokens",
        dataset_name=args.dataset_name,
        evaluation_id=args.evaluation_id,
        parallel=args.parallel,
        platinum_by_ticket=platinum if platinum else None,
        enable_thinking=bool(args.enable_thinking),
    )


if __name__ == "__main__":
    main()
