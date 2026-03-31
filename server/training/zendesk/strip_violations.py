"""Post-strip violation checks — same rules as integration tests (single source of truth)."""

from __future__ import annotations

import re

from training.zendesk.strip_common import (
    is_closing_salutation_line,
    is_thanks_only_closing_line,
    line_is_reply_above_delimiter,
    line_is_sent_from_my_signature,
    line_looks_like_person_name,
    line_regards_comma_then_person_name,
    line_thanks_comma_then_person_name,
)
from training.zendesk.strip_config import ViolationsConfig
from training.zendesk.strip_url_allowlist import footer_line_http_preserved


def violations_post_strip(text: str, v: ViolationsConfig) -> list[str]:
    """Return human-readable violation messages for any removal targets still present after strip."""
    out: list[str] = []
    if not text or not text.strip():
        return out

    bad_star = v.bad_star_marketing_regex
    social = v.social_host_regex
    max_short = v.max_short_footer_line
    tail_sal_n = v.tail_lines_salutation
    tail_foot_n = v.tail_lines_footer

    for i, line in enumerate(text.splitlines(), 1):
        if line_is_sent_from_my_signature(line):
            out.append(f"sent-from-mobile signature line at line {i}: {line[:160]!r}")
        if line.strip().startswith("**") and bad_star.search(line):
            out.append(f"marketing ** line at line {i}: {line[:160]!r}")

    lines = text.splitlines()

    _head_reply_above = 30
    for i, line in enumerate(lines[:_head_reply_above], 1):
        if line_is_reply_above_delimiter(line):
            out.append(f"reply-above delimiter line at line {i}: {line[:160]!r}")

    for i, line in enumerate(lines, 1):
        if line_thanks_comma_then_person_name(line):
            out.append(f"'Thanks, <name>' line at line {i}: {line[:160]!r}")
        if line_regards_comma_then_person_name(line):
            out.append(f"'Regards, <name>' line at line {i}: {line[:160]!r}")

    for idx in range(len(lines) - 1):
        a, b = lines[idx], lines[idx + 1]
        if is_thanks_only_closing_line(a) and b.strip() and line_looks_like_person_name(b):
            out.append(f"Thanks + name block at lines {idx+1}-{idx+2}: {a[:80]!r} / {b[:80]!r}")

    nonempty = [ln for ln in lines if ln.strip()]
    if nonempty and is_thanks_only_closing_line(nonempty[-1]):
        out.append(f"payload ends with Thanks-style closing line: {nonempty[-1][:160]!r}")

    tail_sal = lines[-tail_sal_n:] if len(lines) > tail_sal_n else lines
    tail_foot = lines[-tail_foot_n:] if len(lines) > tail_foot_n else lines
    tail_foot_joined = "\n".join(tail_foot)

    base_line = len(lines) - len(tail_sal) + 1
    for j, line in enumerate(tail_sal):
        i = base_line + j
        if is_closing_salutation_line(line):
            out.append(f"closing salutation at line {i}: {line[:160]!r}")

    for idx in range(len(tail_sal) - 1):
        a, b = tail_sal[idx], tail_sal[idx + 1]
        if is_closing_salutation_line(a) and b.strip() and line_looks_like_person_name(b):
            out.append(f"trailing salutation + person name: {a[:80]!r} / {b[:80]!r}")

    if re.search(r"(?i)follow\s+us", tail_foot_joined):
        out.append(f"Follow Us marker in last {tail_foot_n} lines")

    for line in tail_foot:
        st = line.strip().lstrip(">").strip()
        if (st.startswith("http://") or st.startswith("https://")) and not footer_line_http_preserved(
            st, v.footer_preserve_url_hosts
        ):
            out.append(f"bare http(s) line in tail: {line[:200]!r}")
        if ("[![" in line or ("](" in line and "http" in line.lower())) and not footer_line_http_preserved(
            st, v.footer_preserve_url_hosts
        ):
            out.append(f"markdown image/link line in tail: {line[:220]!r}")
        if social.search(line) and len(line) <= max_short:
            out.append(f"social/marketing host in short tail line: {line[:220]!r}")

    return out
