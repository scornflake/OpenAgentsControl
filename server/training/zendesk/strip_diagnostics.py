"""Strip SWB support-bundle dumps and macOS crash pastes from ticket bodies (stage-2 pre-pass)."""

from __future__ import annotations

import re

from training.zendesk.strip_config import DiagnosticsStripConfig

# SWB banners: multiline (relaxed indent), compressed (no newlines between === and title),
# late title line with SWB lookahead, or ==== then newline then title (mid-line ====).
_RE_SWB_R1_MULTILINE = re.compile(
    r"(?m)^\s*={10,}\s*\n\s*APP AND LICENSING DETAILS\s*\n\s*={10,}",
    re.IGNORECASE,
)
_RE_SWB_R2_COMPRESSED = re.compile(
    r"(?m)^\s*={10,}\s*APP AND LICENSING DETAILS\s*={10,}",
    re.IGNORECASE,
)
# Title-only line: human prose may appear above (ticket 46618).
_RE_SWB_R3_TITLE_LINE = re.compile(r"(?m)^\s*APP AND LICENSING DETAILS\s*$", re.IGNORECASE)
_SWB_R3_LOOKAHEAD = re.compile(
    r"(?is)(ERROR DETAILS|MACHINE DETAILS|--\s*APP|Date:\s*\d{4})",
)
_R3_LOOKAHEAD_WINDOW = 4000

# Mid-line: ...====\nAPP AND LICENSING (ticket 46819).
_RE_SWB_R4_CONCAT = re.compile(r"={10,}\s*\n\s*APP AND LICENSING DETAILS", re.IGNORECASE)

# Email quote prefixes: `>`, `>>`, `> >` before each banner line (tickets 43800, 109353).
_QP = r"(?:>\s*)+"
_RE_SWB_R1_QUOTED_MULTILINE = re.compile(
    rf"(?m)^{_QP}={{10,}}\s*\n\s*{_QP}APP AND LICENSING DETAILS\s*\n\s*{_QP}={{10,}}",
    re.IGNORECASE,
)
_RE_SWB_R2_QUOTED_COMPRESSED = re.compile(
    rf"(?m)^{_QP}={{10,}}\s*APP AND LICENSING DETAILS\s*={{10,}}",
    re.IGNORECASE,
)
_RE_SWB_R3_QUOTED_TITLE_LINE = re.compile(
    rf"(?m)^{_QP}APP AND LICENSING DETAILS\s*$",
    re.IGNORECASE,
)
_RE_SWB_R4_QUOTED_CONCAT = re.compile(
    rf"{_QP}={{10,}}\s*\n\s*{_QP}APP AND LICENSING DETAILS",
    re.IGNORECASE,
)

# Truncated bundle: no APP section; LOCALE then MACHINE (ticket 43668), or MACHINE only.
_RE_SWB_LOCALE_PLAIN = re.compile(
    r"(?m)^\s*={10,}\s*\n\s*LOCALE DETAILS\s*\n\s*={10,}",
    re.IGNORECASE,
)
_RE_SWB_LOCALE_QUOTED = re.compile(
    rf"(?m)^{_QP}={{10,}}\s*\n\s*{_QP}LOCALE DETAILS\s*\n\s*{_QP}={{10,}}",
    re.IGNORECASE,
)
_LOCALE_LOOKAHEAD = re.compile(r"(?is)MACHINE DETAILS")
_LOCALE_LOOKAHEAD_WINDOW = 4000

_RE_SWB_MACHINE_PLAIN = re.compile(
    r"(?m)^\s*={10,}\s*\n\s*MACHINE DETAILS\s*\n\s*={10,}",
    re.IGNORECASE,
)
_RE_SWB_MACHINE_QUOTED = re.compile(
    rf"(?m)^{_QP}={{10,}}\s*\n\s*{_QP}MACHINE DETAILS\s*\n\s*{_QP}={{10,}}",
    re.IGNORECASE,
)
_MACHINE_LOOKAHEAD = re.compile(
    r"(?is)(System Software Overview|Kernel Version:)",
)
_MACHINE_LOOKAHEAD_WINDOW = 1200

_SWB_STACKTRACE = "Generated exception specifically for backtrace"

_TRANSLATED_REPORT = re.compile(r"Translated Report \(Full Report Below\)", re.IGNORECASE)

_RE_EXC_TYPE = re.compile(r"(?m)^Exception Type:\s+EXC_", re.IGNORECASE)

_RE_CRASH_THREAD = re.compile(r"(?m)^(Crashed Thread:|Thread \d+ Crashed::)", re.IGNORECASE)

_RE_PROCESS_ISHOWU = re.compile(r"(?m)^Process:\s+.*iShowU", re.IGNORECASE)
_RE_IDENTIFIER_APP = re.compile(
    r"(?m)^Identifier:\s+.*com\.(shinywhitebox|tcdc)",
    re.IGNORECASE,
)

# macOS mail subject that duplicates crash header (no body text).
_RE_SUBJECT_CRASH_THREAD_ONLY = re.compile(r"^\s*Crashed Thread:\s*\d+\s*$", re.IGNORECASE)

# Zendesk CSAT survey subject (request #NNN: How would you rate…).
_RE_SUBJECT_CSAT = re.compile(
    r"^\s*(?:Re:\s*)?Request\s*#\d+:\s*How would you rate the support you received\?\s*$",
    re.IGNORECASE,
)

_LEGACY_CHUNK = 800

_MAX_STRIP_ROUNDS = 3

# Zendesk / email bodies often use + instead of spaces (form-encoded style). Diagnostic
# regexes expect normal spaces (e.g. APP AND LICENSING DETAILS, Generated exception…).
_RE_PLUS_BETWEEN_ALNUM = re.compile(r"([a-zA-Z0-9])\+([a-zA-Z0-9])")
_MAX_PLUS_MERGE_PASSES = 64


def merge_plus_between_alnum(s: str) -> str:
    """Replace ``+`` between two alphanumeric characters with a space (repeat until stable).

    Chains like ``a+b+c`` and ``APP+AND+LICENSING`` require multiple passes. Does not
    match ``+`` next to punctuation (e.g. leaves ``C++`` unchanged).
    """
    cur = s
    for _ in range(_MAX_PLUS_MERGE_PASSES):
        nxt = _RE_PLUS_BETWEEN_ALNUM.sub(r"\1 \2", cur)
        if nxt == cur:
            return cur
        cur = nxt
    return cur


def strip_crash_subject_line(subject: str, cfg: DiagnosticsStripConfig) -> str:
    """Clear subject when it is only a redundant crash thread label (training noise)."""
    if not cfg.enabled or not cfg.strip_crash_subject:
        return subject
    if _RE_SUBJECT_CRASH_THREAD_ONLY.match(subject):
        return ""
    return subject


def strip_csat_subject_line(subject: str, cfg: DiagnosticsStripConfig) -> str:
    """Clear subject when it is only the Zendesk satisfaction-survey title (training noise)."""
    if not cfg.enabled or not cfg.strip_csat_subject:
        return subject
    if _RE_SUBJECT_CSAT.match(subject):
        return ""
    return subject


def _swb_bundle_start_through_eof(text: str) -> int | None:
    """Earliest index from which to cut SWB support bundle through EOF, or None."""
    starts: list[int] = []

    m = _RE_SWB_R1_MULTILINE.search(text)
    if m:
        starts.append(m.start())

    m = _RE_SWB_R2_COMPRESSED.search(text)
    if m:
        starts.append(m.start())

    m = _RE_SWB_R4_CONCAT.search(text)
    if m:
        starts.append(m.start())

    m = _RE_SWB_R1_QUOTED_MULTILINE.search(text)
    if m:
        starts.append(m.start())

    m = _RE_SWB_R2_QUOTED_COMPRESSED.search(text)
    if m:
        starts.append(m.start())

    m = _RE_SWB_R4_QUOTED_CONCAT.search(text)
    if m:
        starts.append(m.start())

    for m in _RE_SWB_R3_TITLE_LINE.finditer(text):
        window = text[m.start() : m.start() + _R3_LOOKAHEAD_WINDOW]
        if _SWB_R3_LOOKAHEAD.search(window):
            starts.append(m.start())

    for m in _RE_SWB_R3_QUOTED_TITLE_LINE.finditer(text):
        window = text[m.start() : m.start() + _R3_LOOKAHEAD_WINDOW]
        if _SWB_R3_LOOKAHEAD.search(window):
            starts.append(m.start())

    for m in _RE_SWB_LOCALE_PLAIN.finditer(text):
        window = text[m.start() : m.start() + _LOCALE_LOOKAHEAD_WINDOW]
        if _LOCALE_LOOKAHEAD.search(window):
            starts.append(m.start())

    for m in _RE_SWB_LOCALE_QUOTED.finditer(text):
        window = text[m.start() : m.start() + _LOCALE_LOOKAHEAD_WINDOW]
        if _LOCALE_LOOKAHEAD.search(window):
            starts.append(m.start())

    for m in _RE_SWB_MACHINE_PLAIN.finditer(text):
        window = text[m.start() : m.start() + _MACHINE_LOOKAHEAD_WINDOW]
        if _MACHINE_LOOKAHEAD.search(window):
            starts.append(m.start())

    for m in _RE_SWB_MACHINE_QUOTED.finditer(text):
        window = text[m.start() : m.start() + _MACHINE_LOOKAHEAD_WINDOW]
        if _MACHINE_LOOKAHEAD.search(window):
            starts.append(m.start())

    if not starts:
        return None
    return min(starts)


def _legacy_process_cut(text: str) -> int | None:
    """First line-start Process:…iShowU… where Identifier: com.shinywhitebox|tcdc appears within next N bytes."""
    for m in _RE_PROCESS_ISHOWU.finditer(text):
        chunk = text[m.start() : m.start() + _LEGACY_CHUNK]
        if _RE_IDENTIFIER_APP.search(chunk):
            return m.start()
    return None


def _fenced_ns_exception_range(text: str) -> tuple[int, int] | None:
    """First ``` … ``` block whose head looks like an NSException / crash paste. Returns [start, end)."""
    pos = 0
    while True:
        i = text.find("```", pos)
        if i < 0:
            return None
        j = text.find("```", i + 3)
        if j < 0:
            return None
        inner = text[i + 3 : j]
        head = inner[:500]
        if (
            "Exception Name:" in head
            or "NSInternalInconsistencyException" in head
            or ("NSException" in head and "Exception" in inner[:300])
        ):
            end = j + 3
            return (i, end)
        pos = j + 3


def _earliest_diagnostic_range(text: str, cfg: DiagnosticsStripConfig) -> tuple[int, int, str] | None:
    """Return (start, end, kind) for the earliest removal, or None. ``end`` is exclusive."""
    candidates: list[tuple[int, int, str]] = []
    n = len(text)

    if cfg.swb_support_bundle:
        swb = _swb_bundle_start_through_eof(text)
        if swb is not None:
            candidates.append((swb, n, "swb_bundle"))

    if cfg.swb_stacktrace_suffix:
        j = text.find(_SWB_STACKTRACE)
        if j >= 0:
            candidates.append((j, n, "swb_stacktrace"))

    if cfg.macos_crash_paste:
        m = _TRANSLATED_REPORT.search(text)
        if m:
            candidates.append((m.start(), n, "mac_translated_report"))

        m = _RE_EXC_TYPE.search(text)
        if m:
            candidates.append((m.start(), n, "mac_exception_type"))

        m = _RE_CRASH_THREAD.search(text)
        if m:
            candidates.append((m.start(), n, "mac_crashed_thread"))

        lp = _legacy_process_cut(text)
        if lp is not None:
            candidates.append((lp, n, "mac_legacy_process"))

    if cfg.fenced_ns_exception:
        fr = _fenced_ns_exception_range(text)
        if fr is not None:
            a, b = fr
            candidates.append((a, b, "fenced_ns_exception"))

    if not candidates:
        return None
    return min(candidates, key=lambda x: x[0])


def strip_diagnostic_noise(
    text: str,
    cfg: DiagnosticsStripConfig,
) -> tuple[str, list[tuple[str, str]]]:
    """Remove diagnostic / crash attachments from ticket bodies.

    Returns stripped text and event tuples ``("diagnostic", <kind>)`` for each round that removed text.
    """
    if not cfg.enabled:
        return text, []

    text = merge_plus_between_alnum(text)

    events: list[tuple[str, str]] = []
    cur = text
    for _ in range(_MAX_STRIP_ROUNDS):
        hit = _earliest_diagnostic_range(cur, cfg)
        if hit is None:
            break
        start, end, kind = hit
        nxt = (cur[:start] + cur[end:]).rstrip()
        if nxt == cur:
            break
        events.append(("diagnostic", kind))
        cur = nxt
    return cur, events
