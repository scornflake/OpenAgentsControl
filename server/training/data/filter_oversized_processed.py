"""Drop tickets whose description or any comment body exceeds a token limit (matches stage 2).

Rewrites ``data/datasets/tickets.ndjson``, **``stage_2_audit.jsonl``**, and **``chatml.jsonl``**
when present (drops rows by ``ticket_id``).
``tickets.ndjson`` is shared across experiments; other datasets' rows that reference removed
tickets are unaffected until you filter or re-export those folders.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import tiktoken

from training.data.data_preparation_layout import load_answer_selection_config, resolve_audit_jsonl_path
from training.data.select_answers import load_existing_answers
from training.zendesk.ticket_field_tokens import DEFAULT_TIKTOKEN_ENCODING, skip_reason_oversized_fields


def _filter_chatml_jsonl_lines(
    chatml_path: Path, *, dropped_ids: set[int]
) -> tuple[list[str], int, int]:
    """Return kept lines, input line count, dropped count (lines whose ticket_id is in *dropped_ids*)."""
    kept: list[str] = []
    n_in = 0
    n_drop = 0
    if not chatml_path.is_file():
        return kept, 0, 0
    with chatml_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.rstrip("\n")
            if not raw.strip():
                continue
            n_in += 1
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(
                    f"filter-oversized-processed: abort {chatml_path} line {line_no}: {e}",
                    file=sys.stderr,
                )
                raise SystemExit(1) from e
            tid = obj.get("ticket_id") if isinstance(obj, dict) else None
            if isinstance(tid, int) and tid in dropped_ids:
                n_drop += 1
                continue
            kept.append(raw)
    return kept, n_in, n_drop


def _ticket_id_from_ndjson_obj(obj: dict[str, Any]) -> int | None:
    t = obj.get("ticket")
    if not isinstance(t, dict):
        return None
    tid = t.get("id")
    return tid if isinstance(tid, int) else None


def run_filter_oversized_processed(
    *,
    dataset_dir: Path,
    base_dir: Path,
    tickets_path: Path | None,
    max_field_tokens: int,
    dry_run: bool,
    no_backup: bool,
) -> int:
    if max_field_tokens <= 0:
        print("filter-oversized-processed: max-field-tokens must be > 0", file=sys.stderr)
        return 1

    ds = dataset_dir.resolve()
    base = base_dir.resolve()
    exp_cfg = load_answer_selection_config(ds)

    if tickets_path is not None:
        nd_path = tickets_path.resolve()
    else:
        rel = exp_cfg.get("input")
        if not isinstance(rel, str) or not rel.strip():
            print("filter-oversized-processed: experiment config missing input", file=sys.stderr)
            return 1
        nd_path = (base / rel).resolve() if not Path(rel).is_absolute() else Path(rel).resolve()

    answers_path = resolve_audit_jsonl_path(ds, tool_name="filter-oversized-processed")
    if not nd_path.is_file():
        print(f"filter-oversized-processed: missing tickets file {nd_path}", file=sys.stderr)
        return 1

    enc = tiktoken.get_encoding(DEFAULT_TIKTOKEN_ENCODING)

    dropped_ids: set[int] = set()
    kept_lines: list[str] = []
    line_no = 0
    with nd_path.open("r", encoding="utf-8") as fh:
        for raw in fh:
            line_no += 1
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"filter-oversized-processed: abort {nd_path} line {line_no}: {e}", file=sys.stderr)
                return 1
            if not isinstance(obj, dict):
                print(f"filter-oversized-processed: abort line {line_no}: expected object", file=sys.stderr)
                return 1

            reason = skip_reason_oversized_fields(obj, enc=enc, max_tokens=max_field_tokens)
            if reason is not None:
                tid = _ticket_id_from_ndjson_obj(obj)
                if tid is not None:
                    dropped_ids.add(tid)
                print(
                    f"filter-oversized-processed: drop ticket {tid} ({reason}) line={line_no}",
                    file=sys.stderr,
                )
                continue
            kept_lines.append(line)

    answers_before = load_existing_answers(answers_path)
    removed_answers = {tid for tid in dropped_ids if tid in answers_before}
    kept_answers = {tid: row for tid, row in answers_before.items() if tid not in dropped_ids}

    chatml_path = ds / "chatml.jsonl"
    chatml_kept_lines: list[str]
    chatml_in: int
    chatml_drop: int
    chatml_kept_lines, chatml_in, chatml_drop = _filter_chatml_jsonl_lines(
        chatml_path, dropped_ids=dropped_ids
    )

    print(
        f"filter-oversized-processed: tickets.ndjson lines kept={len(kept_lines)} "
        f"dropped={len(dropped_ids)} audit_rows_removed={len(removed_answers)}",
        file=sys.stderr,
    )
    if chatml_in:
        print(
            f"filter-oversized-processed: chatml.jsonl lines in={chatml_in} dropped={chatml_drop} "
            f"kept={len(chatml_kept_lines)}",
            file=sys.stderr,
        )

    if dry_run:
        print("filter-oversized-processed: dry-run — no files written", file=sys.stderr)
        return 0

    print(
        "filter-oversized-processed: note: tickets.ndjson is shared — other datasets may still "
        "list removed ticket ids until you filter or re-export them.",
        file=sys.stderr,
    )

    if not no_backup:
        bak_nd = nd_path.with_suffix(nd_path.suffix + ".bak")
        bak_ans = answers_path.with_suffix(answers_path.suffix + ".bak")
        shutil.copy2(nd_path, bak_nd)
        shutil.copy2(answers_path, bak_ans)
        print(f"filter-oversized-processed: backups {bak_nd} {bak_ans}", file=sys.stderr)
        if chatml_in and chatml_path.is_file():
            bak_cm = chatml_path.with_suffix(chatml_path.suffix + ".bak")
            shutil.copy2(chatml_path, bak_cm)
            print(f"filter-oversized-processed: backup {bak_cm}", file=sys.stderr)

    nd_path.write_text("\n".join(kept_lines) + ("\n" if kept_lines else ""), encoding="utf-8")

    with answers_path.open("w", encoding="utf-8", newline="\n") as fh:
        for tid in sorted(kept_answers.keys()):
            fh.write(json.dumps(kept_answers[tid], ensure_ascii=False) + "\n")

    if chatml_in:
        chatml_path.write_text(
            "\n".join(chatml_kept_lines) + ("\n" if chatml_kept_lines else ""), encoding="utf-8"
        )

    print(
        f"filter-oversized-processed: wrote {nd_path} and {answers_path}"
        + (f" and {chatml_path}" if chatml_in else ""),
        file=sys.stderr,
    )
    return 0


def main() -> None:
    p = argparse.ArgumentParser(
        description=(
            "Remove oversized tickets from tickets.ndjson and drop matching rows from "
            "dataset stage_2_audit.jsonl and chatml.jsonl when present "
            "(same per-field token limit as stage 2 to-ndjson for tickets)."
        )
    )
    p.add_argument(
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder with stage_2_audit.jsonl",
    )
    p.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Working directory for resolving tickets path from config (default: .)",
    )
    p.add_argument(
        "--tickets",
        type=Path,
        default=None,
        help="Override tickets NDJSON path (default: configuration.yaml input)",
    )
    p.add_argument(
        "--max-field-tokens",
        type=int,
        default=16384,
        metavar="N",
        help="Per-field token ceiling, tiktoken o200k_base (default: 16384)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Print drops and counts only; do not write files",
    )
    p.add_argument(
        "--no-backup",
        action="store_true",
        help="Do not write .bak copies before overwriting",
    )
    args = p.parse_args()
    raise SystemExit(
        run_filter_oversized_processed(
            dataset_dir=args.dataset_dir,
            base_dir=args.base_dir,
            tickets_path=args.tickets,
            max_field_tokens=args.max_field_tokens,
            dry_run=args.dry_run,
            no_backup=args.no_backup,
        )
    )


if __name__ == "__main__":
    main()
