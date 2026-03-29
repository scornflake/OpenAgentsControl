"""Export stage-3 answers into Unsloth-friendly JSONL rows."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from training.data.data_preparation_layout import load_answer_selection_config
from training.data.select_answers import answer_row_is_valid_mapping, load_existing_answers
from training.zendesk.authors_config import load_author_map

DEFAULT_CONVERSATION_SYSTEM_PROMPT = "you are a customer support assistant for shinywhitebox.com"


def flat_export_ticket_desc(
    ticket: dict[str, Any],
    comments: list[dict[str, Any]],
    comment_idx: int,
) -> str:
    """Align flat ``ticket_desc`` with ``export_sft`` generic ``ticket.description`` projection."""
    if comment_idx >= 1 and comments:
        c0 = comments[0]
        body0 = (c0.get("body") or "") if isinstance(c0, dict) else ""
        return str(body0).strip()
    return str(ticket.get("description") or "").strip()


def _index_tickets(ndjson_path: Path) -> dict[int, dict[str, Any]]:
    by_id: dict[int, dict[str, Any]] = {}
    with ndjson_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                raise SystemExit(f"export-unsloth-data: {ndjson_path} line {line_no}: {e}") from e
            tid = obj.get("ticket", {}).get("id")
            if isinstance(tid, int):
                by_id[tid] = obj
    return by_id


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


def _resolve_config_path(value: str, *, dataset_dir: Path, base_dir: Path) -> Path:
    raw = Path(value)
    if raw.is_absolute():
        return raw
    cand_dataset = (dataset_dir / Path(raw).name).resolve()
    if cand_dataset.is_file():
        return cand_dataset
    return (base_dir / raw).resolve()


def _load_agent_ids(cfg: dict[str, Any], *, dataset_dir: Path, base_dir: Path) -> set[int]:
    rel = cfg.get("agent_ids_config")
    if not isinstance(rel, str) or not rel.strip():
        return set()
    path = _resolve_config_path(rel.strip(), dataset_dir=dataset_dir, base_dir=base_dir)
    if not path.is_file():
        return set()
    return set(load_author_map(path).keys())


def run_export_unsloth_data(
    *,
    dataset_dir: Path,
    answered_only: bool,
    out_path: Path | None = None,
    base_dir: Path = Path("."),
    conversations: bool = False,
    conversation_system_prompt: str = DEFAULT_CONVERSATION_SYSTEM_PROMPT,
) -> int:
    dataset_dir = dataset_dir.resolve()
    base_dir = base_dir.resolve()
    if not dataset_dir.is_dir():
        print(f"export-unsloth-data: dataset dir not found: {dataset_dir}", file=sys.stderr)
        return 1

    answers_path = dataset_dir / "answers.jsonl"
    if not answers_path.is_file():
        print(f"export-unsloth-data: answers not found: {answers_path}", file=sys.stderr)
        return 1

    cfg = load_answer_selection_config(dataset_dir)
    input_val = cfg.get("input")
    if not isinstance(input_val, str) or not input_val.strip():
        print("export-unsloth-data: answer selection config missing input path", file=sys.stderr)
        return 1

    ndjson_path = _resolve_tickets_path(input_val.strip(), dataset_dir=dataset_dir, base_dir=base_dir)
    if not ndjson_path.is_file():
        print(f"export-unsloth-data: tickets NDJSON not found: {ndjson_path}", file=sys.stderr)
        return 1

    tickets_by_id = _index_tickets(ndjson_path)
    answers_by_ticket = load_existing_answers(answers_path)
    system_prompt = conversation_system_prompt.strip() if conversations else ""
    agent_ids = _load_agent_ids(cfg, dataset_dir=dataset_dir, base_dir=base_dir) if conversations else set()
    output = out_path.resolve() if out_path is not None else (dataset_dir / "unsloth-data.jsonl")
    output.parent.mkdir(parents=True, exist_ok=True)

    wrote = 0
    skipped_invalid_answer = 0
    skipped_answered_filter = 0
    skipped_missing_ticket = 0
    skipped_bad_comment_idx = 0

    with output.open("w", encoding="utf-8", newline="\n") as fh:
        for answer in answers_by_ticket.values():
            if not answer_row_is_valid_mapping(answer):
                skipped_invalid_answer += 1
                continue

            if bool(answer.get("answered")) != answered_only:
                skipped_answered_filter += 1
                continue

            tid = answer.get("ticket_id")
            cidx = answer.get("comment_idx")
            if not isinstance(tid, int) or not isinstance(cidx, int):
                skipped_bad_comment_idx += 1
                continue

            ticket_rec = tickets_by_id.get(tid)
            if ticket_rec is None:
                skipped_missing_ticket += 1
                continue

            ticket = ticket_rec.get("ticket")
            comments = ticket_rec.get("comments")
            if not isinstance(ticket, dict) or not isinstance(comments, list) or cidx not in range(len(comments)):
                skipped_bad_comment_idx += 1
                continue

            if conversations:
                turns: list[dict[str, str]] = [{"from": "system", "value": system_prompt}]
                for i in range(cidx + 1):
                    c = comments[i] if isinstance(comments[i], dict) else {}
                    author_id = c.get("author_id")
                    role = "gpt" if isinstance(author_id, int) and author_id in agent_ids else "human"
                    turns.append(
                        {
                            "from": role,
                            "value": str(c.get("body") or "").strip(),
                        }
                    )
                out_row = {"ticket_id": tid, "conversations": turns}
            else:
                chosen = comments[cidx] if isinstance(comments[cidx], dict) else {}
                answer_text = str(chosen.get("body") or "").strip()
                out_row = {
                    "ticket_id": tid,
                    "comment_idx": cidx,
                    "ticket_desc": flat_export_ticket_desc(ticket, comments, cidx),
                    "ticket_summary": str(answer.get("ticket_summary") or "").strip(),
                    "answered": bool(answer.get("answered")),
                    "answer": answer_text,
                    "comments_summary": str(answer.get("comments_summary") or "").strip(),
                    "created_at": str(answer.get("created_at") or "").strip(),
                }
            fh.write(json.dumps(out_row, ensure_ascii=False) + "\n")
            wrote += 1

    print(f"export-unsloth-data: dataset={dataset_dir}")
    print(f"  filter: {'answered=true only' if answered_only else 'answered=false only'}")
    print(f"  mode: {'conversations' if conversations else 'flat'}")
    print(f"  answers: {answers_path}")
    print(f"  tickets: {ndjson_path}")
    print(f"  output:  {output}")
    print(
        "  rows: "
        f"written={wrote}, "
        f"skipped_invalid_answer={skipped_invalid_answer}, "
        f"skipped_answered_filter={skipped_answered_filter}, "
        f"skipped_missing_ticket={skipped_missing_ticket}, "
        f"skipped_bad_comment_idx={skipped_bad_comment_idx}"
    )
    return 0
