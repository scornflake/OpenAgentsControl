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
        f"<tr><td class='px-3 py-2'>A wins</td><td class='px-3 py-2'>{a} ({_fmt_pct(wr_a)})</td></tr>"
        f"<tr><td class='px-3 py-2'>B wins</td><td class='px-3 py-2'>{b} ({_fmt_pct(wr_b)})</td></tr>"
        f"<tr><td class='px-3 py-2'>Ties</td><td class='px-3 py-2'>{t} ({_fmt_pct(tie)})</td></tr>"
    )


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


def write_evaluation_html(
    *,
    out_path: Path,
    manifest: dict[str, Any],
    metrics: dict[str, Any],
    dataset_rows: list[dict[str, Any]],
) -> None:
    top = metrics.get("overall_counts") if isinstance(metrics.get("overall_counts"), dict) else {}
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
        counts = row.get("counts")
        if isinstance(counts, dict):
            ds_sections.append(_section_table(f"Dataset: {name}", counts))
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

    validation = metrics.get("validation") if isinstance(metrics.get("validation"), dict) else None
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
    manifest_pre = html.escape(json.dumps(manifest, indent=2, ensure_ascii=False))
    metrics_pre = html.escape(json.dumps(metrics, indent=2, ensure_ascii=False))
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    title = f"Evaluation — {manifest.get('evaluation_id', out_path.parent.name)}"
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
      <p class="text-sm text-slate-500">Stage 10 evaluation</p>
      <h1 class="text-2xl font-bold">{html.escape(str(manifest.get("evaluation_id", out_path.parent.name)))}</h1>
      <p class="text-xs text-slate-500 mt-1">Generated {html.escape(generated_utc)}</p>
    </header>
    {platinum_block}
    {_section_table("Overall A/B/TIE", top if isinstance(top, dict) else {})}
    {''.join(ds_sections)}
    {validation_block}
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
