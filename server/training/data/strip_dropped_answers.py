"""Drop rows from **``stage_2_audit.jsonl``** and **``chatml.jsonl``** when present — any row whose
``ticket_id`` is absent from tickets NDJSON.

Use after regenerating or shrinking ``tickets.ndjson`` so you can re-export SFT / Unsloth data
without re-running stage-3 LLM selection.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

from training.data.data_preparation_layout import load_answer_selection_config, resolve_audit_jsonl_path


def _index_ticket_ids(ndjson_path: Path) -> set[int]:
    """Ticket ids present in NDJSON (same resolution as export-sft / data_preparation_layout)."""
    ids: set[int] = set()
    with ndjson_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(f"strip-dropped-answers: {ndjson_path} line {line_no}: {e}", file=sys.stderr)
                raise SystemExit(1) from e
            tid = obj.get("ticket", {}).get("id")
            if isinstance(tid, int):
                ids.add(tid)
    return ids


def _filter_chatml_jsonl_by_valid_ids(
    chatml_path: Path, *, valid_ids: set[int]
) -> tuple[list[str], int, int, int]:
    """Return kept lines and counts: nonempty_in, dropped_not_in_ndjson, dropped_bad_ticket_id."""
    kept: list[str] = []
    nonempty_in = 0
    dropped_not_in_ndjson = 0
    dropped_bad_ticket_id = 0
    if not chatml_path.is_file():
        return kept, 0, 0, 0
    with chatml_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            nonempty_in += 1
            try:
                obj: dict[str, Any] = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"strip-dropped-answers: abort {chatml_path} line {line_no}: {e}", file=sys.stderr)
                raise SystemExit(1) from e
            tid = obj.get("ticket_id")
            if not isinstance(tid, int):
                dropped_bad_ticket_id += 1
                print(
                    f"strip-dropped-answers: drop chatml line {line_no} (ticket_id not int: {tid!r})",
                    file=sys.stderr,
                )
                continue
            if tid not in valid_ids:
                dropped_not_in_ndjson += 1
                continue
            kept.append(line)
    return kept, nonempty_in, dropped_not_in_ndjson, dropped_bad_ticket_id


def _resolve_tickets_path(input_value: str, *, dataset_dir: Path, base_dir: Path) -> Path:
    raw = Path(input_value)
    if raw.is_absolute():
        return raw
    cand_base = (base_dir / raw).resolve()
    if cand_base.is_file():
        return cand_base
    cand_dataset = (dataset_dir / raw).resolve()
    if cand_dataset.is_file():
        return cand_dataset
    return cand_base


def run_strip_dropped_answers(
    *,
    dataset_dir: Path,
    base_dir: Path = Path("."),
    tickets_path: Path | None = None,
    dry_run: bool = False,
    no_backup: bool = False,
) -> int:
    ds = dataset_dir.resolve()
    base = base_dir.resolve()

    cfg = load_answer_selection_config(ds)
    if tickets_path is not None:
        nd_path = tickets_path.resolve()
    else:
        rel = cfg.get("input")
        if not isinstance(rel, str) or not rel.strip():
            print("strip-dropped-answers: configuration.yaml missing input", file=sys.stderr)
            return 1
        nd_path = _resolve_tickets_path(rel.strip(), dataset_dir=ds, base_dir=base)

    answers_path = resolve_audit_jsonl_path(ds, tool_name="strip-dropped-answers")
    if not nd_path.is_file():
        print(f"strip-dropped-answers: missing tickets NDJSON {nd_path}", file=sys.stderr)
        return 1

    valid_ids = _index_ticket_ids(nd_path)

    kept_lines: list[str] = []
    dropped_not_in_ndjson = 0
    dropped_bad_ticket_id = 0
    line_no = 0
    nonempty_in = 0

    with answers_path.open("r", encoding="utf-8") as fh:
        for raw in fh:
            line_no += 1
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            nonempty_in += 1
            try:
                obj: dict[str, Any] = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"strip-dropped-answers: abort {answers_path} line {line_no}: {e}", file=sys.stderr)
                return 1
            tid = obj.get("ticket_id")
            if not isinstance(tid, int):
                dropped_bad_ticket_id += 1
                print(
                    f"strip-dropped-answers: drop line {line_no} (ticket_id not int: {tid!r})",
                    file=sys.stderr,
                )
                continue
            if tid not in valid_ids:
                dropped_not_in_ndjson += 1
                continue
            kept_lines.append(line)

    chatml_path = ds / "chatml.jsonl"
    chatml_kept, chatml_in, chatml_drop_nd, chatml_drop_bad = _filter_chatml_jsonl_by_valid_ids(
        chatml_path, valid_ids=valid_ids
    )

    print(
        f"strip-dropped-answers: tickets_ndjson={nd_path} ticket_ids={len(valid_ids)} "
        f"answers_nonempty_lines={nonempty_in} kept={len(kept_lines)} "
        f"dropped_not_in_ndjson={dropped_not_in_ndjson} dropped_bad_ticket_id={dropped_bad_ticket_id}",
        file=sys.stderr,
    )
    if chatml_in:
        print(
            f"strip-dropped-answers: chatml.jsonl lines in={chatml_in} kept={len(chatml_kept)} "
            f"dropped_not_in_ndjson={chatml_drop_nd} dropped_bad_ticket_id={chatml_drop_bad}",
            file=sys.stderr,
        )

    if dry_run:
        print("strip-dropped-answers: dry-run — no files written", file=sys.stderr)
        return 0

    if not no_backup:
        bak = answers_path.with_suffix(answers_path.suffix + ".bak")
        shutil.copy2(answers_path, bak)
        print(f"strip-dropped-answers: backup {bak}", file=sys.stderr)
        if chatml_in:
            bak_cm = chatml_path.with_suffix(chatml_path.suffix + ".bak")
            shutil.copy2(chatml_path, bak_cm)
            print(f"strip-dropped-answers: backup {bak_cm}", file=sys.stderr)

    with answers_path.open("w", encoding="utf-8", newline="\n") as fh:
        for ln in kept_lines:
            fh.write(ln + "\n")

    if chatml_in:
        chatml_path.write_text("\n".join(chatml_kept) + ("\n" if chatml_kept else ""), encoding="utf-8")

    print(
        f"strip-dropped-answers: wrote {answers_path}" + (f" and {chatml_path}" if chatml_in else ""),
        file=sys.stderr,
    )
    return 0
