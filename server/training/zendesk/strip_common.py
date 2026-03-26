"""Shared line/name/salutation helpers for body stripping and post-strip violation checks."""

from __future__ import annotations

import re

_NAME_TOKEN = re.compile(r"^[A-Za-z][A-Za-z'\-]*$")

# Whole-line closings before "Name, company" (normalized: lower, no trailing comma).
_CLOSING_SALUTATION_LINES: frozenset[str] = frozenset(
    {
        "regards",
        "best regards",
        "thanks",
        "cheers",
        "sincerely",
        "kind regards",
        "many thanks",
        "thank you",
    }
)


def line_looks_like_person_name(line: str) -> bool:
    """Conservative heuristic for a two-or-more word person-like line."""
    s = line.strip()
    if len(s) < 2 or len(s) > 60:
        return False
    if "@" in s or "://" in s or any(ch.isdigit() for ch in s):
        return False
    parts = s.split()
    if len(parts) < 2:
        return False
    if not all(_NAME_TOKEN.match(p) for p in parts):
        return False
    if all(p.islower() for p in parts):
        return False
    if any(p.islower() for p in parts):
        return False
    return True


def is_closing_salutation_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    s = re.sub(r"^\*+", "", s)
    s = re.sub(r"\*+$", "", s).strip()
    if s.endswith(","):
        s = s[:-1].strip()
    return s.lower() in _CLOSING_SALUTATION_LINES


def is_thanks_only_closing_line(line: str) -> bool:
    """True if line is only Thanks / Many thanks / Thank you after normalization."""
    if not is_closing_salutation_line(line):
        return False
    s = line.strip()
    s = re.sub(r"^\*+", "", s)
    s = re.sub(r"\*+$", "", s).strip()
    if s.endswith(","):
        s = s[:-1].strip()
    return s.lower() in ("thanks", "many thanks", "thank you")


_THANKS_THEN_NOT_NAME = re.compile(
    r"(?i)^(for|the|a|an|all|you|your|again|so\s+much|that|this|everyone)\b"
)


def line_thanks_comma_then_person_name(line: str) -> bool:
    """Same-line 'Thanks, …' where the remainder looks like a person's name (not 'Thanks for …')."""
    s = line.strip()
    m = re.match(r"(?i)^\s*thanks,?\s+(.+)$", s)
    if not m:
        return False
    rest = m.group(1).strip()
    if not rest:
        return False
    if _THANKS_THEN_NOT_NAME.match(rest):
        return False
    # Prefer name segment before comma (e.g. "Thanks, Neil, it wasn't…")
    name_part = rest.split(",")[0].strip()
    if line_looks_like_person_name(name_part):
        return True
    return line_looks_like_person_name(rest)


def line_regards_comma_then_person_name(line: str) -> bool:
    """Same-line 'Regards, …' where the first segment looks like a person's name (not 'Regards, the …')."""
    s = line.strip()
    m = re.match(r"(?i)^\s*regards,\s+(.+)$", s)
    if not m:
        return False
    rest = m.group(1).strip()
    if not rest:
        return False
    if re.match(r"(?i)^(the|a|an|your|our|all|everyone|for)\b", rest):
        return False
    name_part = rest.split(",")[0].strip()
    return line_looks_like_person_name(name_part)


def html_br_tags_to_newlines(text: str) -> str:
    return re.sub(r"(?i)<br\s*/?>", "\n", text)


def normalize_text(text: str) -> str:
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    return html_br_tags_to_newlines(t)
