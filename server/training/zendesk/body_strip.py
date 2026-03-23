from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import yaml

from training.zendesk.fields_config import ProjectionError


@dataclass(frozen=True)
class SignatureStripConfig:
    enabled: bool
    delimiter_line: str
    min_prefix_chars: int
    delimiter_in_last_line_fraction: float
    # After "--", scan at most this many lines for the first company line (safety cap).
    max_lines_after_delimiter: int
    company_line_substrings: tuple[str, ...]


@dataclass(frozen=True)
class TrailerStripConfig:
    enabled: bool
    markers: tuple[str, ...]
    marker_in_last_chars_fraction: float
    # Match only at line start (after optional spaces/tabs), and only on one of the last N lines.
    # Handles short footers where a substring marker is not yet in the trailing char window.
    line_start_markers: tuple[str, ...]
    line_start_in_last_n_lines: int


@dataclass(frozen=True)
class BodyStripConfig:
    schema_version: int
    enabled: bool
    signature: SignatureStripConfig
    trailer: TrailerStripConfig


def load_body_strip_config(path: Path) -> BodyStripConfig:
    raw_text = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(raw_text)
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: root must be a mapping")

    sv = doc.get("schema_version", 1)
    if not isinstance(sv, int):
        raise ProjectionError(f"body strip config {path}: schema_version must be an integer")

    enabled = doc.get("enabled", True)
    if not isinstance(enabled, bool):
        raise ProjectionError(f"body strip config {path}: enabled must be a boolean")

    sig = _parse_signature(doc.get("signature") or {}, path)
    tr = _parse_trailer(doc.get("trailers") or doc.get("trailer") or {}, path)

    return BodyStripConfig(schema_version=sv, enabled=enabled, signature=sig, trailer=tr)


def _parse_signature(doc: Any, path: Path) -> SignatureStripConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: signature must be a mapping")
    en = doc.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(f"body strip config {path}: signature.enabled must be a boolean")
    delim = doc.get("delimiter_line", "--")
    if not isinstance(delim, str) or not delim.strip():
        raise ProjectionError(f"body strip config {path}: signature.delimiter_line must be a non-empty string")

    min_pre = doc.get("min_prefix_chars", 30)
    if not isinstance(min_pre, int) or min_pre < 0:
        raise ProjectionError(f"body strip config {path}: signature.min_prefix_chars must be a non-negative integer")

    frac = doc.get("delimiter_in_last_line_fraction", 0.4)
    if not isinstance(frac, (int, float)) or not (0 < float(frac) <= 1):
        raise ProjectionError(
            f"body strip config {path}: signature.delimiter_in_last_line_fraction must be in (0, 1]"
        )

    max_after = doc.get("max_lines_after_delimiter", 40)
    if not isinstance(max_after, int) or max_after < 1:
        raise ProjectionError(
            f"body strip config {path}: signature.max_lines_after_delimiter must be a positive integer"
        )

    raw_co = doc.get("company_line_substrings")
    if raw_co is None:
        co: tuple[str, ...] = ()
    elif isinstance(raw_co, list) and all(isinstance(x, str) for x in raw_co):
        co = tuple(raw_co)
    else:
        raise ProjectionError(f"body strip config {path}: signature.company_line_substrings must be a list of strings")

    return SignatureStripConfig(
        enabled=en,
        delimiter_line=delim,
        min_prefix_chars=min_pre,
        delimiter_in_last_line_fraction=float(frac),
        max_lines_after_delimiter=max_after,
        company_line_substrings=co,
    )


def _parse_trailer(doc: Any, path: Path) -> TrailerStripConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: trailers must be a mapping")
    en = doc.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(f"body strip config {path}: trailers.enabled must be a boolean")
    markers_raw = doc.get("markers")
    if markers_raw is None:
        mk: tuple[str, ...] = ()
    elif isinstance(markers_raw, list) and all(isinstance(x, str) and x for x in markers_raw):
        mk = tuple(markers_raw)
    else:
        raise ProjectionError(f"body strip config {path}: trailers.markers must be a list of non-empty strings")

    frac = doc.get("marker_must_be_in_last_chars_fraction", 0.35)
    if not isinstance(frac, (int, float)) or not (0 < float(frac) <= 1):
        raise ProjectionError(
            f"body strip config {path}: trailers.marker_must_be_in_last_chars_fraction must be in (0, 1]"
        )

    ls_raw = doc.get("line_start_markers")
    if ls_raw is None:
        ls_mk: tuple[str, ...] = ()
    elif isinstance(ls_raw, list) and all(isinstance(x, str) and x for x in ls_raw):
        ls_mk = tuple(ls_raw)
    else:
        raise ProjectionError(f"body strip config {path}: trailers.line_start_markers must be a list of non-empty strings")

    ls_n = doc.get("line_start_in_last_n_lines", 6)
    if not isinstance(ls_n, int) or ls_n < 1:
        raise ProjectionError(
            f"body strip config {path}: trailers.line_start_in_last_n_lines must be a positive integer"
        )
    return TrailerStripConfig(
        enabled=en,
        markers=mk,
        marker_in_last_chars_fraction=float(frac),
        line_start_markers=ls_mk,
        line_start_in_last_n_lines=ls_n,
    )


def strip_one_text(text: str, cfg: BodyStripConfig) -> str:
    """Normalize newlines and apply signature then trailer rules. No-op if cfg.enabled is False."""
    events: list[tuple[str, str]] = []
    out, _ = strip_one_text_with_events(text, cfg, events)
    return out


def strip_one_text_with_events(
    text: str,
    cfg: BodyStripConfig,
    events: list[tuple[str, str]],
) -> tuple[str, list[tuple[str, str]]]:
    if not cfg.enabled:
        return text, events

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    cur = normalized

    if cfg.signature.enabled:
        nxt = _strip_signature_block(cur, cfg.signature)
        if nxt != cur:
            events.append(("signature", "delimiter"))
        cur = nxt

    if cfg.trailer.enabled and (cfg.trailer.markers or cfg.trailer.line_start_markers):
        nxt, tr_detail = _strip_trailer_with_detail(cur, cfg.trailer)
        if tr_detail is not None:
            events.append(("trailer", tr_detail))
        cur = nxt

    return cur, events


def _strip_signature_block(text: str, sig: SignatureStripConfig) -> str:
    if not sig.enabled or not sig.company_line_substrings:
        return text

    lines = text.split("\n")
    n = len(lines)
    if n == 0:
        return text

    min_line_idx = _min_line_index_in_last_fraction(n, sig.delimiter_in_last_line_fraction)

    for i in range(n - 1, -1, -1):
        if lines[i].strip() != sig.delimiter_line:
            continue
        if i < min_line_idx:
            continue

        prefix = "\n".join(lines[:i])
        if len(prefix) < sig.min_prefix_chars:
            continue

        after = lines[i + 1 :]
        scan_end = min(len(after), sig.max_lines_after_delimiter)
        company_j: int | None = None
        for j in range(scan_end):
            low = after[j].lower()
            if any(s.lower() in low for s in sig.company_line_substrings):
                company_j = j
                break

        if company_j is None:
            continue

        non_empty_before = any(after[k].strip() for k in range(company_j))
        if not non_empty_before and "," not in after[company_j]:
            continue

        return prefix.rstrip()

    return text


def _min_line_index_in_last_fraction(n_lines: int, fraction: float) -> int:
    """Smallest line index (0-based) that still lies in the last `fraction` of lines."""
    if n_lines <= 0:
        return 0
    # Last F fraction: indices in [ceil(n * (1-F)), n-1] when F in (0,1]
    return max(0, int((1.0 - fraction) * n_lines + 1e-9) if fraction < 1.0 else 0)


def _strip_trailer_with_detail(text: str, tr: TrailerStripConfig) -> tuple[str, str | None]:
    """
    Apply substring + line-start trailer rules. Returns (stripped_text, detail) where detail is
    ``substring``, ``line_start``, or None if unchanged.
    """
    if not tr.enabled:
        return text, None

    ln = len(text)
    if ln == 0:
        return text, None

    scored: list[tuple[int, str]] = []

    if tr.markers:
        min_start = (
            0 if tr.marker_in_last_chars_fraction >= 1.0 else int((1.0 - tr.marker_in_last_chars_fraction) * ln)
        )
        hay = text.lower()
        for marker in tr.markers:
            ml = marker.lower()
            idx = hay.rfind(ml)
            if idx < 0:
                continue
            if idx >= min_start:
                scored.append((idx, "substring"))

    if tr.line_start_markers:
        pos = _line_start_trailer_cut(text, tr.line_start_markers, tr.line_start_in_last_n_lines)
        if pos is not None:
            scored.append((pos, "line_start"))

    if not scored:
        return text, None

    cut, detail = min(scored, key=lambda t: t[0])
    return text[:cut].rstrip(), detail


def _line_start_trailer_cut(text: str, markers: tuple[str, ...], last_n_lines: int) -> int | None:
    """Return byte offset to cut from (exclusive end of kept prefix), or None."""
    lines = text.split("\n")
    n = len(lines)
    if n == 0:
        return None

    lo = max(0, n - last_n_lines)
    line_starts: list[int] = []
    pos = 0
    for i, line in enumerate(lines):
        line_starts.append(pos)
        pos += len(line)
        if i < n - 1:
            pos += 1

    best: int | None = None
    for i in range(n - 1, lo - 1, -1):
        raw = lines[i]
        stripped = raw.lstrip(" \t")
        if not stripped:
            continue
        low = stripped.lower()
        for m in markers:
            if low.startswith(m.lower()):
                cut = line_starts[i]
                if best is None or cut < best:
                    best = cut
                break

    return best


def apply_body_strip_to_record(
    obj: dict[str, Any],
    cfg: BodyStripConfig,
    *,
    ticket_id: int,
    verbose_emit: Callable[[int, str, str, str], None] | None = None,
) -> None:
    """Mutate projected record: ticket.description and comments[].body when present."""
    if not cfg.enabled:
        return

    ticket = obj.get("ticket")
    if isinstance(ticket, dict):
        desc = ticket.get("description")
        if isinstance(desc, str):
            ev: list[tuple[str, str]] = []
            new_desc, ev = strip_one_text_with_events(desc, cfg, ev)
            ticket["description"] = new_desc
            if verbose_emit:
                for kind, detail in ev:
                    verbose_emit(ticket_id, "ticket.description", kind, detail)

    comments = obj.get("comments")
    if not isinstance(comments, list):
        return

    for i, c in enumerate(comments):
        if not isinstance(c, dict):
            continue
        body = c.get("body")
        if not isinstance(body, str):
            continue
        ev = []
        new_body, ev = strip_one_text_with_events(body, cfg, ev)
        c["body"] = new_body
        if verbose_emit:
            for kind, detail in ev:
                verbose_emit(ticket_id, f"comments[{i}].body", kind, detail)
