"""Compare two Stage 10 evaluations with LLM A/B/TIE judging."""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
import time
from pathlib import Path
from typing import Any

from openai import OpenAI

from training.train.evaluation_report_html import write_comparison_html
from training.train.experiment_config import load_experiment_prompt_config
from training.train.judge import parse_judgment_json, score_with_judge

VALID_JUDGE_COMPLETION_TOKENS = frozenset({"max_tokens", "max_completion_tokens"})


class Stage10Logger:
    def __init__(self) -> None:
        self._start = time.monotonic()
        self._phase_name: str | None = None
        self._phase_start: float | None = None

    def _stamp(self) -> str:
        return datetime.now(timezone.utc).strftime("%H:%M:%S")

    def _elapsed(self, since: float | None = None) -> str:
        base = self._start if since is None else since
        secs = int(max(0.0, time.monotonic() - base))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    def info(self, msg: str) -> None:
        print(f"[{self._stamp()}] {msg}")

    def phase_start(self, name: str) -> None:
        self._phase_name = name
        self._phase_start = time.monotonic()
        self.info(f"Stage10: {name} ...")

    def phase_done(self, extra: str = "") -> None:
        if self._phase_name is None or self._phase_start is None:
            return
        suffix = f" ({extra})" if extra else ""
        self.info(f"Stage10: {self._phase_name} done in {self._elapsed(self._phase_start)}{suffix}")
        self._phase_name = None
        self._phase_start = None

    def progress_tick(self, *, label: str, current: int, total: int) -> None:
        if total <= 0:
            self.info(f"{label}: 0/0")
            return
        if current == 1 or current == total or current % 25 == 0:
            self.info(f"{label}: {current}/{total}")


COMPARE_PROMPT = """\
You are an expert support quality evaluator.
Given a ticket and two candidate replies, choose the better reply.

Score each reply on:
- Relevance & correctness (0-10)
- Empathy & tone (0-10)
- Conciseness & clarity (0-10)
- Resolution effectiveness (0-10)

Return ONLY valid JSON (no markdown, no prose) with exactly this shape:
{{
  "winner": "A|B|TIE",
  "scores": {{
    "relevance_correctness": <number 0-10>,
    "empathy_tone": <number 0-10>,
    "conciseness_clarity": <number 0-10>,
    "resolution_effectiveness": <number 0-10>
  }},
  "rationale": "<short explanation>"
}}

Ticket:
{ticket}

Reply A:
{gold}

Reply B:
{generated}

Scores + winner:"""


def _safe_slug(s: str) -> str:
    keep = []
    for ch in s:
        if ch.isalnum() or ch in ("-", "_", "."):
            keep.append(ch)
        else:
            keep.append("-")
    out = "".join(keep).strip("-")
    return out or "comparison"


def _next_dir(root: Path, base_name: str) -> tuple[Path, int]:
    root.mkdir(parents=True, exist_ok=True)
    i = 1
    while True:
        cand = root / f"{base_name}-{i}"
        if not cand.exists():
            return cand, i
        i += 1


def _load_model_output(path: Path) -> dict[int, dict[str, Any]]:
    arr = json.loads(path.read_text(encoding="utf-8"))
    out: dict[int, dict[str, Any]] = {}
    if not isinstance(arr, list):
        return out
    for row in arr:
        if not isinstance(row, dict):
            continue
        rid = row.get("id")
        if isinstance(rid, int):
            out[rid] = row
    return out


def _choose_generation_file(ds_dir: Path) -> Path:
    files = sorted(ds_dir.glob("*.json"))
    if not files:
        raise SystemExit(f"compare-evals: no generation JSON files in {ds_dir}")
    return files[0]


def _train_scope_from_evaluation_dir(eval_dir: Path, here: Path) -> tuple[str, str, str]:
    """Return (base_model, dataset_dir_yaml, approach) for judge cache scoping."""
    manifest_path = eval_dir / "evaluation_manifest.json"
    if not manifest_path.is_file():
        raise SystemExit(f"compare-evals: missing {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"compare-evals: invalid JSON in {manifest_path}: {e}") from e
    if not isinstance(manifest, dict):
        raise SystemExit(f"compare-evals: manifest root must be an object: {manifest_path}")

    tc = manifest.get("training_config")
    if isinstance(tc, dict):
        bm = tc.get("base_model")
        dd = tc.get("dataset_dir")
        ap = tc.get("approach")
        if (
            isinstance(bm, str)
            and bm.strip()
            and isinstance(dd, str)
            and dd.strip()
            and ap
            in (
                "multi-turn",
                "summarize",
                "A",
                "B",
                "C",
                "D",
            )
        ):
            return bm.strip(), dd.strip(), ap

    exp_raw = manifest.get("experiment_dir")
    if isinstance(exp_raw, str) and exp_raw.strip():
        exp_path = Path(exp_raw.strip())
        exp_resolved = exp_path.resolve() if exp_path.is_absolute() else (here / exp_path).resolve()
        pc = load_experiment_prompt_config(exp_resolved, here=here, label="compare-evals")
        return pc.base_model, pc.dataset_dir_rel, pc.approach

    raise SystemExit(
        f"compare-evals: cannot derive training scope from {manifest_path} "
        "(need training_config or experiment_dir)"
    )


def main() -> None:
    log = Stage10Logger()
    p = argparse.ArgumentParser(description="Compare two Stage 10 evaluations using A/B/TIE judge.")
    p.add_argument("--left", required=True, help="Left evaluation directory")
    p.add_argument("--right", required=True, help="Right evaluation directory")
    p.add_argument("--judge-model", required=True, help="Judge model id")
    p.add_argument("--base-url", default="", help="OpenAI-compatible API base URL")
    p.add_argument("--api-key", default="", help="API key (or OPENAI_API_KEY)")
    p.add_argument("--max-tokens", type=int, default=300, help="Judge max output tokens")
    p.add_argument("--temperature", type=float, default=0.0, help="Judge temperature")
    here = Path(__file__).resolve().parents[2]
    default_judge_cache = here / "data" / "eval_cache" / "judge"
    p.add_argument(
        "--judge-cache-dir",
        type=Path,
        default=default_judge_cache,
        help=f"Disk cache for judge API responses (default: {default_judge_cache})",
    )
    p.add_argument("--no-judge-cache", action="store_true", help="Disable judge disk cache")
    p.add_argument(
        "--judge-completion-tokens-param",
        default="max_tokens",
        choices=sorted(VALID_JUDGE_COMPLETION_TOKENS),
        help="Chat completions field for output token limit (gpt-5.x needs max_completion_tokens)",
    )
    args = p.parse_args()
    run_started = time.monotonic()

    log.phase_start("Setup")
    base_url = args.base_url or str(os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    api_key = args.api_key or str(os.environ.get("OPENAI_API_KEY", ""))
    if not api_key:
        raise SystemExit("compare-evals: missing API key")
    client = OpenAI(base_url=base_url, api_key=api_key)
    judge_cache_dir: Path | None = None if args.no_judge_cache else args.judge_cache_dir.resolve()

    left = Path(args.left).resolve()
    right = Path(args.right).resolve()
    if not left.is_dir() or not right.is_dir():
        raise SystemExit("compare-evals: --left/--right must be existing evaluation directories")
    log.info(f"left={left.name}")
    log.info(f"right={right.name}")

    left_scope = _train_scope_from_evaluation_dir(left, here)
    right_scope = _train_scope_from_evaluation_dir(right, here)
    (
        compare_left_base_model,
        compare_left_dataset_dir,
        compare_left_approach,
    ) = left_scope
    (
        compare_right_base_model,
        compare_right_dataset_dir,
        compare_right_approach,
    ) = right_scope

    left_gen_root = left / "generations"
    right_gen_root = right / "generations"
    if not left_gen_root.is_dir() or not right_gen_root.is_dir():
        raise SystemExit("compare-evals: missing generations/ in one or both evaluations")

    ds_names = sorted({p.name for p in left_gen_root.iterdir() if p.is_dir()} & {p.name for p in right_gen_root.iterdir() if p.is_dir()})
    if not ds_names:
        raise SystemExit("compare-evals: no common dataset folders between evaluations")
    log.info(f"shared datasets={', '.join(ds_names)}")

    eval_root = left.parent
    comp_base = f"compare-{_safe_slug(left.name)}-vs-{_safe_slug(right.name)}"
    comp_dir, run_n = _next_dir(eval_root, comp_base)
    log.info(f"output={comp_dir} (run #{run_n})")
    judgments_dir = comp_dir / "judgments"
    judgments_dir.mkdir(parents=True, exist_ok=True)
    log.phase_done(extra=f"comparison_id={comp_dir.name}")

    log.phase_start("Judging")
    overall = Counter()
    per_dataset: list[dict[str, Any]] = []
    for idx, ds_name in enumerate(ds_names, 1):
        log.info(f"[{idx}/{len(ds_names)}] dataset={ds_name}")
        lfile = _choose_generation_file(left_gen_root / ds_name)
        rfile = _choose_generation_file(right_gen_root / ds_name)
        lrows = _load_model_output(lfile)
        rrows = _load_model_output(rfile)
        ids = sorted(set(lrows.keys()) & set(rrows.keys()))
        out_path = judgments_dir / f"{ds_name}.jsonl"
        cnt = Counter()
        with out_path.open("w", encoding="utf-8") as out:
            for i, rid in enumerate(ids, 1):
                log.progress_tick(label=f"compare:{ds_name}", current=i, total=len(ids))
                l = lrows[rid]
                r = rrows[rid]
                judgment = score_with_judge(
                    client,
                    args.judge_model,
                    str(l.get("ticket", "")),
                    str(l.get("generated", "")),
                    str(r.get("generated", "")),
                    prompt_template=COMPARE_PROMPT,
                    max_tokens=args.max_tokens,
                    temperature=args.temperature,
                    cache_dir=judge_cache_dir,
                    completion_tokens_param=args.judge_completion_tokens_param,
                    compare_left_base_model=compare_left_base_model,
                    compare_left_dataset_dir=compare_left_dataset_dir,
                    compare_left_approach=compare_left_approach,
                    compare_right_base_model=compare_right_base_model,
                    compare_right_dataset_dir=compare_right_dataset_dir,
                    compare_right_approach=compare_right_approach,
                )
                parsed = parse_judgment_json(judgment)
                w = parsed.get("winner")
                if w in ("A", "B", "TIE"):
                    cnt[w] += 1
                row = {
                    "schema_version": 2,
                    "dataset": ds_name,
                    "example_id": rid,
                    "left_model_file": lfile.name,
                    "right_model_file": rfile.name,
                    "winner": parsed["winner"],
                    "scores": parsed["scores"],
                    "rationale": parsed["rationale"],
                }
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
        counts = {"A": int(cnt["A"]), "B": int(cnt["B"]), "TIE": int(cnt["TIE"]), "total": len(ids)}
        log.info(
            f"[{idx}/{len(ds_names)}] {ds_name} "
            f"A={counts['A']} B={counts['B']} TIE={counts['TIE']} total={counts['total']}"
        )
        overall.update(counts)
        per_dataset.append({"name": ds_name, "counts": counts})
    log.phase_done(extra=f"datasets={len(ds_names)}")

    metrics = {
        "schema_version": 2,
        "overall_counts": {
            "A": int(overall.get("A", 0)),
            "B": int(overall.get("B", 0)),
            "TIE": int(overall.get("TIE", 0)),
            "total": int(overall.get("total", 0)),
        },
        "validation": {
            "judgment_schema_version": 2,
            "strict_json": True,
            "invalid_rows": 0,
        },
        "per_dataset": per_dataset,
    }
    manifest = {
        "schema_version": 2,
        "comparison_id": comp_dir.name,
        "run_n": run_n,
        "left_eval": str(left),
        "right_eval": str(right),
        "judge_model": args.judge_model,
        "judge_completion_tokens_param": args.judge_completion_tokens_param,
        "judge_cache": {
            "enabled": judge_cache_dir is not None,
            "dir": str(judge_cache_dir) if judge_cache_dir is not None else None,
        },
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    (comp_dir / "comparison_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (comp_dir / "comparison_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.phase_start("Reports")
    log.info("writing comparison HTML report")
    write_comparison_html(out_path=comp_dir / "comparison.html", manifest=manifest, metrics=metrics)
    log.info(
        "overall "
        f"A={metrics['overall_counts']['A']} "
        f"B={metrics['overall_counts']['B']} "
        f"TIE={metrics['overall_counts']['TIE']} "
        f"total={metrics['overall_counts']['total']}"
    )
    log.phase_done(extra="html+json")
    log.info("Stage10 summary")
    for d in per_dataset:
        name = str(d.get("name", "dataset"))
        c = d.get("counts") if isinstance(d.get("counts"), dict) else {}
        log.info(
            f"  - {name}: A={int(c.get('A',0))} B={int(c.get('B',0))} "
            f"TIE={int(c.get('TIE',0))} total={int(c.get('total',0))}"
        )
    total_secs = int(max(0.0, time.monotonic() - run_started))
    mm, ss = divmod(total_secs, 60)
    hh, mm = divmod(mm, 60)
    log.info(f"output={comp_dir}")
    log.info(f"total_elapsed={hh:02d}:{mm:02d}:{ss:02d}")
    log.info(f"compare-evals: wrote {comp_dir}")


if __name__ == "__main__":
    main()
