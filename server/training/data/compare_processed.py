"""Compare two processed datasets (answers.jsonl) and render an HTML diff report."""

from __future__ import annotations

import html
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class _AnswerLite:
    ticket_id: int
    answered: bool
    comment_idx: int | None
    comment_id: int | None
    confidence: str
    source: str
    model: str
    reasoning: str


def _pct(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return (numerator / denominator) * 100.0


def _load_answers_by_ticket(path: Path) -> dict[int, _AnswerLite]:
    out: dict[int, _AnswerLite] = {}
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            s = raw.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
            except json.JSONDecodeError as e:
                raise SystemExit(f"compare-processed: {path} line {line_no}: bad JSON: {e}") from e
            tid = obj.get("ticket_id")
            if not isinstance(tid, int):
                continue
            answered = bool(obj.get("answered"))
            cidx_raw = obj.get("comment_idx")
            cidx = cidx_raw if isinstance(cidx_raw, int) else None
            cid_raw = obj.get("comment_id")
            cid = cid_raw if isinstance(cid_raw, int) else None
            conf = obj.get("confidence")
            src = obj.get("source")
            model = obj.get("model")
            reason = obj.get("reasoning")
            out[tid] = _AnswerLite(
                ticket_id=tid,
                answered=answered,
                comment_idx=cidx,
                comment_id=cid,
                confidence=str(conf).strip() if conf is not None else "",
                source=str(src).strip() if src is not None else "",
                model=str(model).strip() if model is not None else "",
                reasoning=str(reason).strip() if reason is not None else "",
            )
    return out


def _compute_metrics(
    left: dict[int, _AnswerLite],
    right: dict[int, _AnswerLite],
) -> dict[str, Any]:
    l_ids = set(left.keys())
    r_ids = set(right.keys())
    common_ids = sorted(l_ids & r_ids)
    left_only = sorted(l_ids - r_ids)
    right_only = sorted(r_ids - l_ids)

    ff = 0
    ft = 0
    tf = 0
    tt = 0
    cidx_same = 0
    cidx_diff = 0
    cidx_same_both_answered = 0
    both_answered = 0
    same_answer_diff_comment_idx = 0

    changed_rows: list[dict[str, Any]] = []
    for tid in common_ids:
        la = left[tid]
        ra = right[tid]
        if la.answered is False and ra.answered is False:
            ff += 1
        elif la.answered is False and ra.answered is True:
            ft += 1
        elif la.answered is True and ra.answered is False:
            tf += 1
        else:
            tt += 1

        c_same = la.comment_idx == ra.comment_idx
        if c_same:
            cidx_same += 1
        else:
            cidx_diff += 1

        if la.answered and ra.answered:
            both_answered += 1
            if c_same:
                cidx_same_both_answered += 1

        if la.answered == ra.answered and not c_same:
            same_answer_diff_comment_idx += 1

        if (la.answered != ra.answered) or (not c_same):
            changed_rows.append(
                {
                    "ticket_id": tid,
                    "left_answered": la.answered,
                    "right_answered": ra.answered,
                    "left_comment_idx": la.comment_idx,
                    "right_comment_idx": ra.comment_idx,
                    "left_comment_id": la.comment_id,
                    "right_comment_id": ra.comment_id,
                    "answered_changed": la.answered != ra.answered,
                    "comment_idx_changed": not c_same,
                    "left_confidence": la.confidence,
                    "right_confidence": ra.confidence,
                    "left_source": la.source,
                    "right_source": ra.source,
                    "left_model": la.model,
                    "right_model": ra.model,
                    "left_reasoning": la.reasoning,
                    "right_reasoning": ra.reasoning,
                }
            )

    n_common = len(common_ids)
    left_answered = sum(1 for tid in common_ids if left[tid].answered)
    right_answered = sum(1 for tid in common_ids if right[tid].answered)
    answer_agree = ff + tt
    cidx_agree_both = cidx_same_both_answered

    changed_rows.sort(key=lambda r: r["ticket_id"])
    return {
        "coverage": {
            "left_total": len(left),
            "right_total": len(right),
            "shared": n_common,
            "left_only": len(left_only),
            "right_only": len(right_only),
            "left_only_ids": left_only,
            "right_only_ids": right_only,
        },
        "answered": {
            "left_true_shared": left_answered,
            "left_false_shared": n_common - left_answered,
            "right_true_shared": right_answered,
            "right_false_shared": n_common - right_answered,
            "left_true_ratio_shared": _pct(left_answered, n_common),
            "right_true_ratio_shared": _pct(right_answered, n_common),
            "left_false_ratio_shared": _pct(n_common - left_answered, n_common),
            "right_false_ratio_shared": _pct(n_common - right_answered, n_common),
            "ff": ff,
            "ft": ft,
            "tf": tf,
            "tt": tt,
            "agreement_count": answer_agree,
            "agreement_ratio": _pct(answer_agree, n_common),
            "disagreement_count": ft + tf,
            "disagreement_ratio": _pct(ft + tf, n_common),
        },
        "comment_idx": {
            "agreement_count": cidx_same,
            "agreement_ratio": _pct(cidx_same, n_common),
            "disagreement_count": cidx_diff,
            "disagreement_ratio": _pct(cidx_diff, n_common),
            "both_answered_count": both_answered,
            "agreement_when_both_answered_count": cidx_agree_both,
            "agreement_when_both_answered_ratio": _pct(cidx_agree_both, both_answered),
            "same_answer_diff_comment_idx_count": same_answer_diff_comment_idx,
            "same_answer_diff_comment_idx_ratio": _pct(same_answer_diff_comment_idx, n_common),
        },
        "changed_rows": changed_rows,
    }


def _kpi_card(title: str, value: str, subtitle: str) -> str:
    return f"""
      <article class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wide text-slate-500">{html.escape(title)}</p>
        <p class="mt-2 text-2xl font-semibold text-slate-900">{html.escape(value)}</p>
        <p class="mt-1 text-sm text-slate-600">{html.escape(subtitle)}</p>
      </article>"""


def _bool_label(v: bool) -> str:
    return "true" if v else "false"


def _render_report_html(
    *,
    left_label: str,
    right_label: str,
    left_dir: Path,
    right_dir: Path,
    out_path: Path,
    metrics: dict[str, Any],
) -> str:
    cov = metrics["coverage"]
    ans = metrics["answered"]
    cidx = metrics["comment_idx"]
    changed_rows: list[dict[str, Any]] = metrics["changed_rows"]

    cards = "\n".join(
        [
            _kpi_card("Shared ticket IDs", str(cov["shared"]), "Compared on overlap only"),
            _kpi_card("Answer agreement", f'{ans["agreement_count"]} ({ans["agreement_ratio"]:.2f}%)', "answered true/false match"),
            _kpi_card(
                "comment_idx agreement",
                f'{cidx["agreement_count"]} ({cidx["agreement_ratio"]:.2f}%)',
                "Same chosen comment index",
            ),
            _kpi_card(
                "Changed tickets",
                str(len(changed_rows)),
                "answered flip and/or comment_idx change",
            ),
        ]
    )

    changed_table_rows = []
    for row in changed_rows:
        changed_table_rows.append(
            f"""
          <tr data-answered-changed="{str(row['answered_changed']).lower()}" data-comment-changed="{str(row['comment_idx_changed']).lower()}">
            <td class="px-3 py-2 text-right font-mono text-xs text-slate-700">{row['ticket_id']}</td>
            <td class="px-3 py-2 text-center">{_bool_label(row['left_answered'])}</td>
            <td class="px-3 py-2 text-center">{_bool_label(row['right_answered'])}</td>
            <td class="px-3 py-2 text-center">{html.escape(str(row['left_comment_idx']))}</td>
            <td class="px-3 py-2 text-center">{html.escape(str(row['right_comment_idx']))}</td>
            <td class="px-3 py-2 text-center">{'yes' if row['answered_changed'] else 'no'}</td>
            <td class="px-3 py-2 text-center">{'yes' if row['comment_idx_changed'] else 'no'}</td>
          </tr>"""
        )
    rows_html = "\n".join(changed_table_rows) if changed_table_rows else """
          <tr><td colspan="7" class="px-3 py-6 text-center text-slate-500">No changed shared tickets.</td></tr>"""

    left_only_preview = ", ".join(str(x) for x in cov["left_only_ids"][:25])
    right_only_preview = ", ".join(str(x) for x in cov["right_only_ids"][:25])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>compare-processed report</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="min-h-screen bg-slate-100 text-slate-900 antialiased">
  <main class="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
    <header class="mb-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <p class="text-sm font-medium text-slate-600">Stage 4 compare-processed report</p>
      <h1 class="mt-1 text-2xl font-bold tracking-tight text-slate-900">{html.escape(left_label)} vs {html.escape(right_label)}</h1>
      <p class="mt-2 text-sm text-slate-600">
        Left: <code class="rounded bg-slate-100 px-1.5 py-0.5 text-xs">{html.escape(str(left_dir))}</code><br />
        Right: <code class="rounded bg-slate-100 px-1.5 py-0.5 text-xs">{html.escape(str(right_dir))}</code><br />
        Output: <code class="rounded bg-slate-100 px-1.5 py-0.5 text-xs">{html.escape(str(out_path))}</code>
      </p>
    </header>

    <section class="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
{cards}
    </section>

    <section class="mb-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">Coverage</h2>
      <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div class="rounded-lg bg-slate-50 p-3"><p class="text-xs uppercase text-slate-500">Left total</p><p class="text-lg font-semibold">{cov['left_total']}</p></div>
        <div class="rounded-lg bg-slate-50 p-3"><p class="text-xs uppercase text-slate-500">Right total</p><p class="text-lg font-semibold">{cov['right_total']}</p></div>
        <div class="rounded-lg bg-slate-50 p-3"><p class="text-xs uppercase text-slate-500">Shared</p><p class="text-lg font-semibold">{cov['shared']}</p></div>
      </div>
      <p class="mt-4 text-sm text-slate-700">
        Left-only: {cov['left_only']} {f"(sample: {left_only_preview})" if left_only_preview else ""}<br />
        Right-only: {cov['right_only']} {f"(sample: {right_only_preview})" if right_only_preview else ""}
      </p>
    </section>

    <section class="mb-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">answered true/false (shared IDs)</h2>
      <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div class="rounded-lg bg-slate-50 p-3">
          <p class="text-xs uppercase text-slate-500">{html.escape(left_label)}</p>
          <p class="mt-1 text-sm">true: {ans['left_true_shared']} ({ans['left_true_ratio_shared']:.2f}%)</p>
          <p class="text-sm">false: {ans['left_false_shared']} ({ans['left_false_ratio_shared']:.2f}%)</p>
        </div>
        <div class="rounded-lg bg-slate-50 p-3">
          <p class="text-xs uppercase text-slate-500">{html.escape(right_label)}</p>
          <p class="mt-1 text-sm">true: {ans['right_true_shared']} ({ans['right_true_ratio_shared']:.2f}%)</p>
          <p class="text-sm">false: {ans['right_false_shared']} ({ans['right_false_ratio_shared']:.2f}%)</p>
        </div>
      </div>
      <p class="mt-4 text-sm text-slate-700">
        Confusion counts (left,right): (false,false)={ans['ff']}, (false,true)={ans['ft']}, (true,false)={ans['tf']}, (true,true)={ans['tt']}<br />
        Agreement: {ans['agreement_count']} ({ans['agreement_ratio']:.2f}%) · Disagreement: {ans['disagreement_count']} ({ans['disagreement_ratio']:.2f}%)
      </p>
    </section>

    <section class="mb-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">comment_idx comparison (shared IDs)</h2>
      <p class="mt-3 text-sm text-slate-700">
        Agreement: {cidx['agreement_count']} ({cidx['agreement_ratio']:.2f}%)<br />
        Disagreement: {cidx['disagreement_count']} ({cidx['disagreement_ratio']:.2f}%)<br />
        Agreement when both answered=true: {cidx['agreement_when_both_answered_count']}/{cidx['both_answered_count']} ({cidx['agreement_when_both_answered_ratio']:.2f}%)<br />
        Same answered value but different comment_idx: {cidx['same_answer_diff_comment_idx_count']} ({cidx['same_answer_diff_comment_idx_ratio']:.2f}%)
      </p>
    </section>

    <section class="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <h2 class="text-lg font-semibold text-slate-900">Changed tickets (shared IDs)</h2>
        <div class="flex items-center gap-3 text-sm">
          <label class="inline-flex items-center gap-1"><input id="show-answered" type="checkbox" checked /> answered changed</label>
          <label class="inline-flex items-center gap-1"><input id="show-comment" type="checkbox" checked /> comment_idx changed</label>
        </div>
      </div>
      <div class="mt-4 overflow-x-auto">
        <table class="min-w-full border-collapse text-sm">
          <thead>
            <tr class="border-b border-slate-200 text-slate-700">
              <th class="px-3 py-2 text-right">ticket_id</th>
              <th class="px-3 py-2 text-center">{html.escape(left_label)} answered</th>
              <th class="px-3 py-2 text-center">{html.escape(right_label)} answered</th>
              <th class="px-3 py-2 text-center">{html.escape(left_label)} idx</th>
              <th class="px-3 py-2 text-center">{html.escape(right_label)} idx</th>
              <th class="px-3 py-2 text-center">answered changed</th>
              <th class="px-3 py-2 text-center">comment_idx changed</th>
            </tr>
          </thead>
          <tbody id="rows">
{rows_html}
          </tbody>
        </table>
      </div>
    </section>
  </main>
  <script>
    (function () {{
      const showAnswered = document.getElementById("show-answered");
      const showComment = document.getElementById("show-comment");
      const rows = Array.from(document.querySelectorAll("#rows tr[data-answered-changed]"));
      function apply() {{
        const a = showAnswered.checked;
        const c = showComment.checked;
        for (const row of rows) {{
          const ac = row.dataset.answeredChanged === "true";
          const cc = row.dataset.commentChanged === "true";
          const visible = (a && ac) || (c && cc);
          row.classList.toggle("hidden", !visible);
        }}
      }}
      showAnswered.addEventListener("change", apply);
      showComment.addEventListener("change", apply);
      apply();
    }})();
  </script>
</body>
</html>
"""


def run_compare_processed(
    *,
    left_dir: Path,
    right_dir: Path,
    left_label: str | None,
    right_label: str | None,
    out_path: Path | None,
) -> int:
    left_dir = left_dir.resolve()
    right_dir = right_dir.resolve()
    left_answers = left_dir / "answers.jsonl"
    right_answers = right_dir / "answers.jsonl"
    if not left_answers.is_file():
        print(f"compare-processed: answers not found: {left_answers}", file=sys.stderr)
        return 1
    if not right_answers.is_file():
        print(f"compare-processed: answers not found: {right_answers}", file=sys.stderr)
        return 1

    left_name = left_label.strip() if isinstance(left_label, str) and left_label.strip() else left_dir.name
    right_name = right_label.strip() if isinstance(right_label, str) and right_label.strip() else right_dir.name

    left = _load_answers_by_ticket(left_answers)
    right = _load_answers_by_ticket(right_answers)
    metrics = _compute_metrics(left, right)

    out = out_path.resolve() if out_path is not None else (left_dir / f"compare_{right_name}.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = _render_report_html(
        left_label=left_name,
        right_label=right_name,
        left_dir=left_dir,
        right_dir=right_dir,
        out_path=out,
        metrics=metrics,
    )
    out.write_text(doc, encoding="utf-8")
    print(f"compare-processed: wrote {out}")
    return 0
