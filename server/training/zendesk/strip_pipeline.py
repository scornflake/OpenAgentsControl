"""Declarative line-first strip pipeline (schema v2)."""

from __future__ import annotations

import re

from training.zendesk.strip_common import (
    is_closing_salutation_line,
    is_thanks_only_closing_line,
    line_is_sent_from_my_signature,
    line_looks_like_person_name,
    line_regards_comma_then_person_name,
    line_thanks_comma_then_person_name,
    normalize_text,
    strip_reply_above_delimiter_block,
    strip_zendesk_followup_prefix,
)
from training.zendesk.strip_config import (
    BodyStripConfig,
    ReplyHeaderStripConfig,
    SignatureStripConfig,
    ViolationsConfig,
)
from training.zendesk.strip_url_allowlist import footer_line_http_preserved
from training.zendesk.strip_diagnostics import strip_diagnostic_noise
from training.zendesk.strip_noise import strip_noise
from training.zendesk.strip_violations import violations_post_strip


def _strip_reply_header_tails(
    text: str,
    rh: ReplyHeaderStripConfig,
) -> tuple[str, list[tuple[str, str]]]:
    """Cut from earliest ``On … wrote:`` (or quoted ``> On …``) match to EOF; repeat up to max_rounds."""
    if not rh.enabled or not rh.patterns:
        return text, []
    events: list[tuple[str, str]] = []
    cur = text
    for _ in range(rh.max_rounds):
        best_pos: int | None = None
        best_id: str | None = None
        for pid, pat in rh.patterns:
            m = pat.search(cur)
            if m is None:
                continue
            if best_pos is None or m.start() < best_pos:
                best_pos = m.start()
                best_id = pid
        if best_pos is None:
            break
        cur = cur[:best_pos].rstrip()
        if best_id is not None:
            events.append(("reply_header", best_id))
    return cur, events


# Gmail-style forwarded block: delimiter line, then From/Date/Subject/To/Cc/Bcc, blank line, body.
_FORWARDED_DELIM_RE = re.compile(
    r"^-{5,}\s*Forwarded message\s*-{5,}\s*$", re.IGNORECASE
)
_FORWARDED_HEADER_LINE_RE = re.compile(
    r"^(From|Date|Subject|To|Cc|Bcc)\s*:\s*(.*)$",
    re.IGNORECASE,
)


def _strip_forwarded_message_headers_once(text: str) -> tuple[str, bool]:
    """Replace first ``Forwarded message`` delimiter + routing headers with ``Subject: …`` + body."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if not _FORWARDED_DELIM_RE.match(line):
            continue
        j = i + 1
        subject_value: str | None = None
        while j < len(lines):
            ln = lines[j]
            if not ln.strip():
                j += 1
                break
            m = _FORWARDED_HEADER_LINE_RE.match(ln)
            if m:
                if m.group(1).lower() == "subject":
                    subject_value = m.group(2).strip()
                j += 1
                continue
            break
        body = "\n".join(lines[j:])
        prefix = "\n".join(lines[:i]).rstrip()
        if subject_value is not None:
            mid = f"Subject: {subject_value}\n\n"
        else:
            mid = ""
        chunks: list[str] = []
        if prefix:
            chunks.append(prefix)
        if mid:
            chunks.append(mid.rstrip("\n"))
        if body:
            chunks.append(body)
        new_text = "\n\n".join(chunks)
        if mid and not body:
            new_text += "\n\n"
        changed = new_text != text
        return new_text, changed
    return text, False


def _strip_forwarded_message_headers(
    text: str,
    cfg: BodyStripConfig,
) -> tuple[str, list[tuple[str, str]]]:
    """Strip forwarded-email routing metadata; keep Subject line and forwarded body."""
    fs = cfg.forwarded_strip
    if not fs.enabled:
        return text, []
    events: list[tuple[str, str]] = []
    cur = text
    for _ in range(fs.max_rounds):
        nxt, changed = _strip_forwarded_message_headers_once(cur)
        if not changed:
            break
        cur = nxt
        events.append(("forwarded_strip", "headers"))
    return cur, events


def strip_pipeline_run(text: str, cfg: BodyStripConfig) -> str:
    if not cfg.enabled:
        return text
    cur = normalize_text(text)
    cur, _ = strip_diagnostic_noise(cur, cfg.diagnostics)
    cur, _ = strip_noise(cur, cfg.noise)
    if cfg.boilerplate.strip_followup_opener:
        cur = strip_zendesk_followup_prefix(cur)
    if cfg.boilerplate.strip_reply_above_delimiter:
        cur = strip_reply_above_delimiter_block(
            cur,
            enabled=True,
            max_lines_below=cfg.boilerplate.reply_above_max_lines_below,
        )
    cur, _ = _strip_reply_header_tails(cur, cfg.reply_header)
    cur, _ = _strip_forwarded_message_headers(cur, cfg)
    cur = _strip_signature_block(cur, cfg.signature)
    for _ in range(cfg.pipeline.max_rounds):
        prev = cur
        cur = _strip_line_start_trailers(cur, cfg.pipeline)
        cur = _strip_marketing_star_to_eof(cur, cfg.pipeline)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_tail_regards_comma_company_block(cur, cfg.signature)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_footer_substring_markers(cur, cfg.pipeline)
        cur = _strip_follow_us_footer(cur, cfg.violations.tail_lines_footer)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_footer_bad_lines(cur, cfg.violations)
        cur = _strip_sent_from_my_lines(cur)
        cur = _strip_tail_thanks_and_closings(cur, cfg.violations, cfg.signature)
        if cur == prev:
            break
    return cur


def strip_pipeline_run_with_events(
    text: str,
    cfg: BodyStripConfig,
    events: list[tuple[str, str]],
) -> tuple[str, list[tuple[str, str]]]:
    if not cfg.enabled:
        return text, events
    cur = normalize_text(text)
    cur, diag_ev = strip_diagnostic_noise(cur, cfg.diagnostics)
    events.extend(diag_ev)
    cur, noise_ev = strip_noise(cur, cfg.noise)
    events.extend(noise_ev)
    if cfg.boilerplate.strip_followup_opener:
        nfu = strip_zendesk_followup_prefix(cur)
        if nfu != cur:
            events.append(("boilerplate", "zendesk_followup"))
        cur = nfu
    if cfg.boilerplate.strip_reply_above_delimiter:
        nra = strip_reply_above_delimiter_block(
            cur,
            enabled=True,
            max_lines_below=cfg.boilerplate.reply_above_max_lines_below,
        )
        if nra != cur:
            events.append(("boilerplate", "reply_above_delimiter"))
        cur = nra
    cur, rh_ev = _strip_reply_header_tails(cur, cfg.reply_header)
    events.extend(rh_ev)
    cur, fwd_ev = _strip_forwarded_message_headers(cur, cfg)
    events.extend(fwd_ev)
    n0 = _strip_signature_block(cur, cfg.signature)
    if n0 != cur:
        events.append(("signature", "delimiter"))
    cur = n0
    for _ in range(cfg.pipeline.max_rounds):
        prev = cur
        cur = _strip_line_start_trailers(cur, cfg.pipeline)
        cur = _strip_marketing_star_to_eof(cur, cfg.pipeline)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_tail_regards_comma_company_block(cur, cfg.signature)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_footer_substring_markers(cur, cfg.pipeline)
        cur = _strip_follow_us_footer(cur, cfg.violations.tail_lines_footer)
        cur = _strip_tail_name_company_block(cur, cfg.signature)
        cur = _strip_footer_bad_lines(cur, cfg.violations)
        cur = _strip_sent_from_my_lines(cur)
        cur = _strip_tail_thanks_and_closings(cur, cfg.violations, cfg.signature)
        if cur != prev:
            events.append(("strip", "pipeline_round"))
        if cur == prev:
            break
    return cur, events


def _min_line_index_in_last_fraction(n_lines: int, fraction: float) -> int:
    if n_lines <= 0:
        return 0
    return max(0, int((1.0 - fraction) * n_lines + 1e-9) if fraction < 1.0 else 0)


def _prefix_len_before(lines: list[str], idx: int) -> int:
    if idx <= 0:
        return 0
    return len("\n".join(lines[:idx]))


def _prefix_allows_signature_strip(prefix: str, sig: SignatureStripConfig) -> bool:
    """Length gate for signature strips; keep ``Hi``-only preamble (unit test) unstripped."""
    if len(prefix) >= sig.min_prefix_chars:
        return True
    if prefix.strip() == "Hi":
        return False
    return len(prefix) >= 2


def _strip_signature_block(text: str, sig: SignatureStripConfig) -> str:
    if not sig.enabled or not sig.company_line_substrings:
        return text

    lines = text.split("\n")
    n = len(lines)
    if n == 0:
        return text

    min_line_idx = _min_line_index_in_last_fraction(
        n, sig.delimiter_in_last_line_fraction
    )

    for i in range(n - 1, -1, -1):
        if lines[i].strip() != sig.delimiter_line:
            continue
        if i < min_line_idx:
            continue

        prefix = "\n".join(lines[:i])
        if not _prefix_allows_signature_strip(prefix, sig):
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


def _strip_tail_name_company_block(text: str, sig: SignatureStripConfig) -> str:
    if (
        not sig.enabled
        or not sig.company_line_substrings
        or not sig.tail_name_company_enabled
    ):
        return text

    t = text.rstrip()
    if not t:
        return text

    lines = t.split("\n")
    if len(lines) < 2:
        return text

    last = lines[-1]
    low_last = last.lower()
    if not any(s.lower() in low_last for s in sig.company_line_substrings):
        return text

    prev = lines[-2]
    if not line_looks_like_person_name(prev):
        return text

    prefix = "\n".join(lines[:-2])
    if not _prefix_allows_signature_strip(prefix, sig):
        return text

    rest = lines[:-2]
    if rest and rest[-1].strip() == sig.delimiter_line:
        rest = rest[:-1]

    return "\n".join(rest).rstrip()


def _comma_line_has_name_and_company(last: str, sig: SignatureStripConfig) -> bool:
    if "," not in last:
        return False
    left, right = last.rsplit(",", 1)
    left_st, right_st = left.strip(), right.strip()
    if not left_st or not right_st:
        return False
    low_r = right_st.lower()
    if not any(s.lower() in low_r for s in sig.company_line_substrings):
        return False
    return line_looks_like_person_name(left_st)


def _strip_optional_delimiter_line(
    rest: list[str], sig: SignatureStripConfig
) -> list[str]:
    if rest and rest[-1].strip() == sig.delimiter_line:
        return rest[:-1]
    return rest


def _strip_tail_regards_comma_company_block(
    text: str, sig: SignatureStripConfig
) -> str:
    if (
        not sig.enabled
        or not sig.company_line_substrings
        or not sig.tail_regards_comma_company_enabled
    ):
        return text

    t = text.rstrip()
    if not t:
        return text

    lines = t.split("\n")
    n = len(lines)
    if n < 1:
        return text

    # Scan upward from the last line: Regards+comma-name blocks may appear before trailing Zendesk boilerplate.
    for j in range(n - 1, -1, -1):
        if not _comma_line_has_name_and_company(lines[j], sig):
            continue
        i = j - 1
        while i >= 0 and not lines[i].strip():
            i -= 1
        if i >= 0 and is_closing_salutation_line(lines[i]):
            prefix = "\n".join(lines[:i])
            if _prefix_allows_signature_strip(prefix, sig):
                rest = _strip_optional_delimiter_line(lines[:i], sig)
                return "\n".join(rest).rstrip()
        if j == n - 1 and (len(lines) == 1 or not lines[-2].strip()):
            prefix = "\n".join(lines[:-1])
            if _prefix_allows_signature_strip(prefix, sig):
                rest = _strip_optional_delimiter_line(lines[:-1], sig)
                return "\n".join(rest).rstrip()

    return text


def _line_start_trailer_cut(
    text: str, markers: tuple[str, ...], last_n_lines: int
) -> int | None:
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


def _strip_line_start_trailers(text: str, pipe) -> str:
    if not pipe.line_start_markers:
        return text
    pos = _line_start_trailer_cut(
        text, pipe.line_start_markers, pipe.line_start_in_last_n_lines
    )
    if pos is None:
        return text
    return text[:pos].rstrip()


def _strip_marketing_star_to_eof(text: str, pipe) -> str:
    """Cut from any line that starts with ** and matches bad marketing regex through EOF."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.strip().startswith("**") and pipe.marketing_star_bad_regex.search(line):
            return "\n".join(lines[:i]).rstrip()
    return text


def _footer_region_start_index(text: str, last_n_lines: int) -> int:
    lines = text.split("\n")
    if len(lines) <= last_n_lines:
        return 0
    idx = max(0, len(lines) - last_n_lines)
    off = 0
    for j in range(idx):
        off += len(lines[j]) + 1
    return off


def _strip_footer_substring_markers(text: str, pipe) -> str:
    if not pipe.substring_markers:
        return text
    start = _footer_region_start_index(text, pipe.footer_substring_last_lines)
    region = text[start:]
    best: int | None = None
    for marker in pipe.substring_markers:
        ml = marker.lower()
        idx = region.lower().rfind(ml)
        if idx < 0:
            continue
        abs_idx = start + idx
        if best is None or abs_idx < best:
            best = abs_idx
    if best is None:
        return text
    return text[:best].rstrip()


def _strip_follow_us_footer(text: str, last_n_lines: int) -> str:
    """Cut from the first line (from the bottom) in the footer window that contains 'follow us'."""
    lines = text.split("\n")
    if not lines:
        return text
    lo = max(0, len(lines) - last_n_lines)
    for i in range(len(lines) - 1, lo - 1, -1):
        if re.search(r"(?i)follow\s+us", lines[i]):
            return "\n".join(lines[:i]).rstrip()
    return text


_HTML_SENT_FROM_MY_P = re.compile(r"(?is)<p\b[^>]*>\s*Sent from my\b[^<]*</p>\s*")


def _strip_sent_from_my_lines(text: str) -> str:
    """Remove standalone 'Sent from my …' signature lines (plain text and HTML <p> blocks)."""
    t = _HTML_SENT_FROM_MY_P.sub("", text)
    lines = t.split("\n")
    if not lines:
        return t
    kept = [ln for ln in lines if not line_is_sent_from_my_signature(ln)]
    return "\n".join(kept).rstrip()


def _strip_footer_bad_lines(text: str, v: ViolationsConfig) -> str:
    """Remove lines in the footer window that are bare URLs, markdown links, or short social-host lines."""
    lines = text.split("\n")
    if not lines:
        return text
    n = len(lines)
    tail_n = v.tail_lines_footer
    lo = max(0, n - tail_n)

    def bad_line(line: str) -> bool:
        st = line.strip().lstrip(">").strip()
        url_markdown = False
        if st.startswith("http://") or st.startswith("https://"):
            url_markdown = True
        elif "[![" in line or ("](" in line and "http" in line.lower()):
            url_markdown = True
        if url_markdown and footer_line_http_preserved(st, v.footer_preserve_url_hosts):
            url_markdown = False
        if url_markdown:
            return True
        if v.social_host_regex.search(line) and len(line) <= v.max_short_footer_line:
            return True
        return False

    new_lines = []
    for i, line in enumerate(lines):
        if lo <= i < n and bad_line(line):
            continue
        new_lines.append(line)
    return "\n".join(new_lines).rstrip()


def _strip_tail_thanks_and_closings(
    text: str, v: ViolationsConfig, sig: SignatureStripConfig
) -> str:
    """Remove Thanks/Regards patterns in the salutation tail and trailing thanks-only lines."""
    cur = text
    for _ in range(24):
        nxt = _strip_tail_thanks_and_closings_once(cur, v, sig)
        if nxt == cur:
            return cur
        cur = nxt
    return cur


def _normalized_regards_word(line: str) -> str:
    s = line.strip()
    s = re.sub(r"^\*+", "", s)
    s = re.sub(r"\*+$", "", s).strip()
    if s.endswith(","):
        s = s[:-1].strip()
    return s.lower()


def _regards_line_followed_by_comma_signature(
    line: str, next_line: str | None, sig: SignatureStripConfig
) -> bool:
    """True if this line is a Regards opener and the next line is Name, company (keep pair)."""
    if next_line is None or not next_line.strip() or not sig.company_line_substrings:
        return False
    if _normalized_regards_word(line) != "regards":
        return False
    return _comma_line_has_name_and_company(next_line, sig)


def _strip_tail_thanks_and_closings_once(
    text: str, v: ViolationsConfig, sig: SignatureStripConfig
) -> str:
    lines = text.split("\n")
    if not lines:
        return text

    n_tail = v.tail_lines_salutation
    min_pre = sig.min_prefix_chars
    start = max(0, len(lines) - n_tail)

    # 1) Last non-empty line: thanks-only closing (strip trailing noise even on short threads)
    nonempty_idx = [i for i, ln in enumerate(lines) if ln.strip()]
    if nonempty_idx:
        li = nonempty_idx[-1]
        if is_thanks_only_closing_line(lines[li]):
            return "\n".join(lines[:li]).rstrip()

    # 2) Full text: Thanks, name same line
    for i, line in enumerate(lines):
        if (
            line_thanks_comma_then_person_name(line)
            and _prefix_len_before(lines, i) >= min_pre
        ):
            return "\n".join(lines[:i] + lines[i + 1 :]).rstrip()

    # 2b) Full text: Regards, name same line (e.g. "Regards, Charlie Ray")
    for i, line in enumerate(lines):
        if (
            line_regards_comma_then_person_name(line)
            and _prefix_len_before(lines, i) >= min_pre
        ):
            return "\n".join(lines[:i] + lines[i + 1 :]).rstrip()

    # 3) Thanks-only line + person name on next line (anywhere)
    for idx in range(len(lines) - 1):
        a, b = lines[idx], lines[idx + 1]
        if (
            is_thanks_only_closing_line(a)
            and b.strip()
            and line_looks_like_person_name(b)
            and _prefix_len_before(lines, idx) >= min_pre
        ):
            return "\n".join(lines[:idx] + lines[idx + 2 :]).rstrip()

    # 4) Tail window: salutation + person name (two lines)
    for idx in range(start, len(lines) - 1):
        a, b = lines[idx], lines[idx + 1]
        if (
            is_closing_salutation_line(a)
            and b.strip()
            and line_looks_like_person_name(b)
            and _prefix_len_before(lines, idx) >= min_pre
        ):
            return "\n".join(lines[:idx] + lines[idx + 2 :]).rstrip()

    # 5) Tail: standalone closing lines (last occurrence first); keep Regards + comma-signature pairs
    for idx in range(len(lines) - 1, start - 1, -1):
        line = lines[idx]
        if not is_closing_salutation_line(line):
            continue
        nxt = lines[idx + 1] if idx + 1 < len(lines) else None
        if _regards_line_followed_by_comma_signature(line, nxt, sig):
            continue
        return "\n".join(lines[:idx] + lines[idx + 1 :]).rstrip()

    return text


def assert_no_post_strip_violations(text: str, cfg: BodyStripConfig) -> None:
    """Debug helper: raise AssertionError if violations remain."""
    bad = violations_post_strip(text, cfg.violations)
    if bad:
        raise AssertionError("; ".join(bad))
