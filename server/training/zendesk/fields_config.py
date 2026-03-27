from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ProjectionError(ValueError):
    """Invalid source record or config for projection."""


@dataclass(frozen=True)
class FieldsConfig:
    schema_version: int
    root_include: tuple[str, ...]
    ticket_include: tuple[str, ...]
    ticket_required: tuple[str, ...]
    ticket_via_paths: tuple[str, ...] | None
    comment_include: tuple[str, ...]
    comment_required: tuple[str, ...]


def load_fields_config(path: Path) -> FieldsConfig:
    raw_text = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(raw_text)
    if not isinstance(doc, dict):
        raise ProjectionError(f"fields config {path}: root must be a mapping")

    sv = doc.get("schema_version", 1)
    if not isinstance(sv, int):
        raise ProjectionError(f"fields config {path}: schema_version must be an integer")

    root = doc.get("root") or {}
    ticket = doc.get("ticket") or {}
    comments = doc.get("comments") or {}
    each = comments.get("each") or {}

    root_inc = _as_str_tuple(root.get("include"), path, "root.include")
    ticket_inc = _as_str_tuple(ticket.get("include"), path, "ticket.include")
    ticket_req = ticket.get("required")
    if ticket_req is None:
        ticket_req_t = ticket_inc
    else:
        ticket_req_t = _as_str_tuple(ticket_req, path, "ticket.required")

    via_pick_raw = ticket.get("via_pick")
    ticket_via_paths: tuple[str, ...] | None
    if via_pick_raw is None:
        ticket_via_paths = None
    else:
        if not isinstance(via_pick_raw, list) or not all(isinstance(x, str) for x in via_pick_raw):
            raise ProjectionError(f"fields config {path}: ticket.via_pick must be a list of strings")
        ticket_via_paths = tuple(via_pick_raw)
        if not ticket_via_paths:
            raise ProjectionError(f"fields config {path}: ticket.via_pick must be non-empty when set")
        if "via" not in ticket_inc:
            raise ProjectionError(f"fields config {path}: ticket.via_pick requires 'via' in ticket.include")

    c_inc = _as_str_tuple(each.get("include"), path, "comments.each.include")
    c_req = each.get("required")
    if c_req is None:
        c_req_t = c_inc
    else:
        c_req_t = _as_str_tuple(c_req, path, "comments.each.required")

    if not ticket_inc:
        raise ProjectionError(f"fields config {path}: ticket.include must be non-empty")
    if not c_inc:
        raise ProjectionError(f"fields config {path}: comments.each.include must be non-empty")

    for k in ticket_req_t:
        if k not in ticket_inc:
            raise ProjectionError(f"fields config {path}: ticket.required key {k!r} not in ticket.include")
    for k in c_req_t:
        if k not in c_inc:
            raise ProjectionError(f"fields config {path}: comments.each.required key {k!r} not in include")

    return FieldsConfig(
        schema_version=sv,
        root_include=root_inc,
        ticket_include=ticket_inc,
        ticket_required=ticket_req_t,
        ticket_via_paths=ticket_via_paths,
        comment_include=c_inc,
        comment_required=c_req_t,
    )


def _as_str_tuple(val: Any, path: Path, label: str) -> tuple[str, ...]:
    if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
        raise ProjectionError(f"fields config {path}: {label} must be a list of strings")
    return tuple(val)


_MISSING = object()


def project_via_paths(via: dict[str, Any], paths: tuple[str, ...]) -> dict[str, Any]:
    """
    Build a pruned `ticket.via` from dot-paths (e.g. channel, source.from.address).
    Paths whose keys are absent (e.g. empty `source.from` on web tickets) are skipped — no error.
    """
    out: dict[str, Any] = {}
    for path in paths:
        parts = path.split(".")
        value = _get_path_optional(via, parts)
        if value is _MISSING:
            continue
        _merge_set_path(out, parts, value)
    return out


def _get_path_optional(obj: Any, parts: list[str]) -> Any:
    cur: Any = obj
    for p in parts:
        if not isinstance(cur, dict) or p not in cur:
            return _MISSING
        cur = cur[p]
    return cur


def _merge_set_path(out: dict[str, Any], parts: list[str], value: Any) -> None:
    if len(parts) == 1:
        out[parts[0]] = value
        return
    k = parts[0]
    if k not in out:
        out[k] = {}
    sub = out[k]
    if not isinstance(sub, dict):
        raise ProjectionError(f"merge_set_path: {k!r} is not an object")
    _merge_set_path(sub, parts[1:], value)


def project_record(record: dict[str, Any], cfg: FieldsConfig) -> dict[str, Any]:
    """Build pruned record: root metadata + ticket + comments (same shape as stage 1)."""
    out: dict[str, Any] = {}

    for k in cfg.root_include:
        if k not in record:
            raise ProjectionError(f"root: missing key {k!r}")
        out[k] = record[k]

    raw_ticket = record.get("ticket")
    if not isinstance(raw_ticket, dict):
        raise ProjectionError("ticket: must be a JSON object")

    out["ticket"] = _project_ticket(raw_ticket, cfg)

    raw_comments = record.get("comments")
    if not isinstance(raw_comments, list):
        raise ProjectionError("comments: must be a JSON array")

    pruned_comments: list[dict[str, Any]] = []
    for i, c in enumerate(raw_comments):
        if not isinstance(c, dict):
            raise ProjectionError(f"comments[{i}]: must be a JSON object")
        pruned_comments.append(
            _project_object(c, cfg.comment_include, cfg.comment_required, f"comments[{i}]")
        )
    out["comments"] = pruned_comments

    return out


def _project_ticket(raw_ticket: dict[str, Any], cfg: FieldsConfig) -> dict[str, Any]:
    has_via = "via" in cfg.ticket_include
    via_paths = cfg.ticket_via_paths

    if has_via and via_paths:
        include_eff = tuple(k for k in cfg.ticket_include if k != "via")
    else:
        include_eff = cfg.ticket_include

    base = _project_object(raw_ticket, include_eff, cfg.ticket_required, "ticket")

    if not has_via:
        if "tags" in cfg.ticket_include:
            base["tags"] = []
        return base

    raw_via = raw_ticket.get("via")
    if not isinstance(raw_via, dict):
        raise ProjectionError("ticket.via must be a JSON object")

    if via_paths:
        base["via"] = project_via_paths(raw_via, via_paths)
    else:
        base["via"] = raw_via

    if "tags" in cfg.ticket_include:
        base["tags"] = []

    return base


def _project_object(
    obj: dict[str, Any],
    include: tuple[str, ...],
    required: tuple[str, ...],
    ctx: str,
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k in include:
        if k not in obj:
            raise ProjectionError(f"{ctx}: missing key {k!r}")
        out[k] = obj[k]
    for k in required:
        if k not in out:
            raise ProjectionError(f"{ctx}: required key {k!r} missing after projection")
    return out


def validate_line_roundtrip(line: str) -> None:
    """Ensure one NDJSON line round-trips and has no embedded newlines."""
    if "\n" in line or "\r" in line:
        raise ProjectionError("serialized line contains newline")
    parsed = json.loads(line)
    if parsed is None:
        raise ProjectionError("line parses to null")
