"""Shared line/name/salutation helpers for body stripping and post-strip violation checks."""

from __future__ import annotations

import html
import re
import warnings

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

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


# Looks like an HTML tag open (avoid treating "a < b" as HTML).
_RE_LOOKS_HTML_TAG = re.compile(r"<[a-zA-Z][0-9A-Za-z:-]*(?:\s|/|>)")


def html_markup_to_visible_text(text: str) -> str:
    """Turn HTML-ish bodies into plain text (block boundaries as newlines). Plain text unchanged."""
    if len(text) < 3 or "<" not in text:
        return text
    if _RE_LOOKS_HTML_TAG.search(text) is None:
        return text
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
        soup = BeautifulSoup(text, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    out = soup.get_text(separator="\n")
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out


_RE_ZENDESK_FOLLOWUP_OPENER = re.compile(
    r'(?is)^This is a follow-up to your previous request #\d+\s+"[^"]*"\s*',
)


def strip_zendesk_followup_prefix(text: str) -> str:
    """Remove leading Zendesk web-form opener (survey / follow-up tickets), once at start."""
    m = _RE_ZENDESK_FOLLOWUP_OPENER.match(text)
    if not m:
        return text
    rest = text[m.end() :].lstrip()
    return rest


# Whole-line email reply-above delimiters (optional leading > / >> for nested quotes).
_RE_LINE_ZENDESK_REPLY_ABOVE = re.compile(
    r"^[\s>]*##-\s*Please\s+type\s+your\s+reply\s+above\s+this\s+line\s*-##\s*$",
    re.IGNORECASE,
)
_RE_LINE_DASH_REPLY_ABOVE = re.compile(
    r"^[\s>]*--\s*Please\s+reply\s+above\s+this\s+line\s*--\s*$",
    re.IGNORECASE,
)
_RE_CC_REGISTRATION_LINE = re.compile(r"(?i)^you are registered as a cc\b")


def line_is_reply_above_delimiter(line: str) -> bool:
    """True if *line* is only a Zendesk ``##- Please type…`` or ``-- Please reply…`` delimiter."""
    if not line.strip():
        return False
    return bool(_RE_LINE_ZENDESK_REPLY_ABOVE.match(line)) or bool(_RE_LINE_DASH_REPLY_ABOVE.match(line))


_SEP_LINE_CHARS = frozenset("-_=—–‐")


def _is_long_separator_line(stripped: str) -> bool:
    if len(stripped) < 20:
        return False
    return all(c in _SEP_LINE_CHARS for c in stripped)


def _strip_reply_above_below_prefix(lines: list[str], max_lines: int) -> list[str]:
    """Remove leading blanks, CC registration line, and long dash separators within *max_lines* budget."""
    if max_lines <= 0 or not lines:
        return lines
    i = 0
    budget = 0
    while i < len(lines) and budget < max_lines:
        st = lines[i].strip()
        if not st:
            i += 1
            budget += 1
            continue
        if _RE_CC_REGISTRATION_LINE.match(st):
            i += 1
            budget += 1
            continue
        if _is_long_separator_line(st):
            i += 1
            budget += 1
            continue
        break
    return lines[i:]


def strip_reply_above_delimiter_block(text: str, *, enabled: bool, max_lines_below: int) -> str:
    """Drop first reply-above delimiter line and everything above it; peel optional CC/dash boilerplate below.

    When *max_lines_below* is 0, skip peeling below the delimiter (only prefix + delimiter line removed).
    """
    if not enabled or not text:
        return text
    lines = text.split("\n")
    idx: int | None = None
    for i, line in enumerate(lines):
        if line_is_reply_above_delimiter(line):
            idx = i
            break
    if idx is None:
        return text
    rest = lines[idx + 1 :]
    if max_lines_below > 0:
        rest = _strip_reply_above_below_prefix(rest, max_lines_below)
    out = "\n".join(rest)
    return out.strip()


# First word after "Sent from my …" that is not a mobile / mail client signature.
_SENT_FROM_MY_TAIL_DENYLIST: frozenset[str] = frozenset(
    {
        "perspective",
        "desk",
        "house",
        "office",
        "car",
        "home",
        "team",
        "boss",
        "friend",
        "account",
        "understanding",
        "experience",
        "view",
        "side",
        "window",
        "chair",
        "computer",
        "location",
        "email",
        "phone",
        "work",
        "company",
        "job",
        "favourite",
        "favorite",
        "mom",
        "dad",
        "wife",
        "husband",
    }
)


def line_is_sent_from_my_signature(line: str) -> bool:
    """True if the line is only a mobile / mail 'Sent from my …' signature (plain or HTML <p>)."""
    s = line.strip()
    if not s:
        return False
    m = re.match(r"(?is)^<p\b[^>]*>(.*)</p>\s*$", s)
    if m:
        s = m.group(1).strip()
    s = re.sub(r"^[\s>*\-–]+", "", s).strip()
    if len(s) > 100:
        return False
    m = re.match(r"(?i)^Sent from my(?:\s+(.*))?\s*$", s)
    if not m:
        return False
    tail = (m.group(1) or "").strip()
    if not tail:
        return True
    first = tail.split()[0].lower().strip(",.;:!?")
    if first in _SENT_FROM_MY_TAIL_DENYLIST:
        return False
    return True


def normalize_text(text: str) -> str:
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    t = html_br_tags_to_newlines(t)
    if t.startswith("\ufeff"):
        t = t[1:]
    t = html.unescape(t)
    t = html_markup_to_visible_text(t)
    t = html.unescape(t)
    return t
