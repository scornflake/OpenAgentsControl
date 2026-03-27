from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

from training.zendesk.authors_config import load_author_map, validate_agent_comment_authors
from training.zendesk.body_strip import (
    BodyStripConfig,
    apply_body_strip_to_record,
    load_body_strip_config,
    ticket_has_diagnostic_or_crash_noise,
)
from training.zendesk.fields_config import (
    FieldsConfig,
    ProjectionError,
    load_fields_config,
    project_record,
    validate_line_roundtrip,
)
from training.zendesk.spam import skip_reason_for_stored_export
from training.zendesk.ticket_field_tokens import (
    DEFAULT_TIKTOKEN_ENCODING,
    skip_reason_oversized_fields,
)


def _iter_ticket_paths(data_dir: Path) -> list[Path]:
    """Per-ticket exports are numeric `{id}.json`; skip sync_state.json and other files."""
    out: list[Path] = []
    for p in sorted(data_dir.glob("*.json")):
        stem = p.stem
        if stem == "sync_state":
            continue
        if stem.isdigit():
            out.append(p)
    return out


def _ticket_id_from_record(record: dict[str, Any], path: Path) -> int:
    t = record.get("ticket")
    if isinstance(t, dict) and type(t.get("id")) is int:
        return t["id"]
    return int(path.stem)


def _project_record_for_ndjson(path: Path, record: dict[str, Any], cfg: FieldsConfig) -> dict[str, Any]:
    projected = project_record(record, cfg)
    tid = projected["ticket"].get("id")
    if type(tid) is not int:
        raise ProjectionError(f"ticket.id must be an integer, got {type(tid).__name__!r}")
    if tid != int(path.stem):
        raise ProjectionError(
            f"ticket.id {tid} does not match source filename {path.name} (expected {path.stem})"
        )
    return projected


def run_to_ndjson(args: argparse.Namespace) -> int:
    data_dir = Path(args.data_dir)
    out_path = Path(args.output)
    full: bool = bool(args.full)

    if not data_dir.is_dir():
        print(f"to-ndjson: input directory does not exist or is not a directory: {data_dir}", file=sys.stderr)
        return 1

    cfg: FieldsConfig | None = None
    if not full:
        cfg_path = Path(args.fields_config)
        if not cfg_path.is_file():
            print(
                f"to-ndjson: fields config not found: {cfg_path} "
                f"(use --full to dump full records, or pass --fields-config)",
                file=sys.stderr,
            )
            return 1
        try:
            cfg = load_fields_config(cfg_path)
        except ProjectionError as e:
            print(f"to-ndjson: invalid fields config: {e}", file=sys.stderr)
            return 1

    body_strip_cfg: BodyStripConfig | None = None
    if not full:
        strip_path = Path(getattr(args, "body_strip_config", "config/zendesk_body_strip.yaml"))
        if not strip_path.is_file():
            print(f"to-ndjson: body strip config not found: {strip_path}", file=sys.stderr)
            return 1
        try:
            body_strip_cfg = load_body_strip_config(strip_path)
        except ProjectionError as e:
            print(f"to-ndjson: invalid body strip config: {e}", file=sys.stderr)
            return 1

    strip_verbose = bool(getattr(args, "body_strip_verbose", False))
    if strip_verbose:

        def _strip_verbose_emit(ticket_id: int, field: str, kind: str, detail: str) -> None:
            print(
                f"to-ndjson: strip ticket {ticket_id} {field} {kind} ({detail})",
                file=sys.stderr,
            )

        strip_verbose_emit: Callable[[int, str, str, str], None] | None = _strip_verbose_emit
    else:
        strip_verbose_emit = None

    validate_agent_authors: bool = bool(getattr(args, "validate_agent_authors", False))
    author_map: dict[int, str] | None = None
    if validate_agent_authors:
        authors_path = Path(getattr(args, "authors_config", "config/zendesk_author_ids.yaml"))
        if not authors_path.is_file():
            print(
                f"to-ndjson: --validate-agent-authors requires {authors_path}",
                file=sys.stderr,
            )
            return 1
        try:
            author_map = load_author_map(authors_path)
        except ProjectionError as e:
            print(f"to-ndjson: invalid authors config: {e}", file=sys.stderr)
            return 1

    paths = _iter_ticket_paths(data_dir)
    if not paths:
        print(f"to-ndjson: no per-ticket JSON files found under {data_dir}", file=sys.stderr)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)

    written = 0
    skipped_spam = 0
    skipped_diagnostic = 0
    skipped_oversized = 0
    skip_reasons: dict[str, int] = {}

    max_field_tokens = int(getattr(args, "max_field_tokens", 16384))
    token_enc = None
    if max_field_tokens > 0:
        import tiktoken

        token_enc = tiktoken.get_encoding(DEFAULT_TIKTOKEN_ENCODING)

    fd, tmp_name = tempfile.mkstemp(
        suffix=".ndjson.tmp",
        prefix="tickets_",
        dir=str(out_path.parent),
        text=True,
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            for path in paths:
                try:
                    text = path.read_text(encoding="utf-8")
                    record: dict[str, Any] = json.loads(text)
                except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
                    print(f"to-ndjson: abort {path}: {e}", file=sys.stderr)
                    return 1

                if not isinstance(record, dict):
                    print(f"to-ndjson: abort {path}: root JSON must be an object", file=sys.stderr)
                    return 1

                reason = skip_reason_for_stored_export(record)
                if reason is not None:
                    tid = _ticket_id_from_record(record, path)
                    print(f"to-ndjson: skip ticket {tid} ({reason}) source={path}", file=sys.stderr)
                    skip_reasons[reason] = skip_reasons.get(reason, 0) + 1
                    skipped_spam += 1
                    continue

                try:
                    if full:
                        out_obj = dict(record)
                    else:
                        assert cfg is not None
                        out_obj = _project_record_for_ndjson(path, record, cfg)
                        tid = out_obj["ticket"].get("id")
                        assert isinstance(tid, int)
                        if body_strip_cfg is not None and ticket_has_diagnostic_or_crash_noise(
                            out_obj, body_strip_cfg
                        ):
                            print(
                                f"to-ndjson: skip ticket {tid} (diagnostic_or_crash) source={path}",
                                file=sys.stderr,
                            )
                            r = "diagnostic_or_crash"
                            skip_reasons[r] = skip_reasons.get(r, 0) + 1
                            skipped_diagnostic += 1
                            continue
                        if body_strip_cfg is not None:
                            apply_body_strip_to_record(
                                out_obj,
                                body_strip_cfg,
                                ticket_id=tid,
                                verbose_emit=strip_verbose_emit,
                            )
                    if validate_agent_authors and author_map is not None:
                        validate_agent_comment_authors(
                            out_obj,
                            author_map,
                            ticket_ctx=str(path),
                        )
                except ProjectionError as e:
                    print(f"to-ndjson: abort {path}: {e}", file=sys.stderr)
                    return 1

                if token_enc is not None:
                    os_reason = skip_reason_oversized_fields(
                        out_obj,
                        enc=token_enc,
                        max_tokens=max_field_tokens,
                    )
                    if os_reason is not None:
                        tid = _ticket_id_from_record(record, path)
                        print(
                            f"to-ndjson: skip ticket {tid} ({os_reason}) source={path}",
                            file=sys.stderr,
                        )
                        skip_reasons[os_reason] = skip_reasons.get(os_reason, 0) + 1
                        skipped_oversized += 1
                        continue

                line = json.dumps(out_obj, ensure_ascii=False, separators=(",", ":"))
                try:
                    validate_line_roundtrip(line)
                except ProjectionError as e:
                    print(f"to-ndjson: abort {path}: {e}", file=sys.stderr)
                    return 1

                fh.write(line)
                fh.write("\n")
                written += 1

        try:
            os.replace(tmp_path, out_path)
        except OSError as e:
            print(f"to-ndjson: abort replacing output file: {e}", file=sys.stderr)
            return 1
    except OSError as e:
        print(f"to-ndjson: abort writing output: {e}", file=sys.stderr)
        return 1
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass

    parts = [f"wrote {written} record(s) to {out_path}"]
    if skipped_spam:
        parts.append(f"skipped filtered: {skipped_spam}")
    if skipped_diagnostic:
        parts.append(f"skipped diagnostic_or_crash: {skipped_diagnostic}")
    if skipped_oversized:
        parts.append(f"skipped oversized: {skipped_oversized}")
    if skip_reasons:
        detail = ", ".join(f"{k}={v}" for k, v in sorted(skip_reasons.items()))
        parts.append(f"({detail})")
    return 0
