"""Optional UTC date windows for stage-4 answer selection and HTML reports.

``date_window.to`` may be omitted for an open-ended range (from ``from`` through the latest ticket).
"""

from __future__ import annotations

import calendar
import re
import sys
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any

_DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ALLOWED_FIELDS = frozenset({"created_at", "updated_at"})
_FIELD_LABELS = {"created_at": "Created", "updated_at": "Updated"}


@dataclass(frozen=True)
class DateWindowBounds:
    """Inclusive range on ``ticket[field]``: ``start_utc`` through ``end_utc`` (or open-ended if ``end_utc`` is None)."""

    start_utc: datetime
    end_utc: datetime | None  # None = no upper bound ("from <from> to latest")
    field: str


def _normalize_z(s: str) -> str:
    s = s.strip()
    if s.endswith("Z"):
        return s[:-1] + "+00:00"
    return s


def _parse_bound(s: str, *, which: str) -> datetime:
    if not (isinstance(s, str) and s.strip()):
        raise SystemExit(f"date_window.{which}: expected non-empty string")
    s = s.strip()
    if _DATE_ONLY.match(s):
        parts = [int(x) for x in s.split("-")]
        d = date(parts[0], parts[1], parts[2])
        if which == "from":
            return datetime(d.year, d.month, d.day, 0, 0, 0, 0, tzinfo=timezone.utc)
        return datetime.combine(d, time.max, tzinfo=timezone.utc)
    ns = _normalize_z(s)
    try:
        dt = datetime.fromisoformat(ns)
    except ValueError as e:
        raise SystemExit(f"date_window.{which}: invalid datetime: {s!r} ({e})") from e
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def parse_date_window_from_config(cfg: dict[str, Any]) -> DateWindowBounds | None:
    """Return bounds or None if ``date_window`` is absent or null."""
    raw = cfg.get("date_window")
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise SystemExit("date_window must be a YAML mapping or null")
    if not raw:
        raise SystemExit("date_window: empty mapping; provide from, optionally to, and optionally field")

    from_raw = raw.get("from")
    to_raw = raw.get("to")
    if from_raw is None or (isinstance(from_raw, str) and not from_raw.strip()):
        raise SystemExit("date_window: from is required (to is optional: omit for 'from <from> to latest')")

    field_raw = raw.get("field", "created_at")
    if not isinstance(field_raw, str) or not field_raw.strip():
        raise SystemExit("date_window.field must be a non-empty string")
    field = field_raw.strip()
    if field not in _ALLOWED_FIELDS:
        raise SystemExit(f"date_window.field must be one of: {', '.join(sorted(_ALLOWED_FIELDS))}")

    start = _parse_bound(str(from_raw), which="from")
    end: datetime | None
    if to_raw is None or (isinstance(to_raw, str) and not str(to_raw).strip()):
        end = None
    else:
        end = _parse_bound(str(to_raw), which="to")
    if end is not None and start > end:
        raise SystemExit(
            f"date_window: from ({start.isoformat()}) must be <= to ({end.isoformat()})"
        )
    return DateWindowBounds(start_utc=start, end_utc=end, field=field)


def ticket_datetime_utc(ticket: dict[str, Any], field: str) -> datetime | None:
    """Parse ``ticket[field]`` to UTC, or None if missing/invalid."""
    raw = ticket.get(field)
    if not isinstance(raw, str) or not raw.strip():
        return None
    ns = _normalize_z(raw.strip())
    try:
        dt = datetime.fromisoformat(ns)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def ticket_record_in_date_window(
    ticket_rec: dict[str, Any],
    bounds: DateWindowBounds,
) -> bool | None:
    """True if in window; None if timestamp missing or unparseable."""
    t = ticket_rec.get("ticket")
    if not isinstance(t, dict):
        return None
    dt = ticket_datetime_utc(t, bounds.field)
    if dt is None:
        return None
    if dt < bounds.start_utc:
        return False
    if bounds.end_utc is not None and dt > bounds.end_utc:
        return False
    return True


def filter_tickets_by_date_window(
    tickets: list[dict[str, Any]],
    bounds: DateWindowBounds,
) -> tuple[list[dict[str, Any]], int, int]:
    """Return (in_scope, excluded_missing_ts, excluded_outside_window)."""
    in_scope: list[dict[str, Any]] = []
    missing = 0
    outside = 0
    for rec in tickets:
        inner = rec.get("ticket")
        tid = inner.get("id") if isinstance(inner, dict) else None
        status = ticket_record_in_date_window(rec, bounds)
        if status is None:
            missing += 1
            if isinstance(tid, int):
                print(
                    f"  EXCLUDE ticket {tid}: missing or invalid ticket.{bounds.field} for date window",
                    file=sys.stderr,
                )
            continue
        if not status:
            outside += 1
            continue
        in_scope.append(rec)
    return in_scope, missing, outside


def _field_label(field: str) -> str:
    return _FIELD_LABELS.get(field, field.replace("_", " "))


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


_LAST_DURATION_RE = re.compile(r"^(\d+)([mydw])$", re.IGNORECASE)
_LAST_ANSWERS_FIELD = "created_at"


def parse_last_duration(s: str) -> tuple[int, str]:
    """Parse ``visualize-experiment --last`` values: ``6m``, ``1y``, ``14d``, ``2w`` (months, years, days, weeks)."""
    if not isinstance(s, str) or not s.strip():
        raise SystemExit(
            "visualize-experiment --last: expected a duration like 6m, 1y, 14d, or 2w"
        )
    raw = s.strip()
    m = _LAST_DURATION_RE.match(raw)
    if not m:
        raise SystemExit(
            f"visualize-experiment --last: invalid duration {raw!r} "
            "(use Nm=months, Ny=years, Nd=days, Nw=weeks, e.g. 6m or 1y)"
        )
    amount = int(m.group(1))
    unit = m.group(2).lower()
    if amount < 1:
        raise SystemExit("visualize-experiment --last: duration amount must be at least 1")
    return amount, unit


def subtract_duration_from_utc(dt: datetime, amount: int, unit: str) -> datetime:
    """Subtract a ``--last`` duration from ``dt`` (UTC). ``unit`` is ``m``, ``y``, ``d``, or ``w``."""
    u = unit.lower()
    d = _as_utc(dt)
    if u == "d":
        return d - timedelta(days=amount)
    if u == "w":
        return d - timedelta(weeks=amount)
    if u == "m":
        return _subtract_calendar_months(d, amount)
    if u == "y":
        return _subtract_calendar_months(d, amount * 12)
    raise SystemExit(f"visualize-experiment --last: unsupported unit {unit!r}")


def _subtract_calendar_months(dt: datetime, months: int) -> datetime:
    d = _as_utc(dt)
    total = d.year * 12 + (d.month - 1) - months
    ny = total // 12
    nm = total % 12 + 1
    max_day = calendar.monthrange(ny, nm)[1]
    nd = min(d.day, max_day)
    return d.replace(year=ny, month=nm, day=nd)


def bounds_from_last_answers(
    answers: list[dict[str, Any]],
    ticket_index: dict[int, dict[str, Any]],
    duration_str: str,
) -> DateWindowBounds:
    """Bounds for the most recent ``duration`` of answer-linked tickets by ``ticket.created_at`` (ignores YAML)."""
    amount, unit = parse_last_duration(duration_str)
    max_dt: datetime | None = None
    for ans in answers:
        tid = ans.get("ticket_id")
        if not isinstance(tid, int):
            continue
        rec = ticket_index.get(tid)
        if rec is None:
            continue
        t = rec.get("ticket")
        if not isinstance(t, dict):
            continue
        dt = ticket_datetime_utc(t, _LAST_ANSWERS_FIELD)
        if dt is None:
            continue
        if max_dt is None or dt > max_dt:
            max_dt = dt
    if max_dt is None:
        raise SystemExit(
            "visualize-experiment --last: no parseable ticket.created_at among answers.jsonl rows "
            "with a matching NDJSON ticket"
        )
    start = subtract_duration_from_utc(max_dt, amount, unit)
    return DateWindowBounds(
        start_utc=start,
        end_utc=max_dt,
        field=_LAST_ANSWERS_FIELD,
    )


def _is_start_of_utc_day(dt: datetime) -> bool:
    d = _as_utc(dt)
    return (d.hour, d.minute, d.second, d.microsecond) == (0, 0, 0, 0)


def _is_inclusive_end_of_utc_day(dt: datetime) -> bool:
    """True when bound looks like end-of-calendar-day from a date-only ``to`` (23:59:59.x)."""
    d = _as_utc(dt)
    return d.hour == 23 and d.minute == 59 and d.second >= 59


def _format_calendar_date_utc(dt: datetime) -> str:
    d = _as_utc(dt)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def _format_instant_utc(dt: datetime) -> str:
    """Date + time for bounds that are not clean calendar-day edges."""
    d = _as_utc(dt)
    return f"{d.strftime('%b')} {d.day}, {d.year}, {d.strftime('%H:%M')} UTC"


def format_date_window_header(bounds: DateWindowBounds) -> str:
    """Human-readable one-line description (logs, markdown summary, HTML report)."""
    label = _field_label(bounds.field)
    start = bounds.start_utc
    end = bounds.end_utc
    sep = " · "

    if end is None:
        if _is_start_of_utc_day(start):
            return f"{label}{sep}{_format_calendar_date_utc(start)} onward (UTC)"
        return f"{label}{sep}{_format_instant_utc(start)} – present"

    if _is_start_of_utc_day(start) and _is_inclusive_end_of_utc_day(end):
        return f"{label}{sep}{_format_calendar_date_utc(start)} – {_format_calendar_date_utc(end)} (UTC)"

    return f"{label}{sep}{_format_instant_utc(start)} – {_format_instant_utc(end)}"


def ticket_rec_matches_date_window(
    ticket_rec: dict[str, Any] | None,
    bounds: DateWindowBounds | None,
) -> bool:
    """If no bounds, all records match. If bounds, match only when in window (missing ts → no match)."""
    if bounds is None:
        return True
    if ticket_rec is None:
        return False
    status = ticket_record_in_date_window(ticket_rec, bounds)
    return status is True
