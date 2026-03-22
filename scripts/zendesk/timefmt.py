from __future__ import annotations

from datetime import datetime, timezone


def unix_utc_to_iso(unix_seconds: int) -> str:
    return datetime.fromtimestamp(unix_seconds, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def format_start_time_line(unix_seconds: int, prefix: str) -> str:
    iso = unix_utc_to_iso(unix_seconds)
    return (
        f"{prefix}: {unix_seconds} (Unix epoch seconds, UTC) == {iso}"
    )


def parse_zendesk_datetime(iso_string: str) -> datetime:
    """Parse Zendesk JSON datetimes (e.g. 2011-05-05T10:38:52Z)."""
    s = iso_string.replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def zendesk_iso_to_unix_seconds(iso_string: str) -> int:
    return int(parse_zendesk_datetime(iso_string).timestamp())
