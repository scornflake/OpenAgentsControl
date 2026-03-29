"""Footer URL host allowlist for body strip (bare URLs and markdown links in tail window)."""

from __future__ import annotations

import re
from urllib.parse import urlparse

# Stop at whitespace, closing paren (markdown), or closing bracket.
_FOOTER_URL_RE = re.compile(r"https?://[^\s\)\]]+", re.IGNORECASE)


def host_matches_preserved(hostname: str, preserved: frozenset[str]) -> bool:
    """True if hostname equals an entry or is a subdomain thereof (``www.x`` matches ``x``).

    Does not match typosquats: ``evilx.com`` does not match preserved ``x.com``.
    """
    if not hostname or not preserved:
        return False
    h = hostname.lower().rstrip(".")
    if not h:
        return False
    for suffix in preserved:
        s = suffix.lower().lstrip(".")
        if not s:
            continue
        if h == s or h.endswith("." + s):
            return True
    return False


def _bare_url_first_token(st: str) -> str | None:
    """Return hostname if ``st`` is a bare http(s) line worth checking, else None."""
    if not (st.startswith("http://") or st.startswith("https://")):
        return None
    token = st.split(None, 1)[0]
    host = urlparse(token).hostname
    return host


def _markdown_http_hosts_in_line(line: str) -> list[str]:
    hosts: list[str] = []
    if "[![" not in line and not ("](" in line and "http" in line.lower()):
        return hosts
    for m in _FOOTER_URL_RE.finditer(line):
        host = urlparse(m.group(0)).hostname
        if host:
            hosts.append(host)
    return hosts


def footer_line_http_preserved(st: str, preserved: frozenset[str]) -> bool:
    """True if footer heuristics should not remove this line for URL/markdown reasons.

    ``st`` must be the line after ``strip().lstrip('>').strip()`` — same as ``_strip_footer_bad_lines``.
    """
    if not preserved:
        return False

    bare_host = _bare_url_first_token(st)
    if bare_host is not None:
        return host_matches_preserved(bare_host, preserved)

    for h in _markdown_http_hosts_in_line(st):
        if host_matches_preserved(h, preserved):
            return True
    return False
