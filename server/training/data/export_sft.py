"""Post–stage-3 export: join tickets NDJSON + experiment answers.jsonl → generic JSONL for SFT."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any, Literal

import yaml

from training.data.data_preparation_layout import load_answer_selection_config
from training.data.date_window import (
    DateWindowBounds,
    format_date_window_header,
    parse_date_window_from_config,
    ticket_datetime_utc,
    ticket_rec_matches_date_window,
)
from training.data.select_answers import (
    answer_row_is_valid_mapping,
    classify_comments,
    load_existing_answers,
)
from training.data.split_ndjson import assign_split
from training.platinum_store import default_platinum_path, is_platinum_excluded, load_platinum
from training.zendesk.body_strip import (
    BodyStripConfig,
    apply_body_strip_to_record,
    load_body_strip_config,
    strip_one_text,
    ticket_has_diagnostic_or_crash_noise,
)

SplitMode = Literal["hash", "temporal"]
BucketName = Literal["train", "val", "test"]

# Bump when ``export_manifest.json`` fields change incompatibly.
EXPORT_MANIFEST_SCHEMA_VERSION = 4


def _load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise SystemExit(f"export-sft: config not found: {path}")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise SystemExit(f"export-sft: {path} root must be a mapping")
    return doc


def _system_prompt_file_for_manifest(cfg: dict[str, Any], base_dir: Path) -> tuple[str | None, Path | None]:
    """Relative path under base_dir for manifest, and absolute path for hashing. None if inline-only."""
    rel = cfg.get("system_prompt_file")
    if isinstance(rel, str) and rel.strip():
        abs_p = (base_dir / rel).resolve() if not Path(rel).is_absolute() else Path(rel).resolve()
        try:
            rel_out = str(abs_p.relative_to(base_dir.resolve()))
        except ValueError:
            rel_out = str(rel)
        return rel_out, abs_p
    return None, None


def _load_system_prompt(cfg: dict[str, Any], base_dir: Path) -> str:
    rel = cfg.get("system_prompt_file")
    if isinstance(rel, str) and rel.strip():
        p = (base_dir / rel).resolve() if not Path(rel).is_absolute() else Path(rel)
        return p.read_text(encoding="utf-8").strip()
    raw = cfg.get("system_prompt")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    raise SystemExit("export-sft: set system_prompt_file or system_prompt in config")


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
                raise SystemExit(f"export-sft: {ndjson_path} line {line_no}: {e}") from e
            tid = obj.get("ticket", {}).get("id")
            if isinstance(tid, int):
                by_id[tid] = obj
    return by_id


def _load_agent_ids(path: Path) -> set[int]:
    doc = _load_yaml_mapping(path)
    authors = doc.get("authors")
    if not isinstance(authors, dict):
        raise SystemExit(f"export-sft: {path} must contain authors: {{id: name}}")
    out: set[int] = set()
    for k in authors.keys():
        if isinstance(k, int):
            out.add(k)
        elif isinstance(k, str) and k.strip().isdigit():
            out.add(int(k.strip()))
    return out


def _build_generic_row(
    ticket_rec: dict[str, Any],
    answer: dict[str, Any],
    *,
    system_text: str,
    y_none: str,
    body_cfg: BodyStripConfig,
    agent_ids: set[int],
) -> dict[str, Any] | None:
    tid = answer.get("ticket_id")
    if not isinstance(tid, int):
        return None
    if not answer_row_is_valid_mapping(answer):
        return None

    idx_val = answer.get("comment_idx")
    if not isinstance(idx_val, int):
        return None

    rec = copy.deepcopy(ticket_rec)
    if ticket_has_diagnostic_or_crash_noise(rec, body_cfg):
        return None
    apply_body_strip_to_record(rec, body_cfg, ticket_id=tid)

    ticket = rec.get("ticket")
    comments = rec.get("comments")
    if not isinstance(ticket, dict) or not isinstance(comments, list):
        return None

    n = len(comments)
    if idx_val not in range(n):
        return None

    requester_id = ticket.get("requester_id")
    if not isinstance(requester_id, int):
        return None

    roles = classify_comments(comments, agent_ids, requester_id)
    k = idx_val
    # Prior thread for prompts: comments [1, k-1] only; opening text is comments[0] in ticket.description (k>=1).
    answered = bool(answer.get("answered"))
    ts = answer.get("ticket_summary")
    if not isinstance(ts, str):
        ts = ""

    if answered:
        body_raw = (comments[k].get("body") or "") if k < len(comments) else ""
        assistant_content = strip_one_text(body_raw, body_cfg).strip()
        if not assistant_content:
            assistant_content = body_raw.strip()
    else:
        assistant_content = y_none.strip()

    prior_comments: list[dict[str, Any]] = []
    for i in range(1, k):
        if i >= len(comments):
            break
        c = comments[i]
        role = roles[i] if i < len(roles) else "Unknown"
        body = (c.get("body") or "") if isinstance(c, dict) else ""
        pub = bool(c.get("public", True)) if isinstance(c, dict) else True
        prior_comments.append(
            {
                "role": role,
                "public": pub,
                "body": str(body).strip(),
            }
        )

    if k >= 1 and comments:
        c0 = comments[0]
        body0 = (c0.get("body") or "") if isinstance(c0, dict) else ""
        opening_description = str(body0).strip()
    else:
        opening_description = str(ticket.get("description") or "").strip()

    ticket_payload: dict[str, Any] = {
        "subject": str(ticket.get("subject") or "").strip(),
        "tags": [],
        "description": opening_description,
    }

    return {
        "system_prompt": system_text,
        "ticket": ticket_payload,
        "prior_comments": prior_comments,
        "ticket_summary": ts.strip(),
        "assistant_target": assistant_content,
        "ticket_id": tid,
        "comment_idx": k,
        "answered": answered,
        "target_public": bool(comments[k].get("public", True)) if isinstance(comments[k], dict) else True,
    }


def _apply_platinum_assistant_target(ex: dict[str, Any], platinum: dict[int, Any]) -> bool:
    """If ``ticket_id`` has a platinum row, set ``assistant_target`` from ``ideal_response``. Returns True if applied."""
    ex.pop("__platinum_applied__", None)
    tid = ex.get("ticket_id")
    if not isinstance(tid, int) or not platinum:
        return False
    pr = platinum.get(tid)
    if pr is None or getattr(pr, "excluded", False):
        return False
    ideal = getattr(pr, "ideal_response", None)
    if not isinstance(ideal, str):
        return False
    ex["assistant_target"] = ideal.strip()
    ex["__platinum_applied__"] = True
    return True


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _split_counts(n: int, train_r: float, val_r: float, test_r: float) -> tuple[int, int, int]:
    if abs(train_r + val_r + test_r - 1.0) > 1e-9:
        raise ValueError("ratios must sum to 1.0")
    n_train = int(n * train_r)
    n_val = int(n * val_r)
    n_test = n - n_train - n_val
    if n_test < 0:
        n_test = 0
    return n_train, n_val, n_test


def assign_temporal_split(
    items: list[dict[str, Any]],
    *,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
) -> list[tuple[dict[str, Any], BucketName]]:
    """Sort by ticket `created_at` on embedded `__ts__` (must be set)."""
    keyed: list[tuple[datetime, dict[str, Any]]] = []
    for ex in items:
        ts = ex.get("__ts__")
        if not isinstance(ts, datetime):
            continue
        keyed.append((ts, ex))
    keyed.sort(key=lambda x: x[0])
    n = len(keyed)
    n_train, n_val, n_test = _split_counts(n, train_ratio, val_ratio, test_ratio)
    out: list[tuple[dict[str, Any], BucketName]] = []
    for i, (_, ex) in enumerate(keyed):
        if i < n_train:
            out.append((ex, "train"))
        elif i < n_train + n_val:
            out.append((ex, "val"))
        else:
            out.append((ex, "test"))
    return out


def run_export_sft(
    *,
    dataset_dir: Path,
    sft_config_path: Path | None,
    answered_only: bool,
    split_mode: SplitMode,
    seed: str,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    as_of: datetime | None,
    out_dir: Path | None,
    base_dir: Path | None,
    platinum_path: Path | None = None,
) -> int:
    """Build train/val/test JSONL under ``out_dir`` (default: dataset_dir/sft). Return exit code."""
    base = base_dir if base_dir is not None else Path.cwd()
    ds_dir = dataset_dir.resolve()
    exp_cfg = load_answer_selection_config(ds_dir)

    sft_path = sft_config_path.resolve() if sft_config_path else (base / "config/sft_export.yaml").resolve()
    sft_cfg = _load_yaml_mapping(sft_path)
    merged: dict[str, Any] = dict(sft_cfg)

    ndjson_rel = exp_cfg.get("input")
    if not isinstance(ndjson_rel, str) or not ndjson_rel.strip():
        print("export-sft: experiment config missing input (tickets NDJSON path)", file=sys.stderr)
        return 1
    ndjson_path = (base / ndjson_rel).resolve() if not Path(ndjson_rel).is_absolute() else Path(ndjson_rel)

    agent_rel = exp_cfg.get("agent_ids_config")
    if not isinstance(agent_rel, str) or not agent_rel.strip():
        print("export-sft: experiment config missing agent_ids_config", file=sys.stderr)
        return 1
    agent_path = (base / agent_rel).resolve() if not Path(agent_rel).is_absolute() else Path(agent_rel)

    answers_path = ds_dir / "answers.jsonl"
    if not answers_path.is_file():
        print(f"export-sft: answers.jsonl not found: {answers_path}", file=sys.stderr)
        return 1

    body_rel = merged.get("body_strip_config", "config/zendesk_body_strip.yaml")
    if not isinstance(body_rel, str):
        print("export-sft: body_strip_config must be a string path", file=sys.stderr)
        return 1
    body_strip_path = (base / body_rel).resolve() if not Path(body_rel).is_absolute() else Path(body_rel)
    body_cfg = load_body_strip_config(body_strip_path)

    y_none = merged.get("y_none")
    if not isinstance(y_none, str) or not y_none.strip():
        print("export-sft: y_none must be a non-empty string in config", file=sys.stderr)
        return 1
    skip_empty_answered_target = merged.get("skip_empty_answered_target", True)
    if not isinstance(skip_empty_answered_target, bool):
        print("export-sft: skip_empty_answered_target must be a boolean", file=sys.stderr)
        return 1

    system_text = _load_system_prompt(merged, base)

    bounds: DateWindowBounds | None = None
    if "date_window" in merged and merged["date_window"] is not None:
        bounds = parse_date_window_from_config(merged)
    elif "date_window" in exp_cfg and exp_cfg["date_window"] is not None:
        bounds = parse_date_window_from_config(exp_cfg)

    experiment_name = exp_cfg.get("experiment", ds_dir.name)
    if not isinstance(experiment_name, str):
        experiment_name = str(ds_dir.name)

    agent_ids = _load_agent_ids(agent_path)
    ticket_index = _index_tickets(ndjson_path)
    answers_map = load_existing_answers(answers_path)

    resolved_platinum = (
        platinum_path.resolve()
        if platinum_path is not None
        else default_platinum_path(base.resolve())
    )
    platinum = load_platinum(resolved_platinum)

    built: list[dict[str, Any]] = []
    excluded_rows: list[dict[str, Any]] = []
    skipped_no_ticket = 0
    skipped_invalid = 0
    skipped_dw = 0
    skipped_as_of = 0
    skipped_no_ts = 0
    skipped_empty_answered_target = 0
    skipped_platinum_excluded = 0

    for tid, ans in answers_map.items():
        rec = ticket_index.get(tid)
        if rec is None:
            skipped_no_ticket += 1
            continue
        if bounds is not None and not ticket_rec_matches_date_window(rec, bounds):
            skipped_dw += 1
            continue

        t = rec.get("ticket")
        if isinstance(t, dict) and as_of is not None:
            dt = ticket_datetime_utc(t, "created_at")
            if dt is None:
                skipped_as_of += 1
                continue
            if dt > as_of:
                skipped_as_of += 1
                continue

        ex = _build_generic_row(
            rec,
            ans,
            system_text=system_text,
            y_none=y_none,
            body_cfg=body_cfg,
            agent_ids=agent_ids,
        )
        if ex is None:
            skipped_invalid += 1
            continue
        if is_platinum_excluded(platinum, ex.get("ticket_id")):
            skipped_platinum_excluded += 1
            clean_ex = {k: v for k, v in ex.items() if not k.startswith("__")}
            excluded_rows.append(clean_ex)
            continue
        _apply_platinum_assistant_target(ex, platinum)
        if (
            skip_empty_answered_target
            and bool(ex.get("answered"))
            and not str(ex.get("assistant_target") or "").strip()
        ):
            skipped_empty_answered_target += 1
            continue
        if answered_only and not ex["answered"]:
            continue

        t_inner = rec.get("ticket")
        dt = ticket_datetime_utc(t_inner, "created_at") if isinstance(t_inner, dict) else None
        ex["__ts__"] = dt
        built.append(ex)

    # Temporal split requires timestamps
    if split_mode == "temporal":
        valid_for_split: list[dict[str, Any]] = []
        for ex in built:
            if ex.get("__ts__") is None:
                skipped_no_ts += 1
                continue
            valid_for_split.append(ex)
        built = valid_for_split

    buckets: dict[str, list[dict[str, Any]]] = {"train": [], "val": [], "test": []}
    platinum_applied_rows = 0

    if split_mode == "hash":
        for ex in built:
            tid = ex["ticket_id"]
            sp = assign_split(tid, seed, train_ratio, val_ratio, test_ratio)
            if ex.get("__platinum_applied__"):
                platinum_applied_rows += 1
            clean = {k: v for k, v in ex.items() if not k.startswith("__")}
            buckets[sp].append(clean)
    else:
        pairs = assign_temporal_split(built, train_ratio=train_ratio, val_ratio=val_ratio, test_ratio=test_ratio)
        for ex, sp in pairs:
            if ex.get("__platinum_applied__"):
                platinum_applied_rows += 1
            clean = {k: v for k, v in ex.items() if not k.startswith("__")}
            buckets[sp].append(clean)

    out_root = out_dir.resolve() if out_dir else (ds_dir / "sft")
    out_root.mkdir(parents=True, exist_ok=True)

    def _write_split(name: str, rows: list[dict[str, Any]]) -> None:
        p = out_root / f"{name}.jsonl"
        with p.open("w", encoding="utf-8", newline="\n") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    _write_split("train", buckets["train"])
    _write_split("val", buckets["val"])
    _write_split("test", buckets["test"])
    _write_split("excluded", excluded_rows)

    sys_rel, sys_abs = _system_prompt_file_for_manifest(merged, base)
    system_prompt_sha256 = _sha256_file(sys_abs) if sys_abs is not None else None
    sft_export_config_sha256 = _sha256_file(sft_path)

    manifest: dict[str, Any] = {
        "schema_version": EXPORT_MANIFEST_SCHEMA_VERSION,
        "ticket_description_projection": "comments0_body_when_comment_idx_ge_1_else_zendesk_description",
        "prior_comments_indices": "1_through_comment_idx_minus_1",
        "dataset_dir": str(ds_dir),
        "experiment_name": experiment_name,
        "answers_jsonl": str(answers_path),
        "answers_sha256": _sha256_file(answers_path),
        "tickets_ndjson": str(ndjson_path),
        "sft_config": str(sft_path),
        "sft_export_config_sha256": sft_export_config_sha256,
        "body_strip_config": str(body_strip_path),
        "system_prompt_file": sys_rel,
        "system_prompt_sha256": system_prompt_sha256,
        "answered_only": answered_only,
        "split_mode": split_mode,
        "seed": seed,
        "train_ratio": train_ratio,
        "val_ratio": val_ratio,
        "test_ratio": test_ratio,
        "as_of_utc": as_of.isoformat() if as_of else None,
        "date_window": format_date_window_header(bounds) if bounds else None,
        "counts": {
            "train": len(buckets["train"]),
            "val": len(buckets["val"]),
            "test": len(buckets["test"]),
            "excluded": len(excluded_rows),
        },
        "skipped": {
            "no_ticket": skipped_no_ticket,
            "invalid_or_unmapped_label": skipped_invalid,
            "empty_answered_target": skipped_empty_answered_target,
            "date_window": skipped_dw,
            "as_of_cutoff": skipped_as_of,
            "temporal_missing_created_at": skipped_no_ts,
            "platinum_excluded": skipped_platinum_excluded,
        },
    }
    if resolved_platinum.is_file():
        manifest["platinum"] = {
            "path": str(resolved_platinum),
            "sha256": _sha256_file(resolved_platinum),
            "rows_loaded": len(platinum),
            "rows_applied": platinum_applied_rows,
        }
    (out_root / "export_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    header = format_date_window_header(bounds) if bounds else "(no date_window filter)"
    plat_line = ""
    if resolved_platinum.is_file():
        plat_line = (
            f"\n  Platinum: path={resolved_platinum} loaded={len(platinum)} applied_to_rows={platinum_applied_rows}"
        )
    print(
        f"export-sft: wrote {out_root}/train.jsonl, val.jsonl, test.jsonl, excluded.jsonl "
        f"(generic rows, split {split_mode})\n"
        f"  Date window: {header}\n"
        f"  Counts: train={len(buckets['train'])} val={len(buckets['val'])} test={len(buckets['test'])} "
        f"excluded={len(excluded_rows)}\n"
        f"  Skipped: no_ticket={skipped_no_ticket} invalid={skipped_invalid} "
        f"empty_answered_target={skipped_empty_answered_target} date_window={skipped_dw} "
        f"as_of={skipped_as_of} temporal_no_ts={skipped_no_ts}"
        f"{plat_line}"
    )
    return 0


def parse_as_of_cli(s: str | None) -> datetime | None:
    """Parse CLI ``--as-of`` (date or ISO datetime, UTC). None = no cutoff."""
    if s is None or not str(s).strip():
        return None
    raw = str(s).strip()
    if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
        y, m, d = int(raw[0:4]), int(raw[5:7]), int(raw[8:10])
        return datetime.combine(date(y, m, d), time.max, tzinfo=timezone.utc)
    ns = raw.replace("Z", "+00:00")
    dt = datetime.fromisoformat(ns)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt
