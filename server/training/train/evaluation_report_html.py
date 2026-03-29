"""HTML reports for Stage 10 evaluation runs and A/B comparisons."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _fmt_pct(v: float | None) -> str:
    if v is None:
        return "n/a"
    return f"{100.0 * v:.2f}%"


def _rougel_label(score: float) -> str:
    if score >= 0.50:
        return "high overlap"
    if score >= 0.30:
        return "moderate overlap"
    if score >= 0.15:
        return "low overlap"
    return "minimal overlap"


def _bertscore_label(score: float) -> str:
    if score >= 0.90:
        return "excellent"
    if score >= 0.85:
        return "good"
    if score >= 0.80:
        return "fair"
    return "low"


def _overall_summary_banner(overall_counts: dict[str, int]) -> str:
    total = int(overall_counts.get("total", 0))
    if total == 0:
        return ""
    a = int(overall_counts.get("A", 0))
    b = int(overall_counts.get("B", 0))
    t = int(overall_counts.get("TIE", 0))
    model_pct = round(100.0 * (b + t) / total)
    gold_pct = round(100.0 * a / total)
    tie_pct = round(100.0 * t / total)

    if b > a:
        verdict = "better than"
        verdict_class = "text-green-800 bg-green-50 border-green-200"
    elif a > b:
        verdict = "worse than"
        verdict_class = "text-red-800 bg-red-50 border-red-200"
    else:
        verdict = "about the same as"
        verdict_class = "text-slate-800 bg-slate-100 border-slate-300"

    summary = (
        f"The trained model wrote a <strong>better reply than the reference answer in "
        f"{round(100.0 * b / total)}% of cases</strong>, "
        f"matched it in {tie_pct}%, "
        f"and was worse in {gold_pct}% "
        f"({total} total examples)."
    )
    return f"""
<section class="mb-8">
  <div class="border rounded-lg px-5 py-4 {verdict_class}">
    <p class="text-sm font-medium mb-1">Overall result</p>
    <p class="text-base">{summary}</p>
    <p class="text-xs mt-2 opacity-70">
      A = judge preferred the reference (human) answer &nbsp;|&nbsp;
      B = judge preferred the model answer &nbsp;|&nbsp;
      TIE = equally good
    </p>
  </div>
</section>
"""


def _compute_composite_score(
    overall_counts: dict[str, int],
    dataset_rows: list[dict[str, Any]],
) -> tuple[int, str]:
    """Return (score_0_to_100, color_class) from judge + ROUGE-L + BERTScore.

    Formula (weights: judge 50%, BERTScore 35%, ROUGE-L 15%):
      judge_score  = (B + 0.5 * TIE) / total
      composite    = judge_score * 0.50 + bertscore_f1 * 0.35 + rougeL * 0.15
    Ties count as half-credit (a tie means the model is as good as the human answer).
    If BERTScore is unavailable, falls back to: judge * 0.65 + ROUGE-L * 0.35.
    """
    total = int(overall_counts.get("total", 0))
    if total == 0:
        return 0, "text-slate-600 bg-slate-100"

    b = int(overall_counts.get("B", 0))
    t = int(overall_counts.get("TIE", 0))
    judge_score = (b + 0.5 * t) / total

    # Weighted mean of per-dataset ROUGE-L and BERTScore F1.
    total_rows = sum(int(d.get("rows", 0)) for d in dataset_rows)
    rouge_l_sum = 0.0
    bs_f1_sum = 0.0
    bs_available = True
    for d in dataset_rows:
        w = int(d.get("rows", 0))
        rouge = d.get("rouge") if isinstance(d.get("rouge"), dict) else {}
        bs = d.get("bertscore") if isinstance(d.get("bertscore"), dict) else {}
        rouge_l_sum += float(rouge.get("rougeL", 0.0)) * w
        if "error" in bs or not bs:
            bs_available = False
        else:
            bs_f1_sum += float(bs.get("f1", 0.0)) * w

    rouge_l_mean = (rouge_l_sum / total_rows) if total_rows else 0.0
    bs_f1_mean = (bs_f1_sum / total_rows) if (total_rows and bs_available) else 0.0

    if bs_available:
        composite = judge_score * 0.50 + bs_f1_mean * 0.35 + rouge_l_mean * 0.15
    else:
        composite = judge_score * 0.65 + rouge_l_mean * 0.35

    score = round(composite * 100)

    if score >= 70:
        color = "text-green-800 bg-green-100 border-green-300"
    elif score >= 50:
        color = "text-amber-800 bg-amber-100 border-amber-300"
    else:
        color = "text-red-800 bg-red-100 border-red-300"

    return score, color


def _experiment_card(manifest: dict[str, Any]) -> str:
    """Compact training parameter card for the top-right of the report header."""
    tc = manifest.get("training_config")
    if not isinstance(tc, dict):
        return ""

    def _row(label: str, value: Any) -> str:
        if value is None or value == "":
            return ""
        return (
            f"<tr><td class='pr-3 py-0.5 text-slate-500 whitespace-nowrap'>{html.escape(label)}</td>"
            f"<td class='py-0.5 font-medium break-all'>{html.escape(str(value))}</td></tr>"
        )

    base_model = tc.get("base_model", "")
    approach = tc.get("approach", "")
    dataset = str(tc.get("dataset_dir", "")).split("/")[-1]
    max_seq = tc.get("max_seq", "")
    batch = tc.get("batch", "")
    grad_accum = tc.get("grad_accum", "")
    epochs = tc.get("epochs", "")
    rank = tc.get("rank", "")
    base_load = tc.get("base_load", "")

    batch_str = f"{batch} × {grad_accum} (effective {int(batch) * int(grad_accum)})" if batch and grad_accum else str(batch or "")

    rows_html = "".join(filter(None, [
        _row("Experiment", manifest.get("experiment", "")),
        _row("Model", base_model),
        _row("Approach", approach),
        _row("Dataset", dataset),
        _row("max_seq", max_seq),
        _row("batch × accum", batch_str),
        _row("epochs", epochs),
        _row("LoRA rank", rank),
        _row("base_load", base_load),
    ]))

    if not rows_html:
        return ""

    return f"""
<div class="bg-white border border-slate-200 rounded-lg p-4 text-sm min-w-56">
  <p class="text-xs font-semibold text-slate-500 uppercase tracking-wide mb-2">Training parameters</p>
  <table class="text-xs w-full"><tbody>
    {rows_html}
  </tbody></table>
</div>
"""


def _rows_from_counts(counts: dict[str, int]) -> str:
    total = int(counts.get("total", 0))
    a = int(counts.get("A", 0))
    b = int(counts.get("B", 0))
    t = int(counts.get("TIE", 0))
    wr_b = (b / total) if total else None
    wr_a = (a / total) if total else None
    tie = (t / total) if total else None
    return (
        f"<tr><td class='px-3 py-2 font-medium'>Total</td><td class='px-3 py-2'>{total}</td></tr>"
        f"<tr><td class='px-3 py-2'>A wins (gold)</td><td class='px-3 py-2'>{a} ({_fmt_pct(wr_a)})</td></tr>"
        f"<tr><td class='px-3 py-2'>B wins (model)</td><td class='px-3 py-2'>{b} ({_fmt_pct(wr_b)})</td></tr>"
        f"<tr><td class='px-3 py-2'>Ties</td><td class='px-3 py-2'>{t} ({_fmt_pct(tie)})</td></tr>"
    )


def _fmt_score(v: Any) -> str:
    if v is None:
        return "n/a"
    try:
        return f"{float(v):.4f}"
    except (TypeError, ValueError):
        return html.escape(str(v))


def _section_table(title: str, counts: dict[str, int]) -> str:
    return f"""
<section class="mb-8">
  <h2 class="text-lg font-semibold mb-2">{html.escape(title)}</h2>
  <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
    <table class="w-full text-sm">
      <tbody>
        {_rows_from_counts(counts)}
      </tbody>
    </table>
  </div>
</section>
"""


def _rouge_bertscore_section(name: str, rouge: dict[str, Any], bertscore: dict[str, Any]) -> str:
    rougel_val = rouge.get("rougeL")
    rougel_label = _rougel_label(float(rougel_val)) if isinstance(rougel_val, (int, float)) else ""
    rougel_badge = f" <span class='text-slate-500'>({html.escape(rougel_label)})</span>" if rougel_label else ""

    bs_rows: str
    if "error" in bertscore:
        bs_rows = f"<tr><td class='px-3 py-2 text-slate-500' colspan='2'>BERTScore unavailable: {html.escape(str(bertscore['error']))}</td></tr>"
    else:
        bs_f1 = bertscore.get("f1")
        bs_label = _bertscore_label(float(bs_f1)) if isinstance(bs_f1, (int, float)) else ""
        bs_badge = f" <span class='text-slate-500'>({html.escape(bs_label)})</span>" if bs_label else ""
        bs_rows = (
            f"<tr><td class='px-3 py-2 text-slate-500 text-xs' colspan='2'>"
            f"Meaning similarity to reference (0 = unrelated, 1 = identical meaning)</td></tr>"
            f"<tr><td class='px-3 py-2'>BERTScore precision</td><td class='px-3 py-2'>{_fmt_score(bertscore.get('precision'))}</td></tr>"
            f"<tr><td class='px-3 py-2'>BERTScore recall</td><td class='px-3 py-2'>{_fmt_score(bertscore.get('recall'))}</td></tr>"
            f"<tr><td class='px-3 py-2 font-medium'>BERTScore F1</td>"
            f"<td class='px-3 py-2'>{_fmt_score(bs_f1)}{bs_badge}</td></tr>"
        )
    return f"""
<section class="mb-6">
  <h3 class="text-md font-medium mb-1 text-slate-700">{html.escape(name)} — lexical &amp; semantic metrics</h3>
  <div class="bg-white border border-slate-200 rounded-lg overflow-hidden text-sm">
    <table class="w-full"><tbody>
      <tr><td class="px-3 py-2 text-slate-500 text-xs" colspan="2">
        Word overlap with reference answer (0 = no shared words, 1 = identical text)
      </td></tr>
      <tr><td class="px-3 py-2">ROUGE-1 F1</td><td class="px-3 py-2">{_fmt_score(rouge.get('rouge1'))}</td></tr>
      <tr><td class="px-3 py-2">ROUGE-2 F1</td><td class="px-3 py-2">{_fmt_score(rouge.get('rouge2'))}</td></tr>
      <tr><td class="px-3 py-2 font-medium">ROUGE-L F1</td>
          <td class="px-3 py-2">{_fmt_score(rougel_val)}{rougel_badge}</td></tr>
      {bs_rows}
    </tbody></table>
  </div>
</section>
"""


def write_evaluation_html(
    *,
    out_path: Path,
    manifest: dict[str, Any],
    metrics: dict[str, Any],
    dataset_rows: list[dict[str, Any]],
) -> None:
    # Support both schema_version 3 (judge_counts) and legacy (counts).
    top = (
        metrics.get("overall_judge_counts")
        or metrics.get("overall_counts")
        or {}
    )
    if not isinstance(top, dict):
        top = {}

    platinum_block = ""
    pm = metrics.get("platinum") if isinstance(metrics.get("platinum"), dict) else None
    if pm:
        ppath = html.escape(str(pm.get("path", "")))
        pr = html.escape(str(pm.get("rows_loaded", "")))
        platinum_block = f"""
<section class="mb-8">
  <h2 class="text-lg font-semibold mb-2">Platinum ground truth</h2>
  <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
    <table class="w-full text-sm">
      <tbody>
        <tr><td class="px-3 py-2 font-medium">File</td><td class="px-3 py-2"><code class="text-xs">{ppath}</code></td></tr>
        <tr><td class="px-3 py-2">Rows loaded</td><td class="px-3 py-2">{pr}</td></tr>
      </tbody>
    </table>
  </div>
</section>
"""
    ds_sections = []
    for row in dataset_rows:
        name = str(row.get("name", "dataset"))
        # Support schema_version 3 (judge_counts) and legacy (counts).
        counts = row.get("judge_counts") or row.get("counts")
        if isinstance(counts, dict):
            ds_sections.append(_section_table(f"Dataset: {name} — judge", counts))

        rouge = row.get("rouge")
        bertscore = row.get("bertscore")
        if isinstance(rouge, dict) and isinstance(bertscore, dict):
            ds_sections.append(_rouge_bertscore_section(name, rouge, bertscore))

        pg = row.get("platinum_gold_rows")
        sf = row.get("sft_gold_rows")
        if isinstance(pg, int) and isinstance(sf, int):
            ds_sections.append(
                f"""
<section class="mb-6">
  <h3 class="text-md font-medium mb-1 text-slate-700">{html.escape(name)} — gold source</h3>
  <div class="bg-white border border-slate-200 rounded-lg overflow-hidden text-sm">
    <table class="w-full"><tbody>
      <tr><td class="px-3 py-2">Platinum gold</td><td class="px-3 py-2">{pg}</td></tr>
      <tr><td class="px-3 py-2">SFT gold only</td><td class="px-3 py-2">{sf}</td></tr>
    </tbody></table>
  </div>
</section>
"""
            )

    summary_banner = _overall_summary_banner(top)
    score, score_color = _compute_composite_score(top, dataset_rows)
    exp_card = _experiment_card(manifest)
    manifest_pre = html.escape(json.dumps(manifest, indent=2, ensure_ascii=False))
    metrics_pre = html.escape(json.dumps(metrics, indent=2, ensure_ascii=False))
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    eval_id = html.escape(str(manifest.get("evaluation_id", out_path.parent.name)))
    title = f"Evaluation — {manifest.get('evaluation_id', out_path.parent.name)}"
    score_badge = f"""
<div class="inline-flex items-baseline gap-1 mt-3 px-4 py-2 rounded-lg border {score_color}">
  <span class="text-3xl font-bold">{score}</span>
  <span class="text-lg">/&nbsp;100</span>
  <span class="text-sm ml-2 opacity-75">composite score</span>
</div>
"""
    html_out = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900">
  <main class="max-w-6xl mx-auto px-4 py-8">
    <header class="mb-8 flex items-start justify-between gap-6">
      <div>
        <p class="text-sm text-slate-500">Stage 10 evaluation</p>
        <h1 class="text-2xl font-bold">{eval_id}</h1>
        <p class="text-xs text-slate-500 mt-1">Generated {html.escape(generated_utc)}</p>
        {score_badge}
      </div>
      {exp_card}
    </header>
    {summary_banner}
    {platinum_block}
    {_section_table("Overall judge A/B/TIE", top)}
    {''.join(ds_sections)}
    <section class="mb-8">
      <h2 class="text-lg font-semibold mb-2">Manifest</h2>
      <pre class="bg-slate-900 text-slate-100 text-xs rounded-lg p-4 overflow-x-auto">{manifest_pre}</pre>
    </section>
    <section>
      <h2 class="text-lg font-semibold mb-2">Metrics JSON</h2>
      <pre class="bg-slate-900 text-slate-100 text-xs rounded-lg p-4 overflow-x-auto">{metrics_pre}</pre>
    </section>
  </main>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")


def write_comparison_html(
    *,
    out_path: Path,
    manifest: dict[str, Any],
    metrics: dict[str, Any],
) -> None:
    overall = metrics.get("overall_counts")
    if not isinstance(overall, dict):
        overall = {}
    per_dataset = metrics.get("per_dataset")
    validation = metrics.get("validation") if isinstance(metrics.get("validation"), dict) else None
    sections = [_section_table("Overall A/B/TIE", overall)]
    if isinstance(per_dataset, list):
        for row in per_dataset:
            if not isinstance(row, dict):
                continue
            name = str(row.get("name", "dataset"))
            counts = row.get("counts")
            if isinstance(counts, dict):
                sections.append(_section_table(f"Dataset: {name}", counts))
    validation_block = ""
    if isinstance(validation, dict):
        validation_block = (
            "<section class=\"mb-8\">"
            "<h2 class=\"text-lg font-semibold mb-2\">Schema validation</h2>"
            "<div class=\"bg-white border border-slate-200 rounded-lg overflow-hidden\">"
            "<table class=\"w-full text-sm\"><tbody>"
            f"<tr><td class='px-3 py-2 font-medium'>strict_json</td><td class='px-3 py-2'>{html.escape(str(validation.get('strict_json')))}</td></tr>"
            f"<tr><td class='px-3 py-2'>judgment_schema_version</td><td class='px-3 py-2'>{html.escape(str(validation.get('judgment_schema_version')))}</td></tr>"
            f"<tr><td class='px-3 py-2'>invalid_rows</td><td class='px-3 py-2'>{html.escape(str(validation.get('invalid_rows')))}</td></tr>"
            "</tbody></table></div></section>"
        )
    title = f"Comparison — {manifest.get('comparison_id', out_path.parent.name)}"
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    html_out = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900">
  <main class="max-w-6xl mx-auto px-4 py-8">
    <header class="mb-8">
      <p class="text-sm text-slate-500">Stage 10 comparison</p>
      <h1 class="text-2xl font-bold">{html.escape(str(manifest.get("comparison_id", out_path.parent.name)))}</h1>
      <p class="text-xs text-slate-500 mt-1">Generated {html.escape(generated_utc)}</p>
    </header>
    {''.join(sections)}
    {validation_block}
    <section class="mb-8">
      <h2 class="text-lg font-semibold mb-2">Comparison manifest</h2>
      <pre class="bg-slate-900 text-slate-100 text-xs rounded-lg p-4 overflow-x-auto">{html.escape(json.dumps(manifest, indent=2, ensure_ascii=False))}</pre>
    </section>
    <section>
      <h2 class="text-lg font-semibold mb-2">Metrics JSON</h2>
      <pre class="bg-slate-900 text-slate-100 text-xs rounded-lg p-4 overflow-x-auto">{html.escape(json.dumps(metrics, indent=2, ensure_ascii=False))}</pre>
    </section>
  </main>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
