"""Generate ``training.html`` for a finished SFT run (metrics chart + overview).

Reads ``training_run.json`` (written by ``sft.py``) and Hugging Face
``checkpoints/*/trainer_state.json`` ``log_history``. Separate from the training loop.

CLI: ``python -m training.train training-report --run-dir <data/experiments/.../artifacts>``

On failure, pass ``--fail-log <path>`` (and optional ``--exit-code N``) so the HTML records
the error output (e.g. traceback) without running inside the training process.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Captured logs can be large; keep the tail (tracebacks are usually at the end).
_FAIL_LOG_MAX_CHARS = 96_000


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_log_history(checkpoints_dir: Path) -> list[dict[str, Any]]:
    """Use the latest ``checkpoint-*`` folder (lexicographic name); it has full ``log_history``."""
    if not checkpoints_dir.is_dir():
        return []
    dirs = sorted(
        [p for p in checkpoints_dir.iterdir() if p.is_dir() and p.name.startswith("checkpoint-")],
        key=lambda p: p.name,
    )
    if not dirs:
        return []
    last = dirs[-1]
    ts = last / "trainer_state.json"
    if not ts.is_file():
        return []
    try:
        data = _load_json(ts)
    except (OSError, json.JSONDecodeError):
        return []
    lh = data.get("log_history")
    return lh if isinstance(lh, list) else []


def _series(log_history: list[dict[str, Any]]) -> dict[str, list[dict[str, float]]]:
    """Build {train_loss: [{x,y}], eval_loss: [...]} for Chart.js."""
    train: list[dict[str, float]] = []
    eval_: list[dict[str, float]] = []
    lr: list[dict[str, float]] = []
    for row in log_history:
        step = row.get("step")
        if not isinstance(step, (int, float)):
            step = len(train) + len(eval_)
        x = float(step)
        if "loss" in row and row["loss"] is not None:
            try:
                train.append({"x": x, "y": float(row["loss"])})
            except (TypeError, ValueError):
                pass
        if "eval_loss" in row and row["eval_loss"] is not None:
            try:
                eval_.append({"x": x, "y": float(row["eval_loss"])})
            except (TypeError, ValueError):
                pass
        if "learning_rate" in row and row["learning_rate"] is not None:
            try:
                lr.append({"x": x, "y": float(row["learning_rate"])})
            except (TypeError, ValueError):
                pass
    return {"train_loss": train, "eval_loss": eval_, "lr": lr}


def _stats(log_history: list[dict[str, Any]], manifest: dict[str, Any] | None) -> dict[str, Any]:
    losses = [float(r["loss"]) for r in log_history if isinstance(r.get("loss"), (int, float))]
    evals = [float(r["eval_loss"]) for r in log_history if isinstance(r.get("eval_loss"), (int, float))]
    out: dict[str, Any] = {
        "train_rows": manifest.get("train_rows") if manifest else None,
        "train_loss_min": min(losses) if losses else None,
        "train_loss_max": max(losses) if losses else None,
        "eval_loss_min": min(evals) if evals else None,
        "eval_loss_max": max(evals) if evals else None,
    }
    if manifest:
        out.update(
            {
                "model": manifest.get("model"),
                "data": manifest.get("data"),
                "eval_data": manifest.get("eval_data"),
                "epochs": manifest.get("epochs"),
                "lr": manifest.get("lr"),
                "batch": manifest.get("batch"),
                "rank": manifest.get("rank"),
                "max_seq": manifest.get("max_seq"),
                "finished_at_utc": manifest.get("finished_at_utc"),
            }
        )
    return out


def _adapter_info(run_dir: Path) -> dict[str, Any] | None:
    cfg = run_dir / "adapter" / "adapter_config.json"
    if not cfg.is_file():
        return None
    try:
        d = _load_json(cfg)
    except (OSError, json.JSONDecodeError):
        return None
    return {
        "peft_type": d.get("peft_type"),
        "r": d.get("r"),
        "lora_alpha": d.get("lora_alpha"),
        "target_modules": d.get("target_modules"),
    }


def render_html(
    *,
    run_dir: Path,
    log_history: list[dict[str, Any]],
    manifest: dict[str, Any] | None,
    stats: dict[str, Any],
    series: dict[str, list[dict[str, float]]],
    adapter: dict[str, Any] | None,
    failure_text: str | None = None,
    failure_truncated: bool = False,
    exit_code: int | None = None,
) -> str:
    failed = failure_text is not None
    title = (
        f"Training failed — {html.escape(run_dir.name)}"
        if failed
        else f"Training — {html.escape(run_dir.name)}"
    )
    series_json = json.dumps(series)
    stats_html = "".join(
        f"<tr><td class=\"font-medium text-slate-600 pr-4 py-1\">{html.escape(str(k))}</td>"
        f"<td class=\"text-slate-900\">{html.escape(_fmt_val(v))}</td></tr>"
        for k, v in sorted(stats.items())
        if v is not None
    )
    if adapter:
        stats_html += "".join(
            f"<tr><td class=\"font-medium text-slate-600 pr-4 py-1\">adapter.{html.escape(str(k))}</td>"
            f"<td class=\"text-slate-900 font-mono text-sm\">{html.escape(_fmt_val(v))}</td></tr>"
            for k, v in adapter.items()
            if v is not None
        )

    manifest_block = ""
    if manifest:
        manifest_block = (
            "<h2 class=\"text-lg font-semibold text-slate-800 mt-8\">Run manifest</h2>"
            "<pre class=\"mt-2 p-4 bg-slate-900 text-slate-100 text-xs rounded-lg overflow-x-auto\">"
            f"{html.escape(json.dumps(manifest, indent=2, ensure_ascii=False))}"
            "</pre>"
        )

    failure_block = ""
    if failed and failure_text is not None:
        ec = f" (exit {exit_code})" if exit_code is not None else ""
        trunc_note = (
            "<p class=\"text-xs text-amber-800 mt-2\">Log was truncated to the last "
            f"{_FAIL_LOG_MAX_CHARS:,} characters.</p>"
            if failure_truncated
            else ""
        )
        failure_block = f"""
    <section class="mb-10 rounded-xl border-2 border-red-300 bg-red-50 p-5 shadow-sm">
      <h2 class="text-lg font-semibold text-red-900">Training failed{html.escape(ec)}</h2>
      <p class="text-sm text-red-800 mt-1">Console output from the failed run (stderr/stdout):</p>
      <pre class="mt-3 max-h-[32rem] overflow-auto p-4 bg-red-950 text-red-50 text-xs rounded-lg whitespace-pre-wrap break-words font-mono">{html.escape(failure_text)}</pre>
      {trunc_note}
    </section>
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>{title}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
</head>
<body class="bg-slate-50 text-slate-900 min-h-screen">
  <div class="max-w-5xl mx-auto px-4 py-10">
    <header class="mb-8">
      <p class="text-sm font-medium text-slate-500">SFT run report</p>
      <h1 class="text-2xl font-bold {'text-red-800' if failed else 'text-slate-900'}">{html.escape(run_dir.name)}</h1>
      <p class="text-sm text-slate-600 mt-1 font-mono break-all">{html.escape(str(run_dir.resolve()))}</p>
      <p class="text-xs text-slate-400 mt-2">Generated {html.escape(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))}</p>
    </header>

    {failure_block}

    <section class="mb-10">
      <h2 class="text-lg font-semibold text-slate-800 mb-3">Overview</h2>
      <table class="text-sm border-collapse">{stats_html}</table>
    </section>

    <section class="mb-10">
      <h2 class="text-lg font-semibold text-slate-800 mb-3">Loss &amp; learning rate</h2>
      <div class="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
        <canvas id="lossChart" height="120"></canvas>
        <p id="noChartMsg" class="hidden text-sm text-slate-500 text-center py-8">No log_history metrics found in checkpoints.</p>
      </div>
      <p class="text-xs text-slate-500 mt-2">Points come from the latest <code class="bg-slate-100 px-1 rounded">checkpoint-*/trainer_state.json</code> <code class="bg-slate-100 px-1 rounded">log_history</code>.</p>
    </section>

    {manifest_block}
  </div>
  <script>
    const series = {series_json};
    const ctx = document.getElementById('lossChart').getContext('2d');
    const datasets = [];
    if (series.train_loss && series.train_loss.length) {{
      datasets.push({{
        label: 'Train loss',
        data: series.train_loss.map(p => ({{ x: p.x, y: p.y }})),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.15,
        pointRadius: 2,
      }});
    }}
    if (series.eval_loss && series.eval_loss.length) {{
      datasets.push({{
        label: 'Eval loss',
        data: series.eval_loss.map(p => ({{ x: p.x, y: p.y }})),
        borderColor: 'rgb(16, 185, 129)',
        backgroundColor: 'rgba(16, 185, 129, 0.1)',
        tension: 0.15,
        pointRadius: 2,
      }});
    }}
    const hasLR = series.lr && series.lr.length;
    if (hasLR) {{
      datasets.push({{
        label: 'Learning rate',
        data: series.lr.map(p => ({{ x: p.x, y: p.y }})),
        borderColor: 'rgb(245, 158, 11)',
        yAxisID: 'y1',
        tension: 0.1,
        pointRadius: 0,
      }});
    }}
    const scales = {{
      x: {{ type: 'linear', title: {{ display: true, text: 'Step' }} }},
      y: {{ title: {{ display: true, text: 'Loss' }}, position: 'left' }},
    }};
    if (hasLR) {{
      scales.y1 = {{
        type: 'linear',
        position: 'right',
        grid: {{ drawOnChartArea: false }},
        title: {{ display: true, text: 'LR' }},
      }};
    }}
    if (datasets.length === 0) {{
      document.getElementById('lossChart').classList.add('hidden');
      document.getElementById('noChartMsg').classList.remove('hidden');
    }} else {{
      new Chart(ctx, {{
        type: 'line',
        data: {{ datasets }},
        options: {{
          responsive: true,
          interaction: {{ mode: 'index', intersect: false }},
          scales,
        }},
      }});
    }}
  </script>
</body>
</html>
"""


def _fmt_val(v: Any) -> str:
    if isinstance(v, float):
        return f"{v:.6g}"
    if isinstance(v, list) and len(v) > 8:
        return json.dumps(v[:8]) + " …"
    return json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v


def _read_fail_log(path: Path) -> tuple[str, bool]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if len(raw) <= _FAIL_LOG_MAX_CHARS:
        return raw, False
    return raw[-_FAIL_LOG_MAX_CHARS:], True


def run_training_report(
    *,
    run_dir: Path,
    out_path: Path | None,
    failure_text: str | None = None,
    failure_truncated: bool = False,
    exit_code: int | None = None,
) -> int:
    run_dir = run_dir.resolve()
    checkpoints = run_dir / "checkpoints"
    manifest: dict[str, Any] | None = None
    mp = run_dir / "training_run.json"
    if mp.is_file():
        try:
            manifest = _load_json(mp)
        except (OSError, json.JSONDecodeError):
            pass

    log_history = _load_log_history(checkpoints)
    if not log_history and not manifest and not failure_text:
        print(
            f"training-report: no checkpoints/trainer_state.json under {checkpoints}, "
            f"no training_run.json, and no failure log — minimal report.",
            file=sys.stderr,
        )
    series = _series(log_history)
    stats = _stats(log_history, manifest)
    if failure_text is not None:
        stats["report_status"] = "failed"
    adapter = _adapter_info(run_dir)

    out = out_path if out_path else (run_dir / "training.html")
    html_str = render_html(
        run_dir=run_dir,
        log_history=log_history,
        manifest=manifest,
        stats=stats,
        series=series,
        adapter=adapter,
        failure_text=failure_text,
        failure_truncated=failure_truncated,
        exit_code=exit_code,
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_str, encoding="utf-8")
    fail_json = run_dir / "training_failure.json"
    if failure_text is not None:
        payload = {
            "status": "failed",
            "failed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "exit_code": exit_code,
            "log_truncated": failure_truncated,
        }
        fail_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    elif fail_json.is_file():
        try:
            fail_json.unlink()
        except OSError:
            pass
    print(f"training-report: wrote {out}")
    return 0


def main() -> None:
    p = argparse.ArgumentParser(description="Generate training.html for an SFT run directory.")
    p.add_argument(
        "--run-dir",
        type=Path,
        required=True,
        help="Run output directory (contains checkpoints/ and adapter/), e.g. data/experiments/my-exp/artifacts",
    )
    p.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output HTML path (default: <run-dir>/training.html)",
    )
    p.add_argument(
        "--fail-log",
        type=Path,
        default=None,
        help="If training failed, path to captured stdout/stderr to embed in the report.",
    )
    p.add_argument(
        "--exit-code",
        type=int,
        default=None,
        help="Shell exit code from the failed training command (for the report banner).",
    )
    args = p.parse_args()
    failure_text: str | None = None
    failure_truncated = False
    if args.fail_log is not None:
        if not args.fail_log.is_file():
            print(f"training-report: --fail-log not found: {args.fail_log}", file=sys.stderr)
            raise SystemExit(1)
        failure_text, failure_truncated = _read_fail_log(args.fail_log)
    raise SystemExit(
        run_training_report(
            run_dir=args.run_dir,
            out_path=args.out,
            failure_text=failure_text,
            failure_truncated=failure_truncated,
            exit_code=args.exit_code,
        )
    )


if __name__ == "__main__":
    main()
