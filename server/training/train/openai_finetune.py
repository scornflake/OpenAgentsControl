"""Submit OpenAI API supervised fine-tuning from an experiment folder.

Reads ``training_config.yaml`` (``dataset_dir``, ``openai_finetune``), strips
``sft/{train,val}.jsonl`` to chat ``messages``-only JSONL, uploads with
``purpose=fine-tune``, creates a job, optionally polls until completion, and
writes ``artifacts/openai_finetune/last_job.json``.

See https://developers.openai.com/api/docs/guides/supervised-fine-tuning
"""

from __future__ import annotations

import argparse
import copy
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from training.zendesk.ticket_field_tokens import DEFAULT_TIKTOKEN_ENCODING

log = logging.getLogger(__name__)

MIN_OPENAI_SFT_EXAMPLES = 10
# Fine-tuning packs the whole conversation into one context window (~65536); leave headroom for formatting.
DEFAULT_MAX_EXAMPLE_TOKENS = 62000
ALLOWED_MESSAGE_ROLES = frozenset(
    {"system", "user", "assistant", "tool", "function", "developer"}
)
TERMINAL_JOB_STATUSES = frozenset({"succeeded", "failed", "cancelled"})


def _server_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _load_dotenv_server() -> None:
    """Load ``server/.env`` so ``OPENAI_API_KEY`` is set without exporting in the shell."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    env_path = _server_root() / ".env"
    if env_path.is_file():
        load_dotenv(env_path, override=False)


def validate_messages(messages: Any, *, line_no: int) -> list[dict[str, Any]]:
    """Validate chat messages for OpenAI fine-tuning; return a deep copy."""
    if not isinstance(messages, list) or len(messages) == 0:
        raise ValueError(f"line {line_no}: messages must be a non-empty list")
    for i, m in enumerate(messages):
        if not isinstance(m, dict):
            raise ValueError(f"line {line_no}: message {i} is not a JSON object")
        role = m.get("role")
        if not isinstance(role, str) or role.strip() == "":
            raise ValueError(f"line {line_no}: message {i} missing non-empty role")
        if role not in ALLOWED_MESSAGE_ROLES:
            raise ValueError(
                f"line {line_no}: message {i} has unsupported role {role!r} "
                f"(expected one of {sorted(ALLOWED_MESSAGE_ROLES)})"
            )
        has_content = "content" in m and m.get("content") is not None
        has_tool_calls = bool(m.get("tool_calls"))
        has_function_call = bool(m.get("function_call"))
        if not has_content and not has_tool_calls and not has_function_call:
            raise ValueError(
                f"line {line_no}: message {i} needs content, tool_calls, or function_call"
            )
        if has_content:
            c = m.get("content")
            if isinstance(c, str):
                pass
            elif isinstance(c, list):
                for part in c:
                    if not isinstance(part, dict):
                        raise ValueError(
                            f"line {line_no}: message {i} has invalid content part"
                        )
            else:
                raise ValueError(
                    f"line {line_no}: message {i} content must be string or list"
                )
    return copy.deepcopy(messages)


def strip_jsonl_line_to_openai(obj: dict[str, Any], *, line_no: int) -> dict[str, Any]:
    """One training row: only ``messages`` (validated)."""
    if "messages" not in obj:
        raise ValueError(f"line {line_no}: missing messages")
    msgs = validate_messages(obj["messages"], line_no=line_no)
    return {"messages": msgs}


def estimate_messages_tokens_openai_ft(messages: list[dict[str, Any]], enc: Any) -> int:
    """
    Rough token count for the full example (all turns). Used to stay under OpenAI's
    per-example context limit (~65536) so the assistant span is not truncated away.
    """
    total = 0
    for m in messages:
        total += 4  # role / chat framing overhead (conservative)
        c = m.get("content")
        if c is None:
            pass
        elif isinstance(c, str):
            total += len(enc.encode(c))
        elif isinstance(c, list):
            for part in c:
                if isinstance(part, dict):
                    t = part.get("text")
                    if isinstance(t, str):
                        total += len(enc.encode(t))
        if m.get("tool_calls"):
            total += len(enc.encode(json.dumps(m["tool_calls"], ensure_ascii=False)))
        fc = m.get("function_call")
        if fc:
            total += len(enc.encode(json.dumps(fc, ensure_ascii=False)))
    return total


def write_stripped_openai_jsonl(
    src: Path,
    dst: Path,
    *,
    min_lines: int = MIN_OPENAI_SFT_EXAMPLES,
    enc: Any | None = None,
    max_example_tokens: int = 0,
) -> tuple[int, int]:
    """Read project SFT JSONL, write OpenAI-only lines.

    Returns ``(written_count, skipped_over_max_tokens)``. If ``max_example_tokens`` is 0,
    no per-example size filter is applied.
    """
    count = 0
    skipped = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open(encoding="utf-8") as fin, dst.open("w", encoding="utf-8") as fout:
        for line_no, line in enumerate(fin, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"line {line_no}: invalid JSON: {e}") from e
            if not isinstance(obj, dict):
                raise ValueError(f"line {line_no}: expected JSON object per line")
            stripped = strip_jsonl_line_to_openai(obj, line_no=line_no)
            if enc is not None and max_example_tokens > 0:
                est = estimate_messages_tokens_openai_ft(stripped["messages"], enc)
                if est > max_example_tokens:
                    tid = obj.get("ticket_id")
                    log.warning(
                        "skip line %s (ticket_id=%s): estimated %s tokens for messages "
                        "> max_example_tokens=%s (OpenAI packs the full thread into ~65536; "
                        "truncate data or raise export limits)",
                        line_no,
                        tid,
                        est,
                        max_example_tokens,
                    )
                    skipped += 1
                    continue
            fout.write(json.dumps(stripped, ensure_ascii=False) + "\n")
            count += 1
    if count < min_lines:
        raise SystemExit(
            f"OpenAI fine-tuning requires at least {min_lines} training examples; "
            f"got {count} from {src} (after skipping {skipped} over max_example_tokens)"
        )
    return count, skipped


def _wait_file_processed(client: Any, file_id: str, *, poll_s: float = 1.0) -> None:
    """Block until uploaded file is ready (or error)."""
    while True:
        f = client.files.retrieve(file_id)
        st = getattr(f, "status", None) or ""
        if st == "processed":
            return
        if st == "error":
            err = getattr(f, "status_details", None)
            raise RuntimeError(f"file {file_id} failed processing: {err!r}")
        time.sleep(poll_s)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _serialize_job_error_field(err: Any) -> dict[str, Any] | None:
    """Normalize ``FineTuningJob.error`` for JSON and empty checks."""
    if err is None:
        return None
    if hasattr(err, "model_dump"):
        d = err.model_dump()
    elif isinstance(err, dict):
        d = dict(err)
    else:
        return {"raw": str(err)}
    if not any(v not in (None, "") for v in d.values()):
        return None
    return d


def _event_to_dict(e: Any) -> dict[str, Any]:
    out: dict[str, Any] = {
        "id": getattr(e, "id", None),
        "level": getattr(e, "level", None),
        "message": getattr(e, "message", None) or "",
        "created_at": getattr(e, "created_at", None),
    }
    typ = getattr(e, "type", None)
    if typ is not None:
        out["type"] = typ
    data = getattr(e, "data", None)
    if data is not None:
        if isinstance(data, (str, int, float, bool)) or data is None:
            out["data"] = data
        else:
            out["data"] = str(data)
    return out


def _collect_fine_tuning_events(
    client: Any, job_id: str, *, max_items: int = 400
) -> list[dict[str, Any]]:
    """Fetch job events (auto-paginated); cap count. Failures are often only in event messages."""
    out: list[dict[str, Any]] = []
    try:
        for e in client.fine_tuning.jobs.list_events(job_id, limit=100):
            out.append(_event_to_dict(e))
            if len(out) >= max_items:
                break
    except Exception as ex:
        log.warning("could not list fine-tuning job events: %s", ex)
    return out


def _format_job_failure_report(
    job_error: dict[str, Any] | None,
    events: list[dict[str, Any]],
) -> str:
    """Human-readable text for stderr / SystemExit (matches dashboard detail when available)."""
    lines: list[str] = []
    seen: set[str] = set()

    def add_unique(s: str) -> None:
        s = s.strip()
        if s and s not in seen:
            seen.add(s)
            lines.append(s)

    if job_error:
        msg = (job_error.get("message") or "").strip()
        code = (job_error.get("code") or "").strip()
        param = job_error.get("param")
        if msg:
            if code:
                add_unique(f"OpenAI job error [{code}]: {msg}")
            else:
                add_unique(f"OpenAI job error: {msg}")
        if param:
            add_unique(f"  param: {param}")

    for ev in events:
        if ev.get("level") == "error":
            add_unique(ev.get("message") or "")
    for ev in events:
        if ev.get("level") == "warn":
            m = (ev.get("message") or "").strip()
            if m:
                add_unique(f"(warn) {m}")

    # Dashboard copy sometimes appears only on info-level lines (e.g. dataset / token errors).
    if len([x for x in lines if not x.startswith("(warn)")]) < 2:
        hints = (
            "invalid",
            "truncat",
            "no completion",
            "assistant token",
            "file format",
            "context window",
            "dataset",
        )
        for ev in events:
            if ev.get("level") != "info":
                continue
            m = (ev.get("message") or "").strip()
            if m and any(h in m.lower() for h in hints):
                add_unique(m)

    if not lines:
        add_unique(
            "No details in job.error or event stream; open the job in the OpenAI dashboard "
            "or call fine_tuning.jobs.list_events."
        )
    return "\n".join(lines)


def _enrich_api_create_failure(payload: dict[str, Any], exc: BaseException) -> None:
    """Attach HTTP body from OpenAI SDK errors when job create fails."""
    payload["detail"] = str(exc)
    try:
        from openai import APIError

        if isinstance(exc, APIError):
            payload["message"] = exc.message
            if getattr(exc, "body", None) is not None:
                payload["body"] = exc.body
            if getattr(exc, "code", None) is not None:
                payload["code"] = exc.code
            if getattr(exc, "param", None) is not None:
                payload["param"] = exc.param
            if getattr(exc, "type", None) is not None:
                payload["type"] = exc.type
            resp = getattr(exc, "response", None)
            if resp is not None and getattr(resp, "status_code", None) is not None:
                payload["status_code"] = resp.status_code
    except ImportError:
        pass


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    _load_dotenv_server()
    here = _server_root()

    p = argparse.ArgumentParser(
        description="Upload SFT JSONL and create an OpenAI supervised fine-tuning job from an experiment folder."
    )
    p.add_argument(
        "experiment_dir",
        type=str,
        help="Experiment directory (e.g. data/experiments/my-exp) containing training_config.yaml",
    )
    p.add_argument(
        "--api-key",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="OpenAI API key (default: OPENAI_API_KEY from environment or server/.env)",
    )
    p.add_argument(
        "--no-wait",
        action="store_true",
        help="Submit job and exit without polling for completion",
    )
    p.add_argument(
        "--poll-interval",
        type=float,
        default=10.0,
        help="Seconds between job status polls when waiting (default: 10)",
    )
    p.add_argument(
        "--min-train-lines",
        type=int,
        default=MIN_OPENAI_SFT_EXAMPLES,
        help=f"Minimum training lines required (default: {MIN_OPENAI_SFT_EXAMPLES})",
    )
    p.add_argument(
        "--max-example-tokens",
        type=int,
        default=DEFAULT_MAX_EXAMPLE_TOKENS,
        metavar="N",
        help=(
            "Skip rows whose estimated total tokens for all messages exceed N "
            f"(tiktoken encoding {DEFAULT_TIKTOKEN_ENCODING}; default {DEFAULT_MAX_EXAMPLE_TOKENS}, "
            "under OpenAI's ~65536 per-example training window). 0 disables."
        ),
    )
    args = p.parse_args()

    api_key = (args.api_key or "").strip()
    if not api_key:
        raise SystemExit(
            "Set OPENAI_API_KEY in the environment or in server/.env, or pass --api-key"
        )

    exp_dir = Path(args.experiment_dir)
    if not exp_dir.is_absolute():
        exp_dir = (here / exp_dir).resolve()
    cfg_path = exp_dir / "training_config.yaml"
    if not cfg_path.is_file():
        raise SystemExit(f"missing training config: {cfg_path}")

    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(cfg, dict):
        raise SystemExit(f"invalid YAML in {cfg_path}")

    dataset_dir_raw = cfg.get("dataset_dir")
    if not isinstance(dataset_dir_raw, str) or not dataset_dir_raw.strip():
        raise SystemExit(f"missing dataset_dir in {cfg_path}")

    dataset_dir = Path(dataset_dir_raw.strip())
    if not dataset_dir.is_absolute():
        dataset_dir = (here / dataset_dir).resolve()

    oft = cfg.get("openai_finetune")
    if not isinstance(oft, dict):
        raise SystemExit(
            f"missing openai_finetune: mapping in {cfg_path} "
            "(set openai_finetune.model to an OpenAI fine-tunable model id)"
        )
    base_model = oft.get("model")
    if not isinstance(base_model, str) or not base_model.strip():
        raise SystemExit(f"openai_finetune.model is required in {cfg_path}")

    suffix = oft.get("suffix")
    if suffix is not None and not isinstance(suffix, str):
        raise SystemExit("openai_finetune.suffix must be a string or omitted")

    n_epochs = oft.get("n_epochs")
    if n_epochs is not None and (not isinstance(n_epochs, int) or n_epochs < 1):
        raise SystemExit("openai_finetune.n_epochs must be a positive integer or omitted")

    validation_mode = oft.get("validation_file", "auto")
    if validation_mode not in ("auto", "none", "val"):
        raise SystemExit(
            "openai_finetune.validation_file must be one of: auto, none, val"
        )

    train_src = dataset_dir / "sft" / "train.jsonl"
    val_src = dataset_dir / "sft" / "val.jsonl"
    if not train_src.is_file():
        raise SystemExit(f"training data not found: {train_src}")

    out_dir = exp_dir / "artifacts" / "openai_finetune"
    train_stripped = out_dir / "train_openai.jsonl"
    val_stripped = out_dir / "val_openai.jsonl"

    max_ex = int(args.max_example_tokens)
    token_enc_ft: Any | None = None
    if max_ex > 0:
        import tiktoken

        token_enc_ft = tiktoken.get_encoding(DEFAULT_TIKTOKEN_ENCODING)

    log.info("strip train.jsonl -> %s", train_stripped)
    n_train, skipped_train = write_stripped_openai_jsonl(
        train_src,
        train_stripped,
        min_lines=args.min_train_lines,
        enc=token_enc_ft,
        max_example_tokens=max_ex,
    )
    log.info(
        "wrote %d training examples (skipped %d over --max-example-tokens)",
        n_train,
        skipped_train,
    )

    use_val = False
    if validation_mode == "none":
        use_val = False
    elif validation_mode == "val":
        if not val_src.is_file():
            raise SystemExit(f"openai_finetune.validation_file=val but missing {val_src}")
        use_val = True
    else:  # auto
        use_val = val_src.is_file()

    n_val = 0
    skipped_val = 0
    if use_val:
        log.info("strip val.jsonl -> %s", val_stripped)
        n_val, skipped_val = write_stripped_openai_jsonl(
            val_src,
            val_stripped,
            min_lines=0,
            enc=token_enc_ft,
            max_example_tokens=max_ex,
        )
        if n_val == 0:
            if validation_mode == "val":
                raise SystemExit(
                    "openai_finetune.validation_file=val but no validation rows left "
                    "after --max-example-tokens filter"
                )
            log.warning(
                "validation set empty after --max-example-tokens; not uploading validation file"
            )
            use_val = False
        else:
            log.info(
                "wrote %d validation examples (skipped %d over --max-example-tokens)",
                n_val,
                skipped_val,
            )

    from openai import OpenAI

    client = OpenAI(api_key=api_key)

    log.info("upload training file...")
    with train_stripped.open("rb") as f:
        train_up = client.files.create(file=f, purpose="fine-tune")
    train_file_id = train_up.id
    log.info("training file id: %s", train_file_id)
    _wait_file_processed(client, train_file_id)

    val_file_id: str | None = None
    if use_val:
        with val_stripped.open("rb") as f:
            val_up = client.files.create(file=f, purpose="fine-tune")
        val_file_id = val_up.id
        log.info("validation file id: %s", val_file_id)
        _wait_file_processed(client, val_file_id)

    create_kwargs: dict[str, Any] = {
        "training_file": train_file_id,
        "model": base_model.strip(),
    }
    if val_file_id:
        create_kwargs["validation_file"] = val_file_id
    if isinstance(suffix, str) and suffix.strip():
        create_kwargs["suffix"] = suffix.strip()

    hp: dict[str, Any] = {}
    if isinstance(n_epochs, int):
        hp["n_epochs"] = n_epochs
    if hp:
        create_kwargs["hyperparameters"] = hp

    partial: dict[str, Any] = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "experiment_dir": str(exp_dir),
        "dataset_dir": str(dataset_dir),
        "training_file_id": train_file_id,
        "validation_file_id": val_file_id,
        "base_model": base_model.strip(),
        "stripped_train_path": str(train_stripped),
        "stripped_val_path": str(val_stripped) if use_val else None,
        "train_examples": n_train,
        "val_examples": n_val if use_val else 0,
        "max_example_tokens": max_ex,
        "skipped_train_over_example_tokens": skipped_train,
        "skipped_val_over_example_tokens": skipped_val,
    }

    try:
        job = client.fine_tuning.jobs.create(**create_kwargs)
    except Exception as e:
        err_payload: dict[str, Any] = {"stage": "fine_tuning.jobs.create"}
        _enrich_api_create_failure(err_payload, e)
        partial["error"] = err_payload
        _write_json(out_dir / "last_job.json", partial)
        lines = [f"fine_tuning.jobs.create failed: {err_payload.get('detail', e)}"]
        if err_payload.get("message") and err_payload["message"] not in lines[0]:
            lines.append(err_payload["message"])
        body = err_payload.get("body")
        if body is not None:
            if isinstance(body, (dict, list)):
                lines.append(json.dumps(body, indent=2, ensure_ascii=False))
            else:
                lines.append(str(body))
        raise SystemExit("\n".join(lines)) from e

    job_id = job.id
    partial["job_id"] = job_id
    partial["status"] = job.status
    log.info("fine-tuning job id: %s status=%s", job_id, job.status)

    if args.no_wait:
        ft_model = getattr(job, "fine_tuned_model", None)
        partial["fine_tuned_model"] = ft_model
        _write_json(out_dir / "last_job.json", partial)
        log.info("wrote %s", out_dir / "last_job.json")
        return

    while True:
        job = client.fine_tuning.jobs.retrieve(job_id)
        st = job.status
        log.info("job %s status=%s", job_id, st)
        if st in TERMINAL_JOB_STATUSES:
            ft_model = getattr(job, "fine_tuned_model", None)
            partial["status"] = st
            partial["finished_at"] = datetime.now(timezone.utc).isoformat()
            partial["fine_tuned_model"] = ft_model

            ser = _serialize_job_error_field(getattr(job, "error", None))
            partial["job_error"] = ser

            events: list[dict[str, Any]] = []
            if st != "succeeded":
                events = _collect_fine_tuning_events(client, job_id)
                partial["fine_tuning_events"] = events
                partial["failure_event_count"] = sum(
                    1 for ev in events if ev.get("level") == "error"
                )
            else:
                partial["fine_tuning_events"] = []
                partial["failure_event_count"] = 0

            _write_json(out_dir / "last_job.json", partial)
            log.info("wrote %s", out_dir / "last_job.json")
            if st != "succeeded":
                report = _format_job_failure_report(ser, events)
                log.error("Fine-tuning job %s status=%s\n%s", job_id, st, report)
                raise SystemExit(
                    f"fine-tuning job ended with status={st!r}\n\n{report}"
                )
            log.info("fine_tuned_model=%s", ft_model)
            return
        time.sleep(max(1.0, args.poll_interval))


if __name__ == "__main__":
    main()
