#!/usr/bin/env python3
"""Scan tickets.ndjson for email reply-header patterns (On … wrote:).

Reads regexes from ``reply_header_audit`` in ``config/zendesk_body_strip.yaml``.
Writes:
  - HTML report with Tailwind (open in browser)
  - Plain-text file containing only proposed strip tails (for LoRA impact review)

Usage::

    # From repo root (2020+ tickets, dedicated outputs):
    ./audit-reply-headers.zsh

    # From server/:
    python scripts/audit_reply_headers.py
    python scripts/audit_reply_headers.py --ticket-since 2020-01-01 --output-html ...
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml

_SERVER_ROOT = Path(__file__).resolve().parents[1]
if str(_SERVER_ROOT) not in sys.path:
    sys.path.insert(0, str(_SERVER_ROOT))

from training.zendesk.strip_common import normalize_text  # noqa: E402


def parse_zendesk_created_at(raw: str) -> datetime | None:
    """Parse ticket ``created_at`` (ISO, often with Z suffix) to UTC-aware datetime."""
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def parse_ticket_since_arg(s: str) -> datetime:
    """Parse ``--ticket-since`` as ``YYYY-MM-DD`` (UTC midnight) or full ISO datetime."""
    s = s.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        y, mo, d = int(s[0:4]), int(s[5:7]), int(s[8:10])
        return datetime(y, mo, d, tzinfo=timezone.utc)
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def ticket_created_on_or_after(record: dict, cutoff: datetime) -> bool:
    """True if ``ticket.created_at`` parses and is >= ``cutoff`` (UTC). Missing/bad date → False."""
    t = record.get("ticket")
    if not isinstance(t, dict):
        return False
    raw = t.get("created_at")
    if not isinstance(raw, str) or not raw.strip():
        return False
    dt = parse_zendesk_created_at(raw)
    if dt is None:
        return False
    return dt >= cutoff


@dataclass
class PatternDef:
    id: str
    label: str
    regex: re.Pattern[str]


@dataclass
class MatchRecord:
    ticket_id: int
    created_at: str | None
    field: str
    pattern_id: str
    pattern_label: str
    full_text: str
    match_start: int
    proposed_strip_tail: str


def load_audit_config(path: Path) -> tuple[bool, list[PatternDef]]:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise ValueError(f"{path}: root must be a mapping")
    raw = doc.get("reply_header_audit")
    if raw is None:
        raise ValueError(f"{path}: missing reply_header_audit section")
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: reply_header_audit must be a mapping")
    norm = bool(raw.get("normalize_like_stage2", True))
    plist = raw.get("patterns")
    if not isinstance(plist, list) or not plist:
        raise ValueError(f"{path}: reply_header_audit.patterns must be a non-empty list")
    patterns: list[PatternDef] = []
    for i, p in enumerate(plist):
        if not isinstance(p, dict):
            raise ValueError(f"{path}: patterns[{i}] must be a mapping")
        pid = p.get("id")
        label = p.get("label")
        raws = p.get("regex")
        if not isinstance(pid, str) or not pid.strip():
            raise ValueError(f"{path}: patterns[{i}].id must be a non-empty string")
        if not isinstance(label, str):
            label = pid
        if not isinstance(raws, str) or not raws.strip():
            raise ValueError(f"{path}: patterns[{i}].regex must be a non-empty string")
        try:
            cre = re.compile(raws)
        except re.error as e:
            raise ValueError(f"{path}: patterns[{i}].regex invalid: {e}") from e
        patterns.append(PatternDef(id=pid.strip(), label=label.strip(), regex=cre))
    return norm, patterns


def iter_text_fields(record: dict) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    t = record.get("ticket")
    if isinstance(t, dict):
        d = t.get("description")
        if isinstance(d, str) and d.strip():
            out.append(("description", d))
    comments = record.get("comments")
    if isinstance(comments, list):
        for c in comments:
            if not isinstance(c, dict):
                continue
            cid = c.get("id")
            body = c.get("body")
            if isinstance(body, str) and body.strip():
                label = f"comment:{cid}" if cid is not None else "comment:?"
                out.append((label, body))
    return out


def scan_record(
    record: dict,
    patterns: list[PatternDef],
    normalize: bool,
    pattern_id_filter: set[str] | None,
) -> list[MatchRecord]:
    matches: list[MatchRecord] = []
    t = record.get("ticket")
    tid = t.get("id") if isinstance(t, dict) else None
    if not isinstance(tid, int):
        return matches
    created = t.get("created_at") if isinstance(t, dict) else None
    created_s = created if isinstance(created, str) else None

    for field_label, raw_text in iter_text_fields(record):
        text = normalize_text(raw_text) if normalize else raw_text.replace("\r\n", "\n").replace("\r", "\n")
        for pd in patterns:
            if pattern_id_filter is not None and pd.id not in pattern_id_filter:
                continue
            m = pd.regex.search(text)
            if not m:
                continue
            start = m.start()
            tail = text[start:]
            matches.append(
                MatchRecord(
                    ticket_id=tid,
                    created_at=created_s,
                    field=field_label,
                    pattern_id=pd.id,
                    pattern_label=pd.label,
                    full_text=text,
                    match_start=start,
                    proposed_strip_tail=tail,
                )
            )

    return matches


def escape_highlight(full: str, start: int) -> str:
    before = html.escape(full[:start])
    hl = html.escape(full[start:])
    return before + (
        '<mark class="bg-amber-200 text-slate-900 dark:bg-amber-600/50 dark:text-amber-50">'
        + hl
        + "</mark>"
    )


def write_html(
    out_path: Path,
    all_matches: list[MatchRecord],
    patterns_used: list[PatternDef],
    source: str,
    filter_note: str | None = None,
) -> None:
    by_ticket: dict[int, list[MatchRecord]] = {}
    for m in all_matches:
        by_ticket.setdefault(m.ticket_id, []).append(m)

    tickets_sorted = sorted(by_ticket.keys())

    pat_opts = "".join(
        f'<option value="{html.escape(p.id)}">{html.escape(p.label)}</option>'
        for p in patterns_used
    )

    body_parts: list[str] = []
    for tid in tickets_sorted:
        rows = by_ticket[tid]
        first = rows[0]
        date = html.escape(first.created_at or "—")
        cards = []
        for m in rows:
            pid_esc = html.escape(m.pattern_id)
            content = escape_highlight(m.full_text, m.match_start)
            cards.append(
                f"""
    <article class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm dark:border-slate-700 dark:bg-slate-900/80" data-pattern="{pid_esc}">
      <div class="mb-3 flex flex-wrap items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
        <span class="rounded-full bg-slate-100 px-2 py-0.5 font-mono text-slate-700 dark:bg-slate-800 dark:text-slate-300">{html.escape(m.field)}</span>
        <span class="rounded-full bg-amber-100 px-2 py-0.5 text-amber-900 dark:bg-amber-900/40 dark:text-amber-100">{html.escape(m.pattern_label)}</span>
      </div>
      <pre class="whitespace-pre-wrap break-words font-sans text-sm leading-relaxed text-slate-800 dark:text-slate-200">{content}</pre>
    </article>
"""
            )
        body_parts.append(
            f"""
  <section class="mb-10 scroll-mt-4" id="ticket-{tid}" data-ticket="{tid}">
    <h2 class="mb-4 flex flex-wrap items-baseline gap-3 border-b border-slate-200 pb-2 font-display text-xl font-semibold text-slate-900 dark:border-slate-700 dark:text-slate-100">
      <span>Ticket <span class="font-mono text-amber-700 dark:text-amber-400">{tid}</span></span>
      <time class="text-sm font-normal text-slate-500 dark:text-slate-400">{date}</time>
    </h2>
    <div class="space-y-4">{"".join(cards)}</div>
  </section>
"""
        )

    filter_html = ""
    if filter_note:
        filter_html = (
            '<br/><span class="text-slate-500 dark:text-slate-500">'
            + html.escape(filter_note)
            + "</span>"
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="en" class="h-full">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Reply-header audit — {len(tickets_sorted)} tickets</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          fontFamily: {{
            display: ['"Source Serif 4"', 'Georgia', 'serif'],
            sans: ['"DM Sans"', 'system-ui', 'sans-serif'],
          }},
        }},
      }},
    }};
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,600;1,9..40,400&family=Source+Serif+4:opsz,wght@8..60,600&display=swap" rel="stylesheet"/>
</head>
<body class="min-h-full bg-gradient-to-b from-slate-50 to-slate-100 font-sans text-slate-900 dark:from-slate-950 dark:to-slate-900 dark:text-slate-100">
  <header class="sticky top-0 z-10 border-b border-slate-200/80 bg-white/90 px-4 py-4 backdrop-blur dark:border-slate-800 dark:bg-slate-950/90">
    <div class="mx-auto flex max-w-4xl flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="font-display text-2xl font-semibold tracking-tight text-slate-900 dark:text-white">Reply-header audit</h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-400">
          <span class="font-mono text-xs">{html.escape(source)}</span>
          — <strong>{len(tickets_sorted)}</strong> tickets, <strong>{len(all_matches)}</strong> field matches.{filter_html}
          <br/><span class="text-amber-800 dark:text-amber-300">Amber highlight</span> = proposed strip from first match to end of field.
        </p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <label class="text-sm text-slate-600 dark:text-slate-400">Filter pattern</label>
        <select id="patFilter" class="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800">
          <option value="">All patterns</option>
          {pat_opts}
        </select>
        <button type="button" id="darkToggle" class="rounded-lg border border-slate-300 px-3 py-2 text-sm dark:border-slate-600">Dark</button>
      </div>
    </div>
  </header>
  <main class="mx-auto max-w-4xl px-4 py-8">
    {"".join(body_parts)}
  </main>
  <footer class="border-t border-slate-200 py-6 text-center text-xs text-slate-500 dark:border-slate-800 dark:text-slate-500">
    Generated by scripts/audit_reply_headers.py — for LoRA / training noise review.
  </footer>
  <script>
    document.getElementById('patFilter').addEventListener('change', function() {{
      const v = this.value;
      document.querySelectorAll('article[data-pattern]').forEach(function(el) {{
        if (!v) {{ el.classList.remove('hidden'); return; }}
        const show = el.getAttribute('data-pattern') === v;
        el.classList.toggle('hidden', !show);
      }});
      document.querySelectorAll('main section').forEach(function(sec) {{
        const visible = sec.querySelectorAll('article:not(.hidden)').length;
        sec.classList.toggle('hidden', visible === 0);
      }});
    }});
    document.getElementById('darkToggle').addEventListener('click', function() {{
      document.documentElement.classList.toggle('dark');
    }});
  </script>
</body>
</html>
"""
    out_path.write_text(html_doc, encoding="utf-8")


def write_matches_txt(
    out_path: Path,
    all_matches: list[MatchRecord],
    header_extra: str | None = None,
) -> None:
    lines: list[str] = []
    lines.append("# Proposed strip tails only (from first regex match through end of field).")
    lines.append("# One block per match — use for LoRA noise estimation.")
    if header_extra:
        lines.append(header_extra)
    lines.append("")
    for m in all_matches:
        lines.append(f"=== ticket {m.ticket_id} | {m.field} | pattern:{m.pattern_id} ===")
        lines.append(m.proposed_strip_tail.rstrip())
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit email reply headers in tickets.ndjson")
    ap.add_argument(
        "--input",
        type=Path,
        default=_SERVER_ROOT / "data/processed/tickets.ndjson",
        help="Path to tickets.ndjson",
    )
    ap.add_argument(
        "--config",
        type=Path,
        default=_SERVER_ROOT / "config/zendesk_body_strip.yaml",
        help="YAML containing reply_header_audit",
    )
    ap.add_argument(
        "--output-html",
        type=Path,
        default=_SERVER_ROOT / "data/processed/reply_header_audit.html",
        help="Write HTML report",
    )
    ap.add_argument(
        "--output-text",
        type=Path,
        default=_SERVER_ROOT / "data/processed/reply_header_matches.txt",
        help="Write plain-text tails only",
    )
    ap.add_argument(
        "--patterns",
        type=str,
        default="",
        help="Comma-separated pattern ids (default: all from config)",
    )
    ap.add_argument(
        "--ticket-since",
        type=str,
        default=None,
        metavar="DATE",
        help=(
            "Only include tickets whose ticket.created_at is on or after this instant (UTC). "
            "Use YYYY-MM-DD or ISO datetime. Records without a parseable created_at are skipped when set."
        ),
    )
    args = ap.parse_args()

    ticket_since_dt: datetime | None = None
    if args.ticket_since and str(args.ticket_since).strip():
        ticket_since_dt = parse_ticket_since_arg(str(args.ticket_since))

    normalize, patterns = load_audit_config(args.config)
    pat_filter: set[str] | None = None
    if args.patterns.strip():
        pat_filter = {x.strip() for x in args.patterns.split(",") if x.strip()}

    if not args.input.is_file():
        print(f"Error: input not found: {args.input}", file=sys.stderr)
        return 1

    all_matches: list[MatchRecord] = []
    n_lines = 0
    n_skipped_before_cutoff = 0
    with args.input.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            n_lines += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ticket_since_dt is not None and not ticket_created_on_or_after(record, ticket_since_dt):
                n_skipped_before_cutoff += 1
                continue
            all_matches.extend(scan_record(record, patterns, normalize, pat_filter))

    filter_note: str | None = None
    txt_header_extra: str | None = None
    if ticket_since_dt is not None:
        d = ticket_since_dt.date().isoformat()
        filter_note = f"Tickets with created_at ≥ {d} (UTC)."
        txt_header_extra = f"# ticket.created_at >= {d} (UTC)"

    args.output_html.parent.mkdir(parents=True, exist_ok=True)
    write_html(
        args.output_html,
        all_matches,
        patterns,
        str(args.input.resolve()),
        filter_note=filter_note,
    )
    write_matches_txt(args.output_text, all_matches, header_extra=txt_header_extra)

    parts = [f"Scanned {n_lines} records"]
    if ticket_since_dt is not None:
        parts.append(f"skipped {n_skipped_before_cutoff} (before --ticket-since)")
    parts.append(f"{len(all_matches)} field matches")
    print(", ".join(parts) + ".")
    print(f"HTML: {args.output_html.resolve()}")
    print(f"Text: {args.output_text.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
