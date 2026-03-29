"""LLM-as-judge with strict JSON v2 output."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import secrets
import time
from pathlib import Path
from typing import Any

from training.openai_endpoints import completion_token_limit_kwargs
from training.train.experiment_config import load_experiment_prompt_config

JUDGMENT_SCHEMA_VERSION = 2
JUDGE_PROMPT_VERSION = 1
VALID_WINNERS = {"A", "B", "TIE"}
SCORE_KEYS = (
    "relevance_correctness",
    "empathy_tone",
    "conciseness_clarity",
    "resolution_effectiveness",
)

JUDGE_PROMPT = """\
You are an expert support quality evaluator.
Given the ticket and two replies (A = gold human reply, B = model generated), score:

Relevance & correctness (0-10)
Empathy & tone (0-10)
Conciseness & clarity (0-10)
Resolution effectiveness (0-10)

Return ONLY valid JSON (no markdown, no prose) with exactly this shape:
{{
  "winner": "A|B|TIE",
  "scores": {{
    "relevance_correctness": <number 0-10>,
    "empathy_tone": <number 0-10>,
    "conciseness_clarity": <number 0-10>,
    "resolution_effectiveness": <number 0-10>
  }},
  "rationale": "<short explanation>"
}}

Ticket:
{ticket}

Reply A (gold):
{gold}

Reply B (model):
{generated}
"""


def parse_judgment_json(raw: str) -> dict[str, Any]:
    """Parse and validate strict judge JSON payload; raise ValueError on any violation."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"invalid JSON from judge: {e}") from e
    if not isinstance(data, dict):
        raise ValueError("judge output must be a JSON object")

    winner = data.get("winner")
    if not isinstance(winner, str):
        raise ValueError("winner must be a string")
    winner_up = winner.strip().upper()
    if winner_up not in VALID_WINNERS:
        raise ValueError(f"winner must be one of {sorted(VALID_WINNERS)}")

    scores = data.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("scores must be an object")
    clean_scores: dict[str, float] = {}
    for key in SCORE_KEYS:
        v = scores.get(key)
        if not isinstance(v, (int, float)):
            raise ValueError(f"scores.{key} must be a number")
        fv = float(v)
        if fv < 0.0 or fv > 10.0:
            raise ValueError(f"scores.{key} must be in [0, 10]")
        clean_scores[key] = fv

    rationale = data.get("rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("rationale must be a non-empty string")

    return {
        "winner": winner_up,
        "scores": clean_scores,
        "rationale": rationale.strip(),
    }


def judge_prompt_fingerprint(prompt_template: str) -> str:
    return hashlib.sha256(prompt_template.encode("utf-8")).hexdigest()


def judge_cache_key(
    *,
    judge_model: str,
    max_tokens: int,
    temperature: float,
    ticket: str,
    gold: str,
    generated: str,
    prompt_template: str,
    completion_tokens_param: str = "max_tokens",
    gold_source: str = "sft",
    train_base_model: str = "",
    train_dataset_dir: str = "",
    train_approach: str = "",
    compare_left_base_model: str = "",
    compare_left_dataset_dir: str = "",
    compare_left_approach: str = "",
    compare_right_base_model: str = "",
    compare_right_dataset_dir: str = "",
    compare_right_approach: str = "",
) -> str:
    payload = {
        "v": JUDGE_PROMPT_VERSION,
        "p": judge_prompt_fingerprint(prompt_template),
        "model": judge_model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "ctp": completion_tokens_param,
        "ticket": ticket,
        "gold": gold,
        "generated": generated,
        "gold_source": gold_source,
        "train_base_model": train_base_model,
        "train_dataset_dir": train_dataset_dir,
        "train_approach": train_approach,
        "compare_left_base_model": compare_left_base_model,
        "compare_left_dataset_dir": compare_left_dataset_dir,
        "compare_left_approach": compare_left_approach,
        "compare_right_base_model": compare_right_base_model,
        "compare_right_dataset_dir": compare_right_dataset_dir,
        "compare_right_approach": compare_right_approach,
    }
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def read_judge_cache(cache_dir: Path, key: str) -> str | None:
    path = cache_dir / key[:2] / f"{key}.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    raw = data.get("raw")
    return raw if isinstance(raw, str) else None


def write_judge_cache(cache_dir: Path, key: str, raw: str) -> None:
    path = cache_dir / key[:2] / f"{key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{secrets.token_hex(8)}.tmp"
    try:
        tmp.write_text(json.dumps({"raw": raw}, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def score_with_judge(
    client: Any,
    model: str,
    ticket: str,
    gold: str,
    generated: str,
    *,
    prompt_template: str = JUDGE_PROMPT,
    max_tokens: int = 300,
    temperature: float = 0.0,
    cache_dir: Path | None = None,
    completion_tokens_param: str = "max_tokens",
    gold_source: str = "sft",
    train_base_model: str = "",
    train_dataset_dir: str = "",
    train_approach: str = "",
    compare_left_base_model: str = "",
    compare_left_dataset_dir: str = "",
    compare_left_approach: str = "",
    compare_right_base_model: str = "",
    compare_right_dataset_dir: str = "",
    compare_right_approach: str = "",
) -> str:
    key: str | None = None
    if cache_dir is not None:
        key = judge_cache_key(
            judge_model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            ticket=ticket,
            gold=gold,
            generated=generated,
            prompt_template=prompt_template,
            completion_tokens_param=completion_tokens_param,
            gold_source=gold_source,
            train_base_model=train_base_model,
            train_dataset_dir=train_dataset_dir,
            train_approach=train_approach,
            compare_left_base_model=compare_left_base_model,
            compare_left_dataset_dir=compare_left_dataset_dir,
            compare_left_approach=compare_left_approach,
            compare_right_base_model=compare_right_base_model,
            compare_right_dataset_dir=compare_right_dataset_dir,
            compare_right_approach=compare_right_approach,
        )
        hit = read_judge_cache(cache_dir, key)
        if hit is not None:
            return hit
    prompt = prompt_template.format(ticket=ticket, gold=gold, generated=generated)
    tok = completion_token_limit_kwargs(max_tokens, completion_tokens_param)
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        **tok,
    )
    content = resp.choices[0].message.content
    out = (content or "").strip()
    if cache_dir is not None and key is not None:
        write_judge_cache(cache_dir, key, out)
    return out


def run_judge(
    *,
    gen_dir: Path,
    out_path: Path,
    base_url: str,
    api_key: str,
    judge_model: str,
    prompt_template: str = JUDGE_PROMPT,
    max_tokens: int = 300,
    temperature: float = 0.0,
    progress_label: str = "judge",
    progress_every: int = 25,
    parallel: int = 1,
    cache_dir: Path | None = None,
    completion_tokens_param: str = "max_tokens",
    train_base_model: str = "",
    train_dataset_dir: str = "",
    train_approach: str = "",
) -> Path:
    if not api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)
    if parallel < 1:
        raise SystemExit(f"judge: --parallel must be >= 1 (got {parallel})")
    results = []
    started = time.monotonic()

    def _fmt_elapsed() -> str:
        secs = int(max(0.0, time.monotonic() - started))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    for file in gen_dir.glob("*.json"):
        model_name = file.stem
        with file.open(encoding="utf-8") as f:
            data = json.load(f)

        total = len(data) if isinstance(data, list) else 0

        def _judge_one(idx: int, item: dict[str, Any]) -> tuple[int, dict[str, Any]]:
            current = idx + 1
            gs = item.get("gold_source")
            gold_source = gs if isinstance(gs, str) and gs in ("sft", "platinum") else "sft"
            judgment = score_with_judge(
                client,
                judge_model,
                item["ticket"],
                item["gold"],
                item["generated"],
                prompt_template=prompt_template,
                max_tokens=max_tokens,
                temperature=temperature,
                cache_dir=cache_dir,
                completion_tokens_param=completion_tokens_param,
                gold_source=gold_source,
                train_base_model=train_base_model,
                train_dataset_dir=train_dataset_dir,
                train_approach=train_approach,
            )
            parsed = parse_judgment_json(judgment)
            row: dict[str, Any] = {
                "schema_version": JUDGMENT_SCHEMA_VERSION,
                "model": model_name,
                "example_id": item["id"],
                "winner": parsed["winner"],
                "scores": parsed["scores"],
                "rationale": parsed["rationale"],
            }
            if current == 1 or current == total or (progress_every > 0 and current % progress_every == 0):
                print(f"{progress_label} {current}/{total} ({_fmt_elapsed()})")
            return idx, row

        rows_by_idx: dict[int, dict[str, Any]] = {}
        if parallel == 1:
            for idx, item in enumerate(data):
                row_idx, row = _judge_one(idx, item)
                rows_by_idx[row_idx] = row
        else:
            with ThreadPoolExecutor(max_workers=parallel) as executor:
                futures = [executor.submit(_judge_one, idx, item) for idx, item in enumerate(data)]
                for fut in as_completed(futures):
                    row_idx, row = fut.result()
                    rows_by_idx[row_idx] = row
        results.extend(rows_by_idx[i] for i in sorted(rows_by_idx.keys()))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Judgments saved → {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        help="OpenAI-compatible API base URL",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="API key (default: OPENAI_API_KEY)",
    )
    parser.add_argument("--judge-model", required=True, help="Judge model id on the server")
    parser.add_argument(
        "--experiment-dir",
        default=None,
        type=str,
        help="data/experiments/<exp>: reads artifacts/generations/, writes artifacts/eval_results.jsonl",
    )
    parser.add_argument(
        "--generations-dir",
        default=None,
        type=str,
        help="With --output when not using --experiment-dir",
    )
    parser.add_argument(
        "--output",
        default=None,
        type=str,
        help="With --generations-dir when not using --experiment-dir",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=300,
        help="Max judge output tokens (default: 300)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Judge sampling temperature (default: 0.0 for deterministic eval)",
    )
    parser.add_argument(
        "--parallel",
        type=int,
        default=1,
        help="Max in-flight requests (default: 1)",
    )
    here = Path(__file__).resolve().parents[2]
    default_cache = here / "data" / "eval_cache" / "judge"
    parser.add_argument(
        "--judge-cache-dir",
        type=Path,
        default=default_cache,
        help=f"Disk cache for judge raw JSON (default: {default_cache})",
    )
    parser.add_argument(
        "--no-judge-cache",
        action="store_true",
        help="Disable judge disk cache",
    )
    parser.add_argument(
        "--judge-completion-tokens-param",
        default="max_tokens",
        choices=("max_tokens", "max_completion_tokens"),
        help="Chat completions field for output limit (gpt-5.x needs max_completion_tokens)",
    )
    args = parser.parse_args()

    train_base_model = ""
    train_dataset_dir = ""
    train_approach = ""

    if args.experiment_dir:
        exp_raw = Path(args.experiment_dir)
        exp = exp_raw.resolve() if exp_raw.is_absolute() else (here / exp_raw).resolve()
        gen_dir = exp / "artifacts" / "generations"
        out_path = exp / "artifacts" / "eval_results.jsonl"
        prompt_cfg = load_experiment_prompt_config(exp, here=here, label="judge")
        train_base_model = prompt_cfg.base_model
        train_dataset_dir = prompt_cfg.dataset_dir_rel
        train_approach = prompt_cfg.approach
    elif args.generations_dir and args.output:
        gen_dir = Path(args.generations_dir)
        out_path = Path(args.output)
    else:
        raise SystemExit(
            "judge: pass --experiment-dir data/experiments/<exp>, or both --generations-dir and --output"
        )

    cache_dir: Path | None = None if args.no_judge_cache else args.judge_cache_dir.resolve()

    run_judge(
        gen_dir=gen_dir,
        out_path=out_path,
        base_url=args.base_url,
        api_key=args.api_key,
        judge_model=args.judge_model,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        parallel=args.parallel,
        cache_dir=cache_dir,
        completion_tokens_param=args.judge_completion_tokens_param,
        train_base_model=train_base_model,
        train_dataset_dir=train_dataset_dir,
        train_approach=train_approach,
    )


if __name__ == "__main__":
    main()
