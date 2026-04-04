"""Post–ingest export: read ``chatml.jsonl`` → filter/split → train/val/test JSONL for SFT.

Rows are produced by ingest (Phases 1–2); this stage only selects tickets (platinum, quality,
trainable filter, date window), optionally overrides assistant text from platinum, assigns splits,
and writes HF ``messages`` — no Zendesk body strip or HTML normalizer (see Phase 4 spec).
"""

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
from training.data.chatml_sft_export import (
    MinQuality,
    apply_platinum_to_messages,
    dedupe_chatml_by_ticket_id,
    load_chatml_rows,
    quality_meets_floor,
    sft_supervision_content,
    validate_export_chatml_row,
)
from training.data.split_ndjson import assign_split
from training.platinum_store import default_platinum_path, is_platinum_excluded, load_platinum

SplitMode = Literal["hash", "temporal"]
BucketName = Literal["train", "val", "test"]

# Bump when ``export_manifest.json`` fields change incompatibly.
EXPORT_MANIFEST_SCHEMA_VERSION = 8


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


def _load_system_prompt_optional(cfg: dict[str, Any], base_dir: Path) -> str | None:
    rel = cfg.get("system_prompt_file")
    if isinstance(rel, str) and rel.strip():
        p = (base_dir / rel).resolve() if not Path(rel).is_absolute() else Path(rel)
        return p.read_text(encoding="utf-8").strip()
    raw = cfg.get("system_prompt")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return None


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


def _apply_platinum_assistant_target(
    ex: dict[str, Any], platinum: dict[int, Any], *, messages: list[dict[str, Any]]
) -> bool:
    """If ``ticket_id`` has a platinum row with ideal_response, set last assistant turn. Returns True if applied."""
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
    apply_platinum_to_messages(messages, ideal)
    ex["messages"] = messages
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


def _build_training_record(
    *,
    row: dict[str, Any],
    messages_work: list[dict[str, Any]],
) -> dict[str, Any]:
    msgs = copy.deepcopy(messages_work)
    rec: dict[str, Any] = {
        "messages": msgs,
        "ticket_id": row["ticket_id"],
        "comment_idx": row.get("comment_idx"),
        "answered": bool(row.get("answered")),
        "suppressed": bool(row.get("suppressed", False)),
        "gold_from_role": row.get("gold_from_role"),
        "question_quality": row.get("question_quality"),
    }
    qconf = row.get("question_quality_confidence")
    if isinstance(qconf, str):
        rec["question_quality_confidence"] = qconf
    return rec


def run_export_sft(
    *,
    dataset_dir: Path,
    sft_config_path: Path | None,
    trainable_only: bool,
    only_assistant: bool = True,
    split_mode: SplitMode,
    seed: str,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    as_of: datetime | None,
    out_dir: Path | None,
    base_dir: Path | None,
    platinum_path: Path | None = None,
    min_quality: MinQuality = "med",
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

    chatml_path = ds_dir / "chatml.jsonl"
    if not chatml_path.is_file():
        print(f"export-sft: chatml.jsonl not found: {chatml_path}", file=sys.stderr)
        return 1

    skip_empty_answered_target = merged.get("skip_empty_answered_target", True)
    if not isinstance(skip_empty_answered_target, bool):
        print("export-sft: skip_empty_answered_target must be a boolean", file=sys.stderr)
        return 1

    _ = _load_system_prompt_optional(merged, base)

    bounds: DateWindowBounds | None = None
    if "date_window" in merged and merged["date_window"] is not None:
        bounds = parse_date_window_from_config(merged)
    elif "date_window" in exp_cfg and exp_cfg["date_window"] is not None:
        bounds = parse_date_window_from_config(exp_cfg)

    experiment_name = exp_cfg.get("experiment", ds_dir.name)
    if not isinstance(experiment_name, str):
        experiment_name = str(ds_dir.name)

    ticket_index = _index_tickets(ndjson_path)
    raw_rows = load_chatml_rows(chatml_path)
    chatml_rows = dedupe_chatml_by_ticket_id(raw_rows)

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
    skipped_quality = 0
    skipped_suppressed = 0
    skipped_customer_gold = 0

    for row in chatml_rows:
        errs = validate_export_chatml_row(row)
        if errs:
            print(
                f"export-sft: invalid chatml row ticket_id={row.get('ticket_id')!r}: "
                + "; ".join(errs),
                file=sys.stderr,
            )
            return 1

        tid = row["ticket_id"]
        rec = ticket_index.get(tid)
        if rec is None:
            skipped_no_ticket += 1
            continue
        if bounds is not None and not ticket_rec_matches_date_window(rec, bounds):
            skipped_dw += 1
            continue

        qq = row.get("question_quality")
        if isinstance(qq, str) and not quality_meets_floor(qq, min_quality):
            skipped_quality += 1
            continue

        if bool(row.get("suppressed", False)):
            skipped_suppressed += 1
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

        messages_work = copy.deepcopy(row["messages"])
        ex = _build_training_record(row=row, messages_work=messages_work)

        if is_platinum_excluded(platinum, ex.get("ticket_id")):
            skipped_platinum_excluded += 1
            conv_ex = copy.deepcopy(row["messages"])
            ex_side = _build_training_record(row=row, messages_work=conv_ex)
            clean_ex = {k: v for k, v in ex_side.items() if not k.startswith("__")}
            excluded_rows.append(clean_ex)
            continue

        _apply_platinum_assistant_target(ex, platinum, messages=messages_work)

        msgs_list = ex.get("messages", [])
        if (
            skip_empty_answered_target
            and bool(ex.get("answered"))
            and not sft_supervision_content(msgs_list, row).strip()
        ):
            skipped_empty_answered_target += 1
            continue
        if trainable_only and not ex["answered"]:
            continue

        if only_assistant and row.get("gold_from_role") != "agent":
            skipped_customer_gold += 1
            continue

        t_inner = rec.get("ticket")
        dt = ticket_datetime_utc(t_inner, "created_at") if isinstance(t_inner, dict) else None
        ex["__ts__"] = dt
        built.append(ex)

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
        "export_row_format": "chatml_messages",
        "min_quality": min_quality,
        "dataset_dir": str(ds_dir),
        "experiment_name": experiment_name,
        "chatml_jsonl": str(chatml_path),
        "chatml_sha256": _sha256_file(chatml_path),
        "tickets_ndjson": str(ndjson_path),
        "sft_config": str(sft_path),
        "sft_export_config_sha256": sft_export_config_sha256,
        "system_prompt_file": sys_rel,
        "system_prompt_sha256": system_prompt_sha256,
        "trainable_only": trainable_only,
        "only_assistant": only_assistant,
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
            "quality_below_floor": skipped_quality,
            "suppressed": skipped_suppressed,
            "gold_from_customer": skipped_customer_gold,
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
    retained = len(buckets["train"]) + len(buckets["val"]) + len(buckets["test"])
    only_asst_line = ""
    if only_assistant:
        only_asst_line = (
            f"\n  only_assistant: skipped gold_from_role=customer={skipped_customer_gold} "
            f"(customer answered own ticket); rows_in_splits={retained} (agent gold only)"
        )
    else:
        only_asst_line = (
            f"\n  only_assistant: off (customer-gold rows included); rows_in_splits={retained}"
        )
    print(
        f"export-sft: wrote {out_root}/train.jsonl, val.jsonl, test.jsonl, excluded.jsonl "
        f"(ChatML messages, split {split_mode})\n"
        f"  Date window: {header}\n"
        f"  Counts: train={len(buckets['train'])} val={len(buckets['val'])} test={len(buckets['test'])} "
        f"excluded={len(excluded_rows)}\n"
        f"  Skipped: no_ticket={skipped_no_ticket} invalid={skipped_invalid} "
        f"quality_below_floor={skipped_quality} "
        f"empty_answered_target={skipped_empty_answered_target} suppressed={skipped_suppressed} date_window={skipped_dw} "
        f"as_of={skipped_as_of} temporal_no_ts={skipped_no_ts}"
        f"{only_asst_line}"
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
