"""Generate a static HTML report for a stage-4 answer-selection experiment (answers.jsonl + tickets NDJSON)."""

from __future__ import annotations

import html
import json
import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from training.data.date_window import (
    DateWindowBounds,
    bounds_from_last_answers,
    format_date_window_header,
    parse_date_window_from_config,
    ticket_rec_matches_date_window,
)
from training.data.select_answers import answer_row_is_valid_mapping, classify_comments
from training.zendesk.authors_config import load_author_map

_CONFIDENCE_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}


def _normalize_confidence(conf: Any) -> str:
    if isinstance(conf, str) and conf.strip():
        return conf.strip().lower()
    return "unknown"


def _normalize_answer_source(ans: dict[str, Any]) -> str:
    s = ans.get("source")
    if isinstance(s, str) and s.strip():
        return s.strip().lower()
    return ""


def _confidence_sort_key(conf_norm: str) -> tuple[int, str]:
    if conf_norm in _CONFIDENCE_ORDER:
        return (_CONFIDENCE_ORDER[conf_norm], "")
    return (3, conf_norm)


def _zendesk_agent_ticket_url_from_ticket(ticket_id: int, ticket: dict[str, Any] | None) -> str | None:
    if not isinstance(ticket_id, int) or ticket_id <= 0:
        return None
    t = ticket or {}
    api_url = t.get("url")
    if isinstance(api_url, str) and api_url.strip():
        p = urlparse(api_url.strip())
        if p.scheme and p.netloc:
            return f"{p.scheme}://{p.netloc}/agent/tickets/{ticket_id}"
    return None


def _zendesk_agent_ticket_url_from_subdomain(subdomain: str, ticket_id: int) -> str | None:
    sub = subdomain.strip()
    if not sub or not isinstance(ticket_id, int) or ticket_id <= 0:
        return None
    return f"https://{sub}.zendesk.com/agent/tickets/{ticket_id}"


def _resolve_zendesk_agent_ticket_url(
    ticket_id: int,
    ticket: dict[str, Any] | None,
    *,
    fallback_subdomain: str | None,
) -> str | None:
    u = _zendesk_agent_ticket_url_from_ticket(ticket_id, ticket)
    if u is not None:
        return u
    if fallback_subdomain:
        return _zendesk_agent_ticket_url_from_subdomain(fallback_subdomain, ticket_id)
    return None


def _effective_zendesk_subdomain(*, cli: str | None, cfg: dict[str, Any]) -> str | None:
    if cli is not None and str(cli).strip():
        return str(cli).strip()
    raw = cfg.get("zendesk_subdomain")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    env = os.environ.get("ZENDESK_SUBDOMAIN", "").strip()
    if env:
        return env
    return None


def _ticket_header_line_html(ticket_id: int, agent_url: str | None) -> str:
    cls = "text-xs font-semibold uppercase tracking-wide text-slate-500"
    label = f"Ticket #{ticket_id}"
    if agent_url:
        href = html.escape(agent_url, quote=True)
        label_e = html.escape(label)
        return (
            f'<p class="{cls}"><a href="{href}" target="_blank" rel="noopener noreferrer" '
            f'class="text-slate-500 underline decoration-slate-300 hover:text-slate-700">{label_e}</a></p>'
        )
    return f'<p class="{cls}">{html.escape(label)}</p>'


def _parse_failure_header_html(ticket_id: int | None, agent_url: str | None) -> str:
    cls = "text-sm font-semibold text-rose-900"
    if ticket_id is None:
        return f'<p class="{cls}">Parse failure (ticket #—)</p>'
    label = f"Parse failure (ticket #{ticket_id})"
    if agent_url:
        href = html.escape(agent_url, quote=True)
        label_e = html.escape(label)
        return (
            f'<p class="{cls}"><a href="{href}" target="_blank" rel="noopener noreferrer" '
            f'class="text-rose-900 underline decoration-rose-300 hover:text-rose-950">{label_e}</a></p>'
        )
    return f'<p class="{cls}">{html.escape(label)}</p>'


def _ticket_summary_under_description_html(ticket_summary: Any) -> str:
    """LLM ticket summary below the raw Zendesk description."""
    if ticket_summary is None or not str(ticket_summary).strip():
        return ""
    ts_esc = html.escape(str(ticket_summary).strip())
    return f"""
        <p class="mt-4 text-xs font-semibold uppercase tracking-wide text-slate-500">Ticket summary</p>
        <div class="mt-2 max-h-[28rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-700">{ts_esc}</div>"""


def _reasoning_details_html(reasoning: Any, comments_summary: Any) -> str:
    """Expandable Reasoning block: optional comments_summary, then model reasoning text."""
    r = str(reasoning).strip() if reasoning is not None else ""
    cs = str(comments_summary).strip() if comments_summary is not None else ""
    if not r and not cs:
        return ""
    blocks: list[str] = []
    if cs:
        blocks.append(
            f"""
      <div>
        <p class="text-xs font-semibold uppercase tracking-wide text-slate-500">Comments summary</p>
        <p class="mt-2 whitespace-pre-wrap">{html.escape(cs)}</p>
      </div>"""
        )
    if r:
        if cs:
            blocks.append(
                f"""
      <div>
        <p class="text-xs font-semibold uppercase tracking-wide text-slate-500">Model reasoning</p>
        <p class="mt-2 whitespace-pre-wrap">{html.escape(r)}</p>
      </div>"""
            )
        else:
            blocks.append(f"""
      <p class="mt-2 whitespace-pre-wrap">{html.escape(r)}</p>""")
    inner = "\n".join(blocks)
    return f"""
      <details class="mt-3 rounded-lg border border-gray-200 bg-gray-50/80 p-3 text-sm text-gray-700">
        <summary class="cursor-pointer font-medium text-gray-900">Reasoning</summary>
        <div class="mt-2 space-y-4">{inner}
        </div>
      </details>"""


def _error_card_title_plain(title: str) -> str:
    return f'<p class="text-sm font-semibold text-amber-900">{html.escape(title)}</p>'


def _error_card_title_ticket(ticket_id: int, agent_url: str | None) -> str:
    cls = "text-sm font-semibold text-amber-900"
    label = f"Ticket {ticket_id}"
    if agent_url:
        href = html.escape(agent_url, quote=True)
        label_e = html.escape(label)
        return (
            f'<p class="{cls}"><a href="{href}" target="_blank" rel="noopener noreferrer" '
            f'class="text-amber-900 underline decoration-amber-300 hover:text-amber-950">{label_e}</a></p>'
        )
    return f'<p class="{cls}">{html.escape(label)}</p>'


def _load_experiment_config(experiment_dir: Path) -> dict[str, Any]:
    cfg_path = experiment_dir / "config.yaml"
    if not cfg_path.is_file():
        print(f"visualize-experiment: config not found: {cfg_path}", file=sys.stderr)
        raise SystemExit(1)
    text = cfg_path.read_text(encoding="utf-8")
    cfg = yaml.safe_load(text)
    if not isinstance(cfg, dict):
        print(f"visualize-experiment: {cfg_path} root must be a YAML mapping", file=sys.stderr)
        raise SystemExit(1)
    return cfg


def _skip_answer_row_for_date_window(
    bounds: DateWindowBounds | None,
    ticket_id: Any,
    ticket_index: dict[int, dict[str, Any]],
) -> bool:
    """True when this row should be omitted from the report (in index and outside configured window)."""
    if bounds is None:
        return False
    if not isinstance(ticket_id, int):
        return False
    rec = ticket_index.get(ticket_id)
    if rec is None:
        return False
    return not ticket_rec_matches_date_window(rec, bounds)


def _load_answers(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                rows.append(json.loads(raw))
            except json.JSONDecodeError as e:
                print(f"visualize-experiment: {path} line {line_no}: bad JSON: {e}", file=sys.stderr)
                raise SystemExit(1) from e
    return rows


def _index_tickets_by_id(ndjson_path: Path) -> dict[int, dict[str, Any]]:
    by_id: dict[int, dict[str, Any]] = {}
    with ndjson_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(f"visualize-experiment: {ndjson_path} line {line_no}: bad JSON: {e}", file=sys.stderr)
                raise SystemExit(1) from e
            tid = obj.get("ticket", {}).get("id")
            if not isinstance(tid, int):
                continue
            by_id[tid] = obj
    return by_id


def _single_agent_only_ticket(rec: dict[str, Any], agent_ids: set[int]) -> bool:
    """True when this ticket record has exactly one allowlisted agent comment."""
    t = rec.get("ticket") or {}
    if not isinstance(t, dict):
        return False
    comments = rec.get("comments") or []
    if not isinstance(comments, list):
        comments = []
    requester_id = t.get("requester_id")
    roles = classify_comments(comments, agent_ids, requester_id)
    return roles.count("Agent") == 1


def _comment_body_by_id(comments: list[dict[str, Any]], comment_id: int) -> str | None:
    for c in comments:
        cid = c.get("id")
        if cid == comment_id:
            return (c.get("body") or "").strip()
    return None


def _sorted_comments_for_display(comments: list[Any]) -> list[dict[str, Any]]:
    raw = [c for c in comments if isinstance(c, dict)]
    indexed = list(enumerate(raw))

    def sort_key(ic: tuple[int, dict[str, Any]]) -> tuple[int, str, int, int]:
        idx, c = ic
        ts = c.get("created_at")
        ts_s = ts.strip() if isinstance(ts, str) else ""
        cid = c.get("id")
        cid_n = cid if isinstance(cid, int) else 0
        if ts_s:
            return (0, ts_s, cid_n, idx)
        return (1, "", cid_n, idx)

    return [c for _, c in sorted(indexed, key=sort_key)]


def _conversation_column_html(
    rec: dict[str, Any],
    selected_comment_id: int | None,
    *,
    not_answered: bool = False,
) -> str:
    t = rec.get("ticket") or {}
    if not isinstance(t, dict):
        t = {}
    desc = (t.get("description") or "").strip() or "(empty)"
    desc_esc = html.escape(desc)

    raw_comments = rec.get("comments") or []
    if not isinstance(raw_comments, list):
        raw_comments = []
    comments = _sorted_comments_for_display(raw_comments)

    blocks: list[str] = [
        f"""      <div>
        <p class="text-xs font-semibold uppercase tracking-wide text-slate-500">Ticket description</p>
        <div class="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{desc_esc}</div>
      </div>"""
    ]

    for c in comments:
        cid = c.get("id")
        cid_n = cid if isinstance(cid, int) else None
        ca = c.get("created_at")
        ts_disp = ca.strip() if isinstance(ca, str) and ca.strip() else "—"
        cid_part = f"#{cid_n}" if cid_n is not None else "—"
        meta_line = html.escape(f"Comment {cid_part} · {ts_disp}")
        body_esc = html.escape((c.get("body") or "").strip())
        is_sel = selected_comment_id is not None and cid_n == selected_comment_id
        if is_sel:
            sel_box = (
                "rounded-md border border-yellow-200/70 bg-yellow-50 p-3 ring-1 ring-yellow-100/80"
                if not_answered
                else "rounded-md border border-yellow-300 bg-yellow-100 p-3 ring-1 ring-yellow-200"
            )
            blocks.append(f"""
      <div class="border-t border-gray-200 pt-3" data-selected-conversation="1">
        <div class="{sel_box}">
          <p class="text-xs text-slate-600">{meta_line}</p>
          <div class="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-slate-900">{body_esc}</div>
        </div>
      </div>""")
        else:
            blocks.append(f"""
      <div class="border-t border-gray-200 pt-3">
        <p class="text-xs text-slate-500">{meta_line}</p>
        <div class="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{body_esc}</div>
      </div>""")

    inner = "\n".join(blocks)
    return f"""      <section class="p-5 md:bg-slate-50/30">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Full conversation</h3>
        <div class="max-h-[32rem] overflow-y-auto text-sm">
{inner}
        </div>
      </section>"""


def _badge_class(kind: str) -> str:
    base = "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium"
    if kind == "high":
        return f"{base} bg-emerald-100 text-emerald-800"
    if kind == "medium":
        return f"{base} bg-amber-100 text-amber-800"
    if kind == "low":
        return f"{base} bg-rose-100 text-rose-800"
    if kind == "llm":
        return f"{base} bg-violet-100 text-violet-800"
    if kind == "auto":
        return f"{base} bg-slate-100 text-slate-800"
    if kind == "not_answered":
        return f"{base} bg-sky-100 text-sky-800"
    return f"{base} bg-gray-100 text-gray-800"


def _error_card(title_html: str, message: str, ans: dict[str, Any], *, original_index: int) -> str:
    msg_e = html.escape(message)
    raw_e = html.escape(json.dumps(ans, ensure_ascii=False, indent=2))
    oi = int(original_index)
    return f"""
  <article data-row-type="error" data-original-index="{oi}" class="overflow-hidden rounded-xl border border-amber-200 bg-amber-50 shadow-sm">
    <header class="border-b border-amber-100 px-5 py-4">
      {title_html}
      <p class="mt-1 text-sm text-amber-800">{msg_e}</p>
    </header>
    <pre class="max-h-48 overflow-auto p-4 text-xs text-amber-900/90">{raw_e}</pre>
  </article>"""


def _report_script() -> str:
    cfg = json.dumps(
        {
            "confidenceOrder": _CONFIDENCE_ORDER,
        },
        ensure_ascii=False,
    )
    return f"""
<script type="application/json" id="report-viz-config">{cfg}</script>
<script>
(function () {{
  const cfg = JSON.parse(document.getElementById('report-viz-config').textContent);
  const order = cfg.confidenceOrder || {{}};
  function rank(c) {{
    const k = (c || '').toLowerCase();
    if (Object.prototype.hasOwnProperty.call(order, k)) return order[k];
    return 999;
  }}
  const container = document.getElementById('report-cards');
  if (!container) return;

  function articles() {{
    return Array.from(container.querySelectorAll('article'));
  }}

  function scrollSelectedIntoView() {{
    document.querySelectorAll('[data-selected-conversation]').forEach((el) => {{
      el.scrollIntoView({{ block: 'nearest', inline: 'nearest' }});
    }});
  }}

  function applySort(mode) {{
    const els = articles();
    if (mode === 'original') {{
      els.slice().sort(cmpOrig).forEach((el) => container.appendChild(el));
      scrollSelectedIntoView();
      return;
    }}
    const error = (a) => a.dataset.rowType === 'error';
    const ok = els.filter((a) => !error(a));
    const bad = els.filter((a) => error(a));
    function cmpTicket(a, b) {{
      const ta = parseInt(a.dataset.ticketId || '0', 10);
      const tb = parseInt(b.dataset.ticketId || '0', 10);
      return ta - tb;
    }}
    function cmpOrig(a, b) {{
      return parseInt(a.dataset.originalIndex || '0', 10) - parseInt(b.dataset.originalIndex || '0', 10);
    }}
    function cmpConfHighFirst(a, b) {{
      const ra = rank(a.dataset.confidence);
      const rb = rank(b.dataset.confidence);
      if (ra !== rb) return ra - rb;
      const sa = (a.dataset.confidence || '').toLowerCase();
      const sb = (b.dataset.confidence || '').toLowerCase();
      if (sa !== sb) return sa.localeCompare(sb);
      return cmpTicket(a, b) || cmpOrig(a, b);
    }}
    function cmpConfLowFirst(a, b) {{
      const ra = rank(a.dataset.confidence);
      const rb = rank(b.dataset.confidence);
      if (ra !== rb) return rb - ra;
      const sa = (a.dataset.confidence || '').toLowerCase();
      const sb = (b.dataset.confidence || '').toLowerCase();
      if (sa !== sb) return sb.localeCompare(sa);
      return cmpTicket(a, b) || cmpOrig(a, b);
    }}
    let sortedOk;
    if (mode === 'ticket-asc') sortedOk = ok.slice().sort(cmpTicket);
    else if (mode === 'ticket-desc') sortedOk = ok.slice().sort((a, b) => cmpTicket(b, a));
    else if (mode === 'conf-low') sortedOk = ok.slice().sort(cmpConfLowFirst);
    else sortedOk = ok.slice().sort(cmpConfHighFirst);
    bad.sort(cmpOrig);
    sortedOk.concat(bad).forEach((el) => container.appendChild(el));
    scrollSelectedIntoView();
  }}

  function applyFilters() {{
    const boxes = document.querySelectorAll('[data-viz-filter-confidence]');
    const hidden = new Set();
    boxes.forEach((cb) => {{
      if (!cb.checked) hidden.add(cb.value);
    }});
    const showSingleAgentEl = document.getElementById('report-viz-show-single-agent-only');
    const showSingleAgent = !showSingleAgentEl || showSingleAgentEl.checked;
    articles().forEach((a) => {{
      if (a.dataset.rowType === 'error') {{
        a.classList.remove('hidden');
        return;
      }}
      const c = a.dataset.confidence || '';
      let hide = hidden.has(c);
      if (!hide && !showSingleAgent && (a.dataset.singleAgentOnly || '') === '1') {{
        hide = true;
      }}
      if (hide) a.classList.add('hidden');
      else a.classList.remove('hidden');
    }});
  }}

  const sortSel = document.getElementById('report-viz-sort');
  if (sortSel) {{
    sortSel.addEventListener('change', () => applySort(sortSel.value));
  }}
  document.querySelectorAll('[data-viz-filter-confidence]').forEach((cb) => {{
    cb.addEventListener('change', applyFilters);
  }});
  const showSingleAgentCb = document.getElementById('report-viz-show-single-agent-only');
  if (showSingleAgentCb) {{
    showSingleAgentCb.addEventListener('change', applyFilters);
  }}
  applyFilters();
  scrollSelectedIntoView();
}})();
</script>"""


def run_visualize_experiment(
    *,
    experiment_dir: Path,
    out_path: Path | None,
    tickets_path: Path | None,
    no_metadata: bool = False,
    hide_confidence: list[str] | None = None,
    hide_source: list[str] | None = None,
    zendesk_subdomain: str | None = None,
    last: str | None = None,
) -> int:
    experiment_dir = experiment_dir.resolve()
    answers_path = experiment_dir / "answers.jsonl"
    if not answers_path.is_file():
        print(f"visualize-experiment: answers not found: {answers_path}", file=sys.stderr)
        return 1

    cfg = _load_experiment_config(experiment_dir)
    input_raw = cfg.get("input")
    if tickets_path is not None:
        ndjson_path = tickets_path
    else:
        if not isinstance(input_raw, str) or not input_raw.strip():
            print("visualize-experiment: config.yaml missing non-empty 'input' path", file=sys.stderr)
            return 1
        ndjson_path = Path(input_raw)

    if not ndjson_path.is_file():
        print(f"visualize-experiment: tickets NDJSON not found: {ndjson_path}", file=sys.stderr)
        return 1

    answers = _load_answers(answers_path)
    ticket_index = _index_tickets_by_id(ndjson_path)

    agent_ids_raw = cfg.get("agent_ids_config")
    if not isinstance(agent_ids_raw, str) or not agent_ids_raw.strip():
        print("visualize-experiment: config.yaml missing agent_ids_config", file=sys.stderr)
        return 1
    agent_ids_path_cfg = Path(agent_ids_raw)
    if not agent_ids_path_cfg.is_file():
        print(f"visualize-experiment: agent_ids_config not found: {agent_ids_path_cfg}", file=sys.stderr)
        return 1
    agent_ids = set(load_author_map(agent_ids_path_cfg).keys())

    hide_set = {h.strip().lower() for h in (hide_confidence or []) if h and str(h).strip()}
    hide_source_set = {h.strip().lower() for h in (hide_source or []) if h and str(h).strip()}
    zendesk_fb = _effective_zendesk_subdomain(cli=zendesk_subdomain, cfg=cfg)

    last_spec = last.strip() if isinstance(last, str) and last.strip() else None
    last_label: str | None = None
    if last_spec:
        dw = cfg.get("date_window")
        if isinstance(dw, dict) and dw:
            print(
                "visualize-experiment: --last set; ignoring config date_window",
                file=sys.stderr,
            )
        date_bounds = bounds_from_last_answers(answers, ticket_index, last_spec)
        last_label = last_spec
    else:
        date_bounds = parse_date_window_from_config(cfg)

    out = out_path if out_path is not None else experiment_dir / "report.html"
    out.parent.mkdir(parents=True, exist_ok=True)

    exp_name = experiment_dir.name

    rows_out: list[dict[str, Any]] = []
    confidences_seen: set[str] = set()

    for orig_idx, ans in enumerate(answers):
        if not answer_row_is_valid_mapping(ans):
            tid_pf = ans.get("ticket_id")
            if _skip_answer_row_for_date_window(date_bounds, tid_pf, ticket_index):
                continue
            reason = (ans.get("parse_failure_reason") or "Could not validate LLM output.").strip()
            reason_e = html.escape(reason)
            raw = ans.get("llm_response")
            raw_e = html.escape(str(raw)) if raw is not None else "(no llm_response stored)"
            tid_pf = ans.get("ticket_id")
            pf_url = (
                _resolve_zendesk_agent_ticket_url(int(tid_pf), None, fallback_subdomain=zendesk_fb)
                if isinstance(tid_pf, int)
                else None
            )
            pf_title = _parse_failure_header_html(tid_pf if isinstance(tid_pf, int) else None, pf_url)
            rows_out.append(
                {
                    "html": f"""
  <article data-row-type="error" data-original-index="{int(orig_idx)}" class="overflow-hidden rounded-xl border border-rose-200 bg-rose-50 shadow-sm">
    <header class="border-b border-rose-100 px-5 py-4">
      {pf_title}
      <p class="mt-1 text-sm text-rose-800">{reason_e}</p>
    </header>
    <section class="p-4">
      <p class="text-xs font-semibold uppercase tracking-wide text-rose-900/80">Raw LLM response</p>
      <pre class="mt-2 max-h-96 overflow-auto whitespace-pre-wrap break-words rounded border border-rose-200 bg-white p-3 text-xs text-rose-950">{raw_e}</pre>
    </section>
  </article>""",
                    "success": False,
                    "orig": orig_idx,
                    "tid": int(tid_pf) if isinstance(tid_pf, int) else 2**31 - 1,
                }
            )
            continue

        conf_norm = _normalize_confidence(ans.get("confidence"))
        if conf_norm in hide_set:
            continue

        src_norm = _normalize_answer_source(ans)
        if src_norm in hide_source_set:
            continue
        src_attr = html.escape(src_norm, quote=True)

        ticket_id = ans.get("ticket_id")
        if _skip_answer_row_for_date_window(date_bounds, ticket_id, ticket_index):
            continue
        comment_id = ans.get("comment_id")
        if not isinstance(ticket_id, int):
            rows_out.append(
                {
                    "html": _error_card(
                        _error_card_title_plain("Invalid answer row"),
                        "ticket_id is missing or not an integer.",
                        ans,
                        original_index=orig_idx,
                    ),
                    "success": False,
                    "orig": orig_idx,
                    "tid": 2**31 - 1,
                }
            )
            continue

        rec = ticket_index.get(ticket_id)
        single_agent_attr = "1" if (rec is not None and _single_agent_only_ticket(rec, agent_ids)) else "0"
        if rec is None:
            miss_url = _resolve_zendesk_agent_ticket_url(ticket_id, None, fallback_subdomain=zendesk_fb)
            rows_out.append(
                {
                    "html": _error_card(
                        _error_card_title_ticket(ticket_id, miss_url),
                        "No matching ticket in the NDJSON (export may be out of date).",
                        ans,
                        original_index=orig_idx,
                    ),
                    "success": False,
                    "orig": orig_idx,
                    "tid": ticket_id,
                }
            )
            continue

        t = rec.get("ticket") or {}
        if not isinstance(t, dict):
            t = {}
        agent_url = _resolve_zendesk_agent_ticket_url(ticket_id, t, fallback_subdomain=zendesk_fb)
        ticket_header = _ticket_header_line_html(ticket_id, agent_url)
        subject = (t.get("subject") or "").strip() or "(no subject)"
        description = (t.get("description") or "").strip() or "(empty)"

        not_answered = (
            ans.get("answered") is False
            or ans.get("answer_status") == "not_answered"
            or ans.get("selected") is False
        )
        if not_answered:
            confidences_seen.add(conf_norm)

            meta_block_na = ""
            if not no_metadata:
                conf = ans.get("confidence")
                src = ans.get("source")
                model = ans.get("model")
                conf_s = html.escape(str(conf)) if conf is not None else "—"
                src_s = html.escape(str(src)) if src is not None else "—"
                model_s = html.escape(str(model)) if model is not None else "—"
                conf_kind = str(conf).lower() if isinstance(conf, str) else "neutral"
                src_kind = str(src).lower() if isinstance(src, str) else "neutral"
                reasoning_block = _reasoning_details_html(
                    ans.get("reasoning"),
                    ans.get("comments_summary"),
                )
                meta_block_na = f"""
    <div class="mt-2 flex flex-wrap items-center gap-2">
      <span class="{_badge_class('not_answered')}">answer: not answered</span>
      <span class="{_badge_class(conf_kind)}">confidence: {conf_s}</span>
      <span class="{_badge_class(src_kind)}">source: {src_s}</span>
      <span class="{_badge_class('neutral')}">model: {model_s}</span>
    </div>{reasoning_block}"""

            subj_esc = html.escape(subject)
            desc_esc = html.escape(description)
            ticket_summary_html = _ticket_summary_under_description_html(ans.get("ticket_summary"))
            reason_plain = (ans.get("reasoning") or "").strip()
            reason_esc = html.escape(reason_plain) if reason_plain else "(no reasoning recorded)"
            comments_na = rec.get("comments") or []
            if not isinstance(comments_na, list):
                comments_na = []
            cid_na = comment_id if isinstance(comment_id, int) else None
            body_na = _comment_body_by_id(comments_na, cid_na) if cid_na is not None else None
            if body_na is not None:
                body_esc = html.escape(body_na)
                na_body = f"""
        <p class="text-sm leading-relaxed text-slate-800">No agent comment qualifies as gold-standard training text.</p>
        <p class="mt-3 text-xs font-semibold uppercase tracking-wide text-sky-800">Best-effort pick (not gold)</p>
        <div class="mt-2 max-h-[28rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{body_esc}</div>
        <p class="mt-3 text-sm leading-relaxed text-slate-700 whitespace-pre-wrap">{reason_esc}</p>
        <p class="mt-4 text-xs text-slate-500">Valid outcome: exclude this ticket from gold-reply finetuning or treat it with a separate training strategy.</p>"""
            else:
                na_body = f"""
        <p class="text-sm leading-relaxed text-slate-800">No agent comment was selected as gold-standard training text.</p>
        <p class="mt-3 text-sm leading-relaxed text-slate-700 whitespace-pre-wrap">{reason_esc}</p>
        <p class="mt-4 text-xs text-slate-500">Valid outcome: exclude this ticket from gold-reply finetuning or treat it with a separate training strategy.</p>"""

            ck = _confidence_sort_key(conf_norm)
            conf_attr = html.escape(conf_norm, quote=True)
            conv_col = _conversation_column_html(
                rec,
                comment_id if isinstance(comment_id, int) else None,
                not_answered=True,
            )
            rows_out.append(
                {
                    "html": f"""
  <article data-row-type="answer" data-confidence="{conf_attr}" data-answer-source="{src_attr}" data-single-agent-only="{single_agent_attr}" data-ticket-id="{ticket_id}" data-original-index="{orig_idx}" class="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
    <header class="border-b border-gray-100 bg-gradient-to-r from-slate-50 to-white px-5 py-4">
      {ticket_header}
      <h2 class="mt-1 line-clamp-3 text-lg font-semibold text-slate-900">{subj_esc}</h2>
      {meta_block_na}
    </header>
    <div class="grid grid-cols-1 gap-0 md:grid-cols-3 md:divide-x md:divide-gray-100">
      <section class="p-5">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Description</h3>
        <div class="max-h-[32rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{desc_esc}</div>
{ticket_summary_html}
      </section>
      <section class="p-5 md:bg-slate-50/50">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Selected agent reply</h3>
        <div class="max-h-[32rem] overflow-y-auto text-sm">{na_body}</div>
      </section>
{conv_col}
    </div>
  </article>""",
                    "success": True,
                    "orig": orig_idx,
                    "tid": ticket_id,
                    "ck": ck,
                }
            )
            continue

        if not isinstance(comment_id, int):
            rows_out.append(
                {
                    "html": _error_card(
                        _error_card_title_ticket(ticket_id, agent_url),
                        "comment_id is missing or not an integer.",
                        ans,
                        original_index=orig_idx,
                    ),
                    "success": False,
                    "orig": orig_idx,
                    "tid": ticket_id,
                }
            )
            continue

        comments = rec.get("comments") or []
        if not isinstance(comments, list):
            comments = []
        body = _comment_body_by_id(comments, comment_id)
        if body is None:
            rows_out.append(
                {
                    "html": _error_card(
                        _error_card_title_ticket(ticket_id, agent_url),
                        f"No comment with id {comment_id} on this ticket record.",
                        ans,
                        original_index=orig_idx,
                    ),
                    "success": False,
                    "orig": orig_idx,
                    "tid": ticket_id,
                }
            )
            continue

        confidences_seen.add(conf_norm)

        meta_block = ""
        if not no_metadata:
            conf = ans.get("confidence")
            src = ans.get("source")
            model = ans.get("model")

            conf_s = html.escape(str(conf)) if conf is not None else "—"
            src_s = html.escape(str(src)) if src is not None else "—"
            model_s = html.escape(str(model)) if model is not None else "—"

            conf_kind = str(conf).lower() if isinstance(conf, str) else "neutral"
            src_kind = str(src).lower() if isinstance(src, str) else "neutral"

            reasoning_block = _reasoning_details_html(
                ans.get("reasoning"),
                ans.get("comments_summary"),
            )

            meta_block = f"""
    <div class="mt-2 flex flex-wrap items-center gap-2">
      <span class="{_badge_class(conf_kind)}">confidence: {conf_s}</span>
      <span class="{_badge_class(src_kind)}">source: {src_s}</span>
      <span class="{_badge_class('neutral')}">model: {model_s}</span>
    </div>{reasoning_block}"""

        subj_esc = html.escape(subject)
        desc_esc = html.escape(description)
        ticket_summary_html = _ticket_summary_under_description_html(ans.get("ticket_summary"))
        body_esc = html.escape(body)

        ck = _confidence_sort_key(conf_norm)
        conf_attr = html.escape(conf_norm, quote=True)
        conv_col = _conversation_column_html(rec, comment_id)

        rows_out.append(
            {
                "html": f"""
  <article data-row-type="answer" data-confidence="{conf_attr}" data-answer-source="{src_attr}" data-single-agent-only="{single_agent_attr}" data-ticket-id="{ticket_id}" data-original-index="{orig_idx}" class="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
    <header class="border-b border-gray-100 bg-gradient-to-r from-slate-50 to-white px-5 py-4">
      {ticket_header}
      <h2 class="mt-1 line-clamp-3 text-lg font-semibold text-slate-900">{subj_esc}</h2>
      {meta_block}
    </header>
    <div class="grid grid-cols-1 gap-0 md:grid-cols-3 md:divide-x md:divide-gray-100">
      <section class="p-5">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Description</h3>
        <div class="max-h-[32rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{desc_esc}</div>
{ticket_summary_html}
      </section>
      <section class="p-5 md:bg-slate-50/50">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Selected agent reply</h3>
        <div class="max-h-[32rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{body_esc}</div>
      </section>
{conv_col}
    </div>
  </article>""",
                "success": True,
                "orig": orig_idx,
                "tid": ticket_id,
                "ck": ck,
            }
        )

    successes = [r for r in rows_out if r["success"]]
    errors = [r for r in rows_out if not r["success"]]
    successes.sort(key=lambda r: (r["ck"][0], r["ck"][1], r["tid"], r["orig"]))
    errors.sort(key=lambda r: (r["orig"], r["tid"]))
    ordered = successes + errors
    cards_html = [r["html"] for r in ordered]

    count = len(rows_out)
    inner = "\n".join(cards_html)

    if date_bounds is not None:
        header_rest = format_date_window_header(date_bounds)
        if last_label is not None:
            line = f"Last {last_label} · {header_rest} (from answers.jsonl, ticket.created_at)"
        else:
            line = header_rest
        df_h = html.escape(line)
        date_filter_html = f"""      <p class="mt-1 flex flex-wrap items-baseline gap-x-2 gap-y-1 text-sm leading-relaxed">
        <span class="shrink-0 text-xs font-semibold uppercase tracking-wide text-slate-500">Date filter</span>
        <span class="min-w-0 text-slate-800">{df_h}</span>
      </p>"""
    else:
        date_filter_html = """      <p class="mt-1 text-sm text-slate-600">Date filter · none</p>"""

    conf_list = sorted(confidences_seen, key=lambda c: (_confidence_sort_key(c), c))

    filter_checks = []
    for c in conf_list:
        cid = html.escape(c, quote=True)
        label = html.escape(c)
        filter_checks.append(
            f"""<label class="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2 py-1 text-xs text-slate-700 shadow-sm">
  <input type="checkbox" data-viz-filter-confidence="1" value="{cid}" checked class="rounded border-slate-300" />
  <span>{label}</span>
</label>"""
        )
    filters_html = " ".join(filter_checks) if filter_checks else "<span class='text-xs text-slate-500'>No confidence labels</span>"

    toolbar = f"""
    <div class="mb-6 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div class="flex flex-col gap-4 sm:flex-row sm:flex-wrap sm:items-end sm:justify-between">
        <div class="flex flex-col gap-1">
          <label for="report-viz-sort" class="text-xs font-semibold uppercase tracking-wide text-slate-500">Sort</label>
          <select id="report-viz-sort" class="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm">
            <option value="conf-high" selected>Confidence (high first)</option>
            <option value="conf-low">Confidence (low first)</option>
            <option value="ticket-asc">Ticket ID (ascending)</option>
            <option value="ticket-desc">Ticket ID (descending)</option>
            <option value="original">Original file order</option>
          </select>
        </div>
        <div class="flex min-w-0 flex-1 flex-col gap-2">
          <span class="text-xs font-semibold uppercase tracking-wide text-slate-500">Show confidence</span>
          <div class="flex flex-wrap gap-2">{filters_html}</div>
        </div>
        <div class="flex flex-col gap-2">
          <span class="text-xs font-semibold uppercase tracking-wide text-slate-500">Thread</span>
          <label class="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2 py-1 text-xs text-slate-700 shadow-sm">
            <input type="checkbox" id="report-viz-show-single-agent-only" class="rounded border-slate-300" />
            <span>Show tickets with only one agent comment</span>
          </label>
        </div>
      </div>
    </div>"""

    script_block = _report_script()

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(exp_name)} — experiment report</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="min-h-screen bg-slate-100 text-slate-900 antialiased">
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <header class="mb-10">
      <p class="text-sm font-medium text-slate-500">Answer selection experiment</p>
      <h1 class="mt-1 text-3xl font-bold tracking-tight text-slate-900">{html.escape(exp_name)}</h1>
      <p class="mt-2 text-sm text-slate-600">{count} ticket(s) · NDJSON: <code class="rounded bg-slate-200/80 px-1.5 py-0.5 text-xs">{html.escape(str(ndjson_path))}</code></p>
{date_filter_html}
    </header>
{toolbar}
    <div id="report-cards" class="flex flex-col gap-8">
{inner}
    </div>
  </div>
{script_block}
</body>
</html>
"""
    out.write_text(doc, encoding="utf-8")
    print(f"visualize-experiment: wrote {out}")
    return 0
