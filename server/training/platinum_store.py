"""Load and save platinum ground-truth rows (manual gold per ticket_id)."""

from __future__ import annotations

import json
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


@dataclass(frozen=True)
class PlatinumRow:
    ticket_id: int
    ideal_response: str
    rubric_points: tuple[str, ...]
    updated_at: str
    source: str | None
    excluded: bool = False

    def to_json_obj(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "ticket_id": self.ticket_id,
            "ideal_response": self.ideal_response,
            "rubric_points": list(self.rubric_points),
            "updated_at": self.updated_at,
            "source": self.source,
        }
        if self.excluded:
            d["excluded"] = True
        return d


def default_platinum_path(server_root: Path) -> Path:
    """Return the default platinum store path.

    Returns the path to the default platinum store file, located at
    ``data/platinum/platinum.jsonl`` relative to the server root.
    """
    # Returns
    return (server_root / "data" / "platinum" / "platinum.jsonl").resolve()


def platinum_path_for_approach(server_root: Path, approach: str) -> Path:
    """Return the per-approach platinum store path.

    Approach values ``multi-turn`` and ``summarize`` map to separate files under
    ``data/platinum/``::

        data/platinum/platinum_multi_turn.jsonl
        data/platinum/platinum_summarize.jsonl

    Unknown approach strings are normalised (``-`` → ``_``) and placed in the
    same directory so new approaches get a predictable path without code changes.

    The returned path is **not** guaranteed to exist; callers should check
    before loading.
    """
    safe_name = approach.replace("-", "_").replace(" ", "_")
    return (server_root / "data" / "platinum" / f"platinum_{safe_name}.jsonl").resolve()


def _parse_row(obj: dict[str, Any]) -> PlatinumRow | None:
    tid = obj.get("ticket_id")
    if not isinstance(tid, int):
        return None
    excluded = obj.get("excluded") is True
    ideal = obj.get("ideal_response")
    if excluded:
        ideal_str = ideal.strip() if isinstance(ideal, str) else ""
    else:
        if not isinstance(ideal, str):
            return None
        ideal_str = ideal
    rp = obj.get("rubric_points")
    if rp is None:
        rubric: tuple[str, ...] = ()
    elif isinstance(rp, list):
        rubric = tuple(str(x) for x in rp if isinstance(x, str))
    else:
        rubric = ()
    ua = obj.get("updated_at")
    updated = ua if isinstance(ua, str) and ua.strip() else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    src = obj.get("source")
    source = str(src).strip() if isinstance(src, str) and src.strip() else None
    return PlatinumRow(
        ticket_id=tid,
        ideal_response=ideal_str,
        rubric_points=rubric,
        updated_at=updated,
        source=source,
        excluded=excluded,
    )


def load_platinum(path: Path) -> dict[int, PlatinumRow]:
    """Read JSONL; last row per ticket_id wins. Missing or empty file → {}."""
    out: dict[int, PlatinumRow] = {}
    if not path.is_file():
        return out
    with path.open(encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            row = _parse_row(obj)
            if row is None:
                continue
            out[row.ticket_id] = row
    return out


def iter_platinum_rows_sorted(rows: dict[int, PlatinumRow]) -> Iterator[PlatinumRow]:
    for tid in sorted(rows.keys()):
        yield rows[tid]


def save_platinum(path: Path, rows: dict[int, PlatinumRow]) -> None:
    """Atomic rewrite of the entire file from the canonical map."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r.to_json_obj(), ensure_ascii=False) for r in iter_platinum_rows_sorted(rows)]
    text = "\n".join(lines) + ("\n" if lines else "")
    d = path.parent
    fd, tmp_name = tempfile.mkstemp(prefix=".platinum_", suffix=".jsonl.tmp", dir=d)
    try:
        with open(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        tmp_path = Path(tmp_name)
        tmp_path.replace(path)
    finally:
        tmp = Path(tmp_name)
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def upsert_platinum(
    path: Path,
    *,
    ticket_id: int,
    ideal_response: str,
    source: str | None = "manual",
    excluded: bool = False,
) -> PlatinumRow:
    rows = load_platinum(path)
    row = PlatinumRow(
        ticket_id=ticket_id,
        ideal_response=ideal_response,
        rubric_points=(),
        updated_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        source=source,
        excluded=excluded,
    )
    rows[ticket_id] = row
    save_platinum(path, rows)
    return row


def remove_platinum(path: Path, ticket_id: int) -> bool:
    """Remove ticket_id from store. Returns True if a row was removed."""
    rows = load_platinum(path)
    if ticket_id not in rows:
        return False
    del rows[ticket_id]
    save_platinum(path, rows)
    return True


def is_platinum_excluded(platinum: dict[int, PlatinumRow], ticket_id: Any) -> bool:
    """True if ticket_id has a platinum row marked excluded."""
    if not isinstance(ticket_id, int):
        return False
    pr = platinum.get(ticket_id)
    return pr is not None and pr.excluded


def platinum_ideal_for_ticket(platinum: dict[int, PlatinumRow], ticket_id: int | None) -> str | None:
    if not isinstance(ticket_id, int) or ticket_id not in platinum:
        return None
    pr = platinum[ticket_id]
    if pr.excluded:
        return None
    return pr.ideal_response
