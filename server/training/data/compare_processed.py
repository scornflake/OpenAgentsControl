"""Compare two processed datasets (answers.jsonl) and render an HTML diff report."""

from __future__ import annotations

import html
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import tiktoken
import yaml

from training.data.data_preparation_layout import ANSWER_SELECTION_REQUIRED_KEYS
from training.data.date_window import (
    DateWindowBounds,
    parse_date_window_from_config,
    ticket_datetime_utc,
    ticket_rec_matches_date_window,
)
from training.data.export_sft import (
    _build_generic_row,
    _index_tickets,
    _load_agent_ids,
    _load_system_prompt,
    _load_yaml_mapping,
)
from training.data.select_answers import load_existing_answers
from training.prompts.ticket_user_prompt import build_messages_from_generic_row
from training.train.openai_finetune import estimate_messages_tokens_openai_ft
from training.zendesk.body_strip import load_body_strip_config

TOKEN_THRESHOLDS: tuple[int, ...] = (1024, 2048, 4096)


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


def _try_load_exp_cfg(dataset_dir: Path) -> dict[str, Any] | None:
    candidates = sorted(dataset_dir.glob("*.yaml"))
    preferred = dataset_dir / "answer_selection.yaml"
    if preferred in candidates:
        candidates = [preferred] + [c for c in candidates if c != preferred]
    for path in candidates:
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(doc, dict) and ANSWER_SELECTION_REQUIRED_KEYS.issubset(doc.keys()):
            return doc
    return None


def _load_manifest_optional(dataset_dir: Path) -> dict[str, Any] | None:
    p = dataset_dir / "sft" / "export_manifest.json"
    if not p.is_file():
        return None
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return obj if isinstance(obj, dict) else None


def _parse_manifest_as_of(manifest: dict[str, Any]) -> datetime | None:
    raw = manifest.get("as_of_utc")
    if raw is None or raw == "":
        return None
    if not isinstance(raw, str):
        return None
    ns = raw.replace("Z", "+00:00")
    dt = datetime.fromisoformat(ns)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def _get_ticket_index_cached(
    ndjson_path: Path,
    cache: dict[Path, dict[int, dict[str, Any]]],
) -> dict[int, dict[str, Any]]:
    key = ndjson_path.resolve()
    if key not in cache:
        cache[key] = _index_tickets(ndjson_path)
    return cache[key]


def _collect_candidate_generic_rows_for_tokens(
    dataset_dir: Path,
    base_dir: Path,
    *,
    ticket_index_cache: dict[Path, dict[int, dict[str, Any]]],
    manifest: dict[str, Any] | None,
    answered_only_no_manifest: bool,
) -> tuple[list[dict[str, Any]], str, str | None]:
    """Same row inclusion as export-sft up to train/val/test split. Returns (rows, source, error)."""
    exp_cfg = _try_load_exp_cfg(dataset_dir)
    if exp_cfg is None:
        return [], "", "no valid answer-selection YAML in dataset directory"

    agent_rel = exp_cfg.get("agent_ids_config")
    if not isinstance(agent_rel, str) or not agent_rel.strip():
        return [], "", "experiment config missing agent_ids_config"

    base = base_dir.resolve()
    as_of: datetime | None = None
    answered_only: bool
    split_mode: str
    ndjson_path: Path
    sft_path: Path

    if manifest is not None:
        tr = manifest.get("tickets_ndjson")
        sc = manifest.get("sft_config")
        if not isinstance(tr, str) or not tr.strip():
            return [], "", "export manifest missing tickets_ndjson"
        if not isinstance(sc, str) or not sc.strip():
            return [], "", "export manifest missing sft_config"
        ndjson_path = Path(tr).resolve()
        sft_path = Path(sc).resolve()
        answered_only = bool(manifest.get("answered_only", False))
        split_mode = str(manifest.get("split_mode") or "temporal")
        as_of = _parse_manifest_as_of(manifest)
    else:
        ndjson_rel = exp_cfg.get("input")
        if not isinstance(ndjson_rel, str) or not ndjson_rel.strip():
            return [], "", "experiment config missing input (tickets NDJSON path)"
        ndjson_path = (base / ndjson_rel).resolve() if not Path(ndjson_rel).is_absolute() else Path(ndjson_rel).resolve()
        sft_path = (base / "config" / "sft_export.yaml").resolve()
        answered_only = answered_only_no_manifest
        split_mode = "temporal"

    if split_mode not in ("hash", "temporal"):
        split_mode = "temporal"

    if not sft_path.is_file():
        return [], "", f"sft config not found: {sft_path}"
    try:
        sft_cfg = _load_yaml_mapping(sft_path)
    except SystemExit as e:
        return [], "", str(e) if str(e) else "failed to load sft config"

    merged: dict[str, Any] = dict(sft_cfg)
    body_rel = merged.get("body_strip_config", "config/zendesk_body_strip.yaml")
    if not isinstance(body_rel, str):
        return [], "", "body_strip_config must be a string path"
    body_strip_path = (base / body_rel).resolve() if not Path(body_rel).is_absolute() else Path(body_rel).resolve()
    try:
        body_cfg = load_body_strip_config(body_strip_path)
    except Exception as e:
        return [], "", f"body strip config: {e}"

    y_none = merged.get("y_none")
    if not isinstance(y_none, str) or not y_none.strip():
        return [], "", "sft_export: y_none must be a non-empty string"

    skip_empty_answered_target = merged.get("skip_empty_answered_target", True)
    if not isinstance(skip_empty_answered_target, bool):
        skip_empty_answered_target = True

    try:
        system_text = _load_system_prompt(merged, base)
    except SystemExit as e:
        return [], "", str(e) if str(e) else "failed to load system prompt"

    bounds: DateWindowBounds | None = None
    if "date_window" in merged and merged["date_window"] is not None:
        bounds = parse_date_window_from_config(merged)
    elif "date_window" in exp_cfg and exp_cfg["date_window"] is not None:
        bounds = parse_date_window_from_config(exp_cfg)

    agent_path = (base / agent_rel).resolve() if not Path(agent_rel).is_absolute() else Path(agent_rel).resolve()
    try:
        agent_ids = _load_agent_ids(agent_path)
    except SystemExit as e:
        return [], "", str(e) if str(e) else "failed to load agent ids"

    if not ndjson_path.is_file():
        return [], "", f"tickets NDJSON not found: {ndjson_path}"

    ticket_index = _get_ticket_index_cached(ndjson_path, ticket_index_cache)
    answers_path = dataset_dir / "answers.jsonl"
    answers_map = load_existing_answers(answers_path)

    built: list[dict[str, Any]] = []
    for tid, ans in answers_map.items():
        rec = ticket_index.get(tid)
        if rec is None:
            continue
        if bounds is not None and not ticket_rec_matches_date_window(rec, bounds):
            continue

        t = rec.get("ticket")
        if isinstance(t, dict) and as_of is not None:
            dt_cut = ticket_datetime_utc(t, "created_at")
            if dt_cut is None:
                continue
            if dt_cut > as_of:
                continue

        ex = _build_generic_row(
            rec,
            ans,
            system_text=system_text,
            y_none=y_none,
            body_cfg=body_cfg,
            agent_ids=agent_ids,
        )
        if ex is None:
            continue
        if (
            skip_empty_answered_target
            and bool(ex.get("answered"))
            and not str(ex.get("assistant_target") or "").strip()
        ):
            continue
        if answered_only and not ex["answered"]:
            continue

        t_inner = rec.get("ticket")
        dt = ticket_datetime_utc(t_inner, "created_at") if isinstance(t_inner, dict) else None
        ex["__ts__"] = dt
        built.append(ex)

    if split_mode == "temporal":
        built = [ex for ex in built if ex.get("__ts__") is not None]

    clean_rows: list[dict[str, Any]] = []
    for ex in built:
        clean_rows.append({k: v for k, v in ex.items() if not k.startswith("__")})

    source = "manifest" if manifest is not None else "config"
    return clean_rows, source, None


def _compute_token_breakdown_for_dataset(
    dataset_dir: Path,
    base_dir: Path,
    *,
    ticket_index_cache: dict[Path, dict[int, dict[str, Any]]],
    manifest: dict[str, Any] | None,
    answered_only_no_manifest: bool,
) -> tuple[dict[str, Any] | None, str | None]:
    rows, source, err = _collect_candidate_generic_rows_for_tokens(
        dataset_dir,
        base_dir,
        ticket_index_cache=ticket_index_cache,
        manifest=manifest,
        answered_only_no_manifest=answered_only_no_manifest,
    )
    if err is not None:
        return None, err
    enc = tiktoken.get_encoding("o200k_base")
    counts_a = {t: 0 for t in TOKEN_THRESHOLDS}
    counts_b = {t: 0 for t in TOKEN_THRESHOLDS}
    counts_c = {t: 0 for t in TOKEN_THRESHOLDS}
    counts_d = {t: 0 for t in TOKEN_THRESHOLDS}
    for row in rows:
        msgs_a = build_messages_from_generic_row(row, approach="A")
        msgs_b = build_messages_from_generic_row(row, approach="B")
        msgs_c = build_messages_from_generic_row(row, approach="C")
        msgs_d = build_messages_from_generic_row(row, approach="D")
        na = estimate_messages_tokens_openai_ft(msgs_a, enc)
        nb = estimate_messages_tokens_openai_ft(msgs_b, enc)
        nc = estimate_messages_tokens_openai_ft(msgs_c, enc)
        nd = estimate_messages_tokens_openai_ft(msgs_d, enc)
        for t in TOKEN_THRESHOLDS:
            if na > t:
                counts_a[t] += 1
            if nb > t:
                counts_b[t] += 1
            if nc > t:
                counts_c[t] += 1
            if nd > t:
                counts_d[t] += 1
    return {
        "rows_counted": len(rows),
        "approach_a": {f"gt_{t}": counts_a[t] for t in TOKEN_THRESHOLDS},
        "approach_b": {f"gt_{t}": counts_b[t] for t in TOKEN_THRESHOLDS},
        "approach_c": {f"gt_{t}": counts_c[t] for t in TOKEN_THRESHOLDS},
        "approach_d": {f"gt_{t}": counts_d[t] for t in TOKEN_THRESHOLDS},
        "source": source,
    }, None


def _format_token_breakdown_section_html(
    *,
    left_label: str,
    right_label: str,
    left_bd: dict[str, Any] | None,
    right_bd: dict[str, Any] | None,
    left_err: str | None,
    right_err: str | None,
) -> str:
    if left_bd is None and right_bd is None and not left_err and not right_err:
        return ""

    intro = """
    <section class="mb-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">Proposed SFT tokens (estimate)</h2>
      <p class="mt-2 text-sm text-slate-600">
        tiktoken <code class="rounded bg-slate-100 px-1 text-xs">o200k_base</code> —
        full <code class="rounded bg-slate-100 px-1 text-xs">messages</code> (approaches A–D)
        via <code class="rounded bg-slate-100 px-1 text-xs">estimate_messages_tokens_openai_ft</code>.
        Rows match export-sft filters (including date window / as-of when set); train/val/test split is not applied.
        Threshold counts are examples with <span class="font-medium">strictly more</span> than N tokens.
      </p>"""

    def _row_cells(
        bd: dict[str, Any] | None,
        err: str | None,
    ) -> str:
        if err:
            return (
                f'<tr><td colspan="5" class="px-3 py-2 text-sm text-red-800">{html.escape(err)}</td></tr>'
            )
        if bd is None:
            return '<tr><td colspan="5" class="px-3 py-2 text-center text-slate-500">—</td></tr>'
        aa = bd["approach_a"]
        ab = bd["approach_b"]
        ac = bd["approach_c"]
        ad = bd["approach_d"]
        parts: list[str] = []
        for t in TOKEN_THRESHOLDS:
            parts.append(
                f"""
          <tr>
            <td class="px-3 py-2 font-mono text-xs text-slate-700">&gt; {t}</td>
            <td class="px-3 py-2 text-right tabular-nums">{aa[f"gt_{t}"]}</td>
            <td class="px-3 py-2 text-right tabular-nums">{ab[f"gt_{t}"]}</td>
            <td class="px-3 py-2 text-right tabular-nums">{ac[f"gt_{t}"]}</td>
            <td class="px-3 py-2 text-right tabular-nums">{ad[f"gt_{t}"]}</td>
          </tr>"""
            )
        return "\n".join(parts)

    meta_left = ""
    meta_right = ""
    if left_bd is not None:
        meta_left = f'<p class="mt-1 text-xs text-slate-500">Rows counted: {left_bd["rows_counted"]} · source: {html.escape(str(left_bd["source"]))}</p>'
    if right_bd is not None:
        meta_right = f'<p class="mt-1 text-xs text-slate-500">Rows counted: {right_bd["rows_counted"]} · source: {html.escape(str(right_bd["source"]))}</p>'

    table_block = ""
    if left_bd is not None or right_bd is not None or left_err is not None or right_err is not None:
        table_block = f"""
      <div class="mt-4 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div>
          <p class="text-sm font-semibold text-slate-800">{html.escape(left_label)}</p>
          {meta_left}
          <table class="mt-2 min-w-full border-collapse text-sm">
            <thead>
              <tr class="border-b border-slate-200 text-slate-700">
                <th class="px-3 py-2 text-left">Threshold</th>
                <th class="px-3 py-2 text-right">A</th>
                <th class="px-3 py-2 text-right">B</th>
                <th class="px-3 py-2 text-right">C</th>
                <th class="px-3 py-2 text-right">D</th>
              </tr>
            </thead>
            <tbody>
{_row_cells(left_bd, left_err)}
            </tbody>
          </table>
        </div>
        <div>
          <p class="text-sm font-semibold text-slate-800">{html.escape(right_label)}</p>
          {meta_right}
          <table class="mt-2 min-w-full border-collapse text-sm">
            <thead>
              <tr class="border-b border-slate-200 text-slate-700">
                <th class="px-3 py-2 text-left">Threshold</th>
                <th class="px-3 py-2 text-right">A</th>
                <th class="px-3 py-2 text-right">B</th>
                <th class="px-3 py-2 text-right">C</th>
                <th class="px-3 py-2 text-right">D</th>
              </tr>
            </thead>
            <tbody>
{_row_cells(right_bd, right_err)}
            </tbody>
          </table>
        </div>
      </div>"""

    return intro + table_block + "\n    </section>"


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
    token_section_html: str = "",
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
{token_section_html}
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
    base_dir: Path | None = None,
    no_token_breakdown: bool = False,
    answered_only_no_manifest: bool = False,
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

    base = (base_dir if base_dir is not None else Path(".")).resolve()
    token_section_html = ""
    if not no_token_breakdown:
        ticket_index_cache: dict[Path, dict[int, dict[str, Any]]] = {}
        left_manifest = _load_manifest_optional(left_dir)
        right_manifest = _load_manifest_optional(right_dir)
        left_bd, left_err = _compute_token_breakdown_for_dataset(
            left_dir,
            base,
            ticket_index_cache=ticket_index_cache,
            manifest=left_manifest,
            answered_only_no_manifest=answered_only_no_manifest,
        )
        right_bd, right_err = _compute_token_breakdown_for_dataset(
            right_dir,
            base,
            ticket_index_cache=ticket_index_cache,
            manifest=right_manifest,
            answered_only_no_manifest=answered_only_no_manifest,
        )
        if left_err:
            print(f"compare-processed: token breakdown (left): {left_err}", file=sys.stderr)
        if right_err:
            print(f"compare-processed: token breakdown (right): {right_err}", file=sys.stderr)
        token_section_html = _format_token_breakdown_section_html(
            left_label=left_name,
            right_label=right_name,
            left_bd=left_bd,
            right_bd=right_bd,
            left_err=left_err,
            right_err=right_err,
        )

    out = out_path.resolve() if out_path is not None else (left_dir / f"compare_{right_name}.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = _render_report_html(
        left_label=left_name,
        right_label=right_name,
        left_dir=left_dir,
        right_dir=right_dir,
        out_path=out,
        metrics=metrics,
        token_section_html=token_section_html,
    )
    out.write_text(doc, encoding="utf-8")
    print(f"compare-processed: wrote {out}")
    return 0
