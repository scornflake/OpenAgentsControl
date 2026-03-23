"""Generate a static HTML report for a stage-4 answer-selection experiment (answers.jsonl + tickets NDJSON)."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Any

import yaml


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


def _comment_body_by_id(comments: list[dict[str, Any]], comment_id: int) -> str | None:
    for c in comments:
        cid = c.get("id")
        if cid == comment_id:
            return (c.get("body") or "").strip()
    return None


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
    return f"{base} bg-gray-100 text-gray-800"


def run_visualize_experiment(
    *,
    experiment_dir: Path,
    out_path: Path | None,
    tickets_path: Path | None,
    no_metadata: bool = False,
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

    out = out_path if out_path is not None else experiment_dir / "report.html"
    out.parent.mkdir(parents=True, exist_ok=True)

    exp_name = experiment_dir.name
    cards_html: list[str] = []

    for ans in answers:
        ticket_id = ans.get("ticket_id")
        comment_id = ans.get("comment_id")
        if not isinstance(ticket_id, int):
            cards_html.append(_error_card("Invalid answer row", "ticket_id is missing or not an integer.", ans))
            continue
        if not isinstance(comment_id, int):
            cards_html.append(_error_card(f"Ticket {ticket_id}", "comment_id is missing or not an integer.", ans))
            continue

        rec = ticket_index.get(ticket_id)
        if rec is None:
            cards_html.append(
                _error_card(
                    f"Ticket {ticket_id}",
                    "No matching ticket in the NDJSON (export may be out of date).",
                    ans,
                )
            )
            continue

        t = rec.get("ticket") or {}
        subject = (t.get("subject") or "").strip() or "(no subject)"
        description = (t.get("description") or "").strip() or "(empty)"

        comments = rec.get("comments") or []
        if not isinstance(comments, list):
            comments = []
        body = _comment_body_by_id(comments, comment_id)
        if body is None:
            cards_html.append(
                _error_card(
                    f"Ticket {ticket_id}",
                    f"No comment with id {comment_id} on this ticket record.",
                    ans,
                )
            )
            continue

        meta_block = ""
        if not no_metadata:
            conf = ans.get("confidence")
            src = ans.get("source")
            model = ans.get("model")
            reasoning = ans.get("reasoning")

            conf_s = html.escape(str(conf)) if conf is not None else "—"
            src_s = html.escape(str(src)) if src is not None else "—"
            model_s = html.escape(str(model)) if model is not None else "—"

            conf_kind = str(conf).lower() if isinstance(conf, str) else "neutral"
            src_kind = str(src).lower() if isinstance(src, str) else "neutral"

            reasoning_block = ""
            if reasoning is not None and str(reasoning).strip():
                r_esc = html.escape(str(reasoning).strip())
                reasoning_block = f"""
      <details class="mt-3 rounded-lg border border-gray-200 bg-gray-50/80 p-3 text-sm text-gray-700">
        <summary class="cursor-pointer font-medium text-gray-900">Reasoning</summary>
        <p class="mt-2 whitespace-pre-wrap">{r_esc}</p>
      </details>"""

            meta_block = f"""
    <div class="mt-2 flex flex-wrap items-center gap-2">
      <span class="{_badge_class(conf_kind)}">confidence: {conf_s}</span>
      <span class="{_badge_class(src_kind)}">source: {src_s}</span>
      <span class="{_badge_class('neutral')}">model: {model_s}</span>
    </div>{reasoning_block}"""

        subj_esc = html.escape(subject)
        desc_esc = html.escape(description)
        body_esc = html.escape(body)

        cards_html.append(f"""
  <article class="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
    <header class="border-b border-gray-100 bg-gradient-to-r from-slate-50 to-white px-5 py-4">
      <p class="text-xs font-semibold uppercase tracking-wide text-slate-500">Ticket #{ticket_id}</p>
      <h2 class="mt-1 line-clamp-3 text-lg font-semibold text-slate-900">{subj_esc}</h2>
      {meta_block}
    </header>
    <div class="grid grid-cols-1 gap-0 md:grid-cols-2 md:divide-x md:divide-gray-100">
      <section class="p-5">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Description</h3>
        <div class="max-h-[32rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{desc_esc}</div>
      </section>
      <section class="p-5 md:bg-slate-50/50">
        <h3 class="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Selected agent reply</h3>
        <div class="max-h-[32rem] overflow-y-auto whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{body_esc}</div>
      </section>
    </div>
  </article>""")

    count = len(answers)
    inner = "\n".join(cards_html)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(exp_name)} — experiment report</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="min-h-screen bg-slate-100 text-slate-900 antialiased">
  <div class="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
    <header class="mb-10">
      <p class="text-sm font-medium text-slate-500">Answer selection experiment</p>
      <h1 class="mt-1 text-3xl font-bold tracking-tight text-slate-900">{html.escape(exp_name)}</h1>
      <p class="mt-2 text-sm text-slate-600">{count} ticket(s) · NDJSON: <code class="rounded bg-slate-200/80 px-1.5 py-0.5 text-xs">{html.escape(str(ndjson_path))}</code></p>
    </header>
    <div class="flex flex-col gap-8">
{inner}
    </div>
  </div>
</body>
</html>
"""
    out.write_text(doc, encoding="utf-8")
    print(f"visualize-experiment: wrote {out}")
    return 0


def _error_card(title: str, message: str, ans: dict[str, Any]) -> str:
    title_e = html.escape(title)
    msg_e = html.escape(message)
    raw_e = html.escape(json.dumps(ans, ensure_ascii=False, indent=2))
    return f"""
  <article class="overflow-hidden rounded-xl border border-amber-200 bg-amber-50 shadow-sm">
    <header class="border-b border-amber-100 px-5 py-4">
      <p class="text-sm font-semibold text-amber-900">{title_e}</p>
      <p class="mt-1 text-sm text-amber-800">{msg_e}</p>
    </header>
    <pre class="max-h-48 overflow-auto p-4 text-xs text-amber-900/90">{raw_e}</pre>
  </article>"""
