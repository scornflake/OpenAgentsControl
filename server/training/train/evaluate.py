"""Stage 10 evaluation runner: generate on val (and optionally test), judge, compute metrics."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from training.openai_endpoints import resolve_named_openai_endpoint
from training.platinum_store import default_platinum_path, is_platinum_excluded, load_platinum
from training.prompts.ticket_user_prompt import (
    messages_for_sft_row,
    ticket_prompt_text_from_messages,
)
from training.train.experiment_config import load_experiment_prompt_config
from training.train.evaluation_report_html import write_evaluation_html
from training.train.generate_batch import (
    MERGED_HF_GENERATION_PARALLEL_DEFAULT,
    MERGED_HF_GENERATION_PARALLEL_MAX,
    MERGED_HF_REPETITION_PENALTY_DEFAULT,
    MERGED_HF_TOP_P_DEFAULT,
    run_generate_batch_merged_hf,
)
from training.train.judge import run_judge
from training.train.metrics import compute_metrics_for_generation_results


class Stage10Logger:
    def __init__(self) -> None:
        self._start = time.monotonic()
        self._phase_start: float | None = None
        self._phase_name: str | None = None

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

    def total_elapsed(self) -> str:
        return self._elapsed()


def _here() -> Path:
    return Path(__file__).resolve().parents[2]


def _resolve_experiment_dir(raw: str) -> Path:
    base = _here()
    p = Path(raw)
    if not p.is_absolute():
        p = (base / raw).resolve()
    else:
        p = p.resolve()
    if p.name == "artifacts":
        return p.parent
    if (p / "training_config.yaml").is_file():
        return p
    cand = (base / "data" / "experiments" / raw).resolve()
    if (cand / "training_config.yaml").is_file():
        return cand
    raise SystemExit(f"evaluate: cannot resolve experiment dir from {raw!r}")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if isinstance(obj, dict):
                out.append(obj)
    return out


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


EVAL_DEFAULT_GENERATION_TEMPERATURE = 0.2


def generation_model_label(exp_dir: Path) -> str:
    """Human-readable id for merged-HF eval rows (from ``training_config.yaml``)."""
    p = exp_dir / "training_config.yaml"
    tc = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else {}
    if not isinstance(tc, dict):
        tc = {}
    bm = tc.get("base_model")
    if isinstance(bm, str) and bm.strip():
        return f"{bm.strip()} (merged)"
    return "merged-hf"


def _safe_slug(s: str) -> str:
    keep = []
    for ch in s:
        if ch.isalnum() or ch in ("-", "_", "."):
            keep.append(ch)
        else:
            keep.append("-")
    out = "".join(keep).strip("-")
    return out or "evaluation"


def _next_eval_dir(root: Path, base_name: str) -> tuple[Path, int]:
    root.mkdir(parents=True, exist_ok=True)
    i = 1
    while True:
        cand = root / f"{base_name}-{i}"
        if not cand.exists():
            return cand, i
        i += 1


def _load_split(dataset_dir: Path, split: str) -> list[dict[str, Any]]:
    """Load SFT split JSONL (e.g. val, test). Rows may include embedded ``messages`` or generic fields."""
    p = dataset_dir / "sft" / f"{split}.jsonl"
    if not p.is_file():
        return []
    return _read_jsonl(p)


def _build_eval_dataset(
    rows: list[dict[str, Any]],
    *,
    approach: str,
    platinum: dict[int, Any],
) -> list[dict[str, Any]]:
    """Build rows for generate_batch: embedded ``messages`` or generic row + ``approach``."""
    clean: list[dict[str, Any]] = []
    for r in rows:
        if is_platinum_excluded(platinum, r.get("ticket_id")):
            continue
        msgs = messages_for_sft_row(r, approach=approach)
        clean.append(
            {
                "messages": msgs,
                "ticket_id": r.get("ticket_id"),
                "comment_idx": r.get("comment_idx"),
                "answered": bool(r.get("answered")),
                "ticket_prompt": ticket_prompt_text_from_messages(msgs),
            }
        )
    return clean


def _platinum_counts_for_rows(
    rows: list[dict[str, Any]], platinum: dict[int, Any]
) -> tuple[int, int]:
    """Returns (platinum_gold_count, sft_gold_only_count)."""
    if not platinum:
        return 0, len(rows)
    pids = frozenset(platinum.keys())
    pc = sum(
        1
        for r in rows
        if isinstance(r.get("ticket_id"), int) and r["ticket_id"] in pids
    )
    return pc, len(rows) - pc


def _counts_from_judgments(path: Path) -> dict[str, int]:
    counts: Counter[str] = Counter()
    total = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            total += 1
            sv = obj.get("schema_version")
            if sv != 2:
                raise SystemExit(f"evaluate: invalid judgment schema_version in {path}: expected 2, got {sv!r}")
            winner = obj.get("winner")
            if winner not in ("A", "B", "TIE"):
                raise SystemExit(f"evaluate: invalid winner in {path}: {winner!r}")
            counts[winner] += 1
    return {"A": int(counts["A"]), "B": int(counts["B"]), "TIE": int(counts["TIE"]), "total": int(total)}


@dataclass
class EvalPaths:
    eval_dir: Path
    datasets_dir: Path
    generations_dir: Path
    judgments_dir: Path


def _init_eval_paths(root: Path, experiment_name: str) -> tuple[EvalPaths, int]:
    base_name = _safe_slug(experiment_name)
    eval_dir, n = _next_eval_dir(root, base_name)
    paths = EvalPaths(
        eval_dir=eval_dir,
        datasets_dir=eval_dir / "datasets",
        generations_dir=eval_dir / "generations",
        judgments_dir=eval_dir / "judgments",
    )
    paths.datasets_dir.mkdir(parents=True, exist_ok=True)
    paths.generations_dir.mkdir(parents=True, exist_ok=True)
    paths.judgments_dir.mkdir(parents=True, exist_ok=True)
    return paths, n


def run_preflight_confirm(
    *,
    log: Stage10Logger,
    platinum_path: Path,
    platinum: dict[int, Any],
    splits: list[tuple[str, list[dict[str, Any]]]],
    dataset_dir: Path,
    exp_name: str,
    auto_yes: bool,
) -> None:
    lines: list[str] = [
        "Stage10 preflight",
        f"  experiment={exp_name}",
        f"  dataset_dir={dataset_dir}",
        f"  platinum_path={platinum_path}",
        f"  platinum_rows_loaded={len(platinum)}",
    ]
    for split_name, rows in splits:
        pg, sf = _platinum_counts_for_rows(rows, platinum)
        lines.append(
            f"  {split_name}: total_rows={len(rows)} gold_from_platinum={pg} gold_from_sft_only={sf}"
        )
    for line in lines:
        log.info(line)
    if auto_yes:
        return
    try:
        ans = input("Continue with evaluation? [y/N] ").strip().lower()
    except EOFError:
        ans = ""
    if ans not in ("y", "yes"):
        raise SystemExit("evaluate: aborted by user (no confirmation)")


def main() -> None:
    log = Stage10Logger()
    p = argparse.ArgumentParser(description="Stage 10 evaluation runner.")
    p.add_argument(
        "--experiment",
        required=True,
        help="Experiment name or path under server/data/experiments",
    )
    p.add_argument(
        "--judge",
        required=True,
        help="Named OpenAI-compatible endpoint for LLM-as-judge (config/openai_endpoints.yaml)",
    )
    p.add_argument(
        "--include-test",
        action="store_true",
        default=False,
        help="Also evaluate on test.jsonl in addition to val.jsonl",
    )
    p.add_argument("--max-new-tokens", type=int, default=1024, help="Max generated tokens per example")
    p.add_argument(
        "--temperature",
        type=float,
        default=EVAL_DEFAULT_GENERATION_TEMPERATURE,
        help=(
            f"Local merged-HF generation temperature (default: {EVAL_DEFAULT_GENERATION_TEMPERATURE}). "
            "Use 0 for greedy decoding."
        ),
    )
    p.add_argument(
        "--generation-parallel",
        type=int,
        default=MERGED_HF_GENERATION_PARALLEL_DEFAULT,
        help=(
            f"Thread pool size for merged-HF generation (default {MERGED_HF_GENERATION_PARALLEL_DEFAULT}, "
            f"max {MERGED_HF_GENERATION_PARALLEL_MAX}; GPU inference is serialized for safety)."
        ),
    )
    p.add_argument("--judge-max-tokens", type=int, default=300, help="Judge max output tokens")
    p.add_argument("--judge-temperature", type=float, default=0.0, help="Judge temperature")
    here_default = _here()
    _default_judge_cache = here_default / "data" / "eval_cache" / "judge"
    p.add_argument(
        "--judge-cache-dir",
        type=Path,
        default=_default_judge_cache,
        help=f"Disk cache for judge API responses (default: {_default_judge_cache})",
    )
    p.add_argument("--no-judge-cache", action="store_true", help="Disable judge disk cache")
    _default_generation_cache = here_default / "data" / "eval_cache" / "generation"
    p.add_argument(
        "--generation-cache-dir",
        type=Path,
        default=_default_generation_cache,
        help=f"Disk cache for model generation responses (default: {_default_generation_cache})",
    )
    p.add_argument("--no-generation-cache", action="store_true", help="Disable generation disk cache")
    p.add_argument(
        "--platinum-path",
        type=Path,
        default=None,
        help="Platinum JSONL (default: data/platinum/platinum.jsonl under server/)",
    )
    p.add_argument(
        "--bertscore-model",
        default="roberta-large",
        help="HuggingFace model for BERTScore (default: roberta-large)",
    )
    p.add_argument(
        "--bertscore-device",
        default=None,
        help="Device for BERTScore inference, e.g. cuda or cpu (default: auto-detect)",
    )
    p.add_argument(
        "--yes",
        action="store_true",
        help="Skip interactive preflight confirmation (for scripts/CI)",
    )
    args = p.parse_args()
    gen_parallel = min(max(1, int(args.generation_parallel)), MERGED_HF_GENERATION_PARALLEL_MAX)
    run_started = time.monotonic()

    log.phase_start("Setup")
    here = _here()
    exp_dir = _resolve_experiment_dir(args.experiment)
    merged_hf = exp_dir / "artifacts" / "merged-hf"
    if not (merged_hf / "config.json").is_file():
        raise SystemExit(
            f"evaluate: missing merged HuggingFace model at {merged_hf / 'config.json'}. "
            f"Run: ./8-export-merged.zsh {exp_dir}"
        )
    judge_ep = resolve_named_openai_endpoint(args.judge.strip())
    gen_label = generation_model_label(exp_dir)
    log.info(f"experiment={exp_dir.name}")
    log.info(f"merged_hf={merged_hf.resolve()}")
    log.info(
        f"judge endpoint={judge_ep['name']} parallel={judge_ep['parallel']} "
        f"generation_parallel={gen_parallel}"
    )
    prompt_cfg = load_experiment_prompt_config(exp_dir, here=here, label="evaluate")
    dataset_dir = prompt_cfg.dataset_dir
    approach = prompt_cfg.approach
    enable_thinking = prompt_cfg.enable_thinking
    log.info(f"dataset_dir={dataset_dir}")
    log.info(f"approach={approach}")
    log.info(f"enable_thinking={enable_thinking}")

    platinum_path = (
        args.platinum_path.resolve()
        if args.platinum_path is not None
        else default_platinum_path(here)
    )
    platinum = load_platinum(platinum_path)

    splits_to_run: list[tuple[str, list[dict[str, Any]]]] = []
    val_rows = _load_split(dataset_dir, "val")
    if not val_rows:
        raise SystemExit(f"evaluate: val.jsonl not found or empty under {dataset_dir / 'sft'}")
    splits_to_run.append(("val", val_rows))
    if args.include_test:
        test_rows = _load_split(dataset_dir, "test")
        if test_rows:
            splits_to_run.append(("test", test_rows))
        else:
            log.info("evaluate: --include-test set but test.jsonl not found or empty; skipping")

    eval_root = here / "data" / "evaluations"
    paths, run_n = _init_eval_paths(eval_root, exp_dir.name)
    log.info(f"output={paths.eval_dir} (run #{run_n})")

    run_preflight_confirm(
        log=log,
        platinum_path=platinum_path,
        platinum=platinum,
        splits=splits_to_run,
        dataset_dir=dataset_dir,
        exp_name=exp_dir.name,
        auto_yes=bool(args.yes),
    )
    log.phase_done(extra=f"eval_id={paths.eval_dir.name}")

    judge_cache_dir: Path | None = None if args.no_judge_cache else args.judge_cache_dir.resolve()
    generation_cache_dir: Path | None = None if args.no_generation_cache else args.generation_cache_dir.resolve()

    log.phase_start("Dataset build")
    dataset_paths: dict[str, Path] = {}
    eval_datasets: dict[str, list[dict[str, Any]]] = {}
    for split_name, rows in splits_to_run:
        eval_rows = _build_eval_dataset(rows, approach=approach, platinum=platinum)
        eval_datasets[split_name] = eval_rows
        dataset_path = paths.datasets_dir / f"{split_name}.jsonl"
        _write_jsonl(dataset_path, eval_rows)
        dataset_paths[split_name] = dataset_path
        log.info(f"  {split_name}: {len(rows)} raw rows → {len(eval_rows)} eval rows (after platinum exclusions)")
    log.phase_done(extra=f"splits={len(splits_to_run)}")

    log.phase_start("Generation")
    generated_files: dict[str, Path] = {}
    for idx, (split_name, _) in enumerate(splits_to_run, 1):
        gen_out_dir = paths.generations_dir / split_name
        n_rows = len(eval_datasets[split_name])
        log.info(f"[{idx}/{len(splits_to_run)}] generate {split_name} rows={n_rows}")
        out_file = run_generate_batch_merged_hf(
            merged_hf_dir=merged_hf,
            model_name_for_rows=gen_label,
            test_path=dataset_paths[split_name],
            output_dir=gen_out_dir,
            max_tokens=args.max_new_tokens,
            temperature=args.temperature,
            dataset_name=split_name,
            evaluation_id=paths.eval_dir.name,
            progress_label=f"generate:{split_name}",
            progress_every=2,
            platinum_by_ticket=platinum if platinum else None,
            enable_thinking=enable_thinking,
            cache_dir=generation_cache_dir,
            parallel=gen_parallel,
        )
        generated_files[split_name] = out_file
    log.phase_done(extra=f"splits={len(splits_to_run)}")

    log.phase_start("Judging")
    judgment_paths: dict[str, Path] = {}
    for idx, (split_name, _) in enumerate(splits_to_run, 1):
        judge_out = paths.judgments_dir / f"{split_name}.jsonl"
        n_rows = len(eval_datasets[split_name])
        log.info(f"[{idx}/{len(splits_to_run)}] judge {split_name} rows={n_rows}")
        run_judge(
            gen_dir=paths.generations_dir / split_name,
            out_path=judge_out,
            base_url=judge_ep["base_url"],
            api_key=judge_ep["api_key"],
            judge_model=judge_ep["model"],
            max_tokens=args.judge_max_tokens,
            temperature=args.judge_temperature,
            progress_label=f"judge:{split_name}",
            progress_every=25,
            parallel=int(judge_ep["parallel"]),
            cache_dir=judge_cache_dir,
            completion_tokens_param=str(judge_ep.get("completion_tokens_param", "max_tokens")),
            train_base_model=prompt_cfg.base_model,
            train_dataset_dir=prompt_cfg.dataset_dir_rel,
            train_approach=prompt_cfg.approach,
        )
        judgment_paths[split_name] = judge_out
        counts = _counts_from_judgments(judge_out)
        log.info(
            f"[{idx}/{len(splits_to_run)}] {split_name} judge results "
            f"A={counts.get('A', 0)} B={counts.get('B', 0)} TIE={counts.get('TIE', 0)} total={counts.get('total', 0)}"
        )
    log.phase_done(extra=f"splits={len(splits_to_run)}")

    log.phase_start("Metrics (ROUGE + BERTScore)")
    dataset_rows: list[dict[str, Any]] = []
    overall: Counter[str] = Counter()
    for split_name, src_rows in splits_to_run:
        judge_counts = _counts_from_judgments(judgment_paths[split_name])
        overall.update(judge_counts)

        gen_file = generated_files[split_name]
        with gen_file.open("r", encoding="utf-8") as f:
            gen_results: list[dict[str, Any]] = json.load(f)

        split_metrics = compute_metrics_for_generation_results(
            gen_results,
            bertscore_model=args.bertscore_model,
            bertscore_device=args.bertscore_device,
            log_fn=log.info,
        )
        log.info(
            f"{split_name} ROUGE r1={split_metrics['rouge']['rouge1']:.4f} "
            f"r2={split_metrics['rouge']['rouge2']:.4f} "
            f"rL={split_metrics['rouge']['rougeL']:.4f}"
        )
        bs = split_metrics.get("bertscore", {})
        if "error" not in bs:
            log.info(
                f"{split_name} BERTScore P={bs.get('precision', 0):.4f} "
                f"R={bs.get('recall', 0):.4f} "
                f"F1={bs.get('f1', 0):.4f}"
            )
        else:
            log.info(f"{split_name} BERTScore skipped: {bs['error']}")

        pg, sf = _platinum_counts_for_rows(src_rows, platinum)
        dataset_rows.append(
            {
                "name": split_name,
                "rows": len(eval_datasets[split_name]),
                "judge_counts": judge_counts,
                "rouge": split_metrics["rouge"],
                "bertscore": split_metrics.get("bertscore", {}),
                "platinum_gold_rows": pg,
                "sft_gold_rows": sf,
            }
        )
    log.phase_done()

    metrics = {
        "schema_version": 3,
        "overall_judge_counts": {
            "A": int(overall.get("A", 0)),
            "B": int(overall.get("B", 0)),
            "TIE": int(overall.get("TIE", 0)),
            "total": int(overall.get("total", 0)),
        },
        "platinum": {
            "path": str(platinum_path.resolve()),
            "rows_loaded": len(platinum),
        },
        "datasets": dataset_rows,
    }
    (paths.eval_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    manifest = {
        "schema_version": 3,
        "evaluation_id": paths.eval_dir.name,
        "run_n": run_n,
        "experiment": exp_dir.name,
        "experiment_dir": str(exp_dir),
        "dataset_dir": str(dataset_dir),
        "policy": "val_set",
        "splits_evaluated": [s for s, _ in splits_to_run],
        "approach": approach,
        "merged_hf_dir": str(merged_hf.resolve()),
        "generation_model": gen_label,
        "judge": judge_ep["name"],
        "judge_model": judge_ep["model"],
        "generation": {
            "max_new_tokens": args.max_new_tokens,
            "temperature": args.temperature,
            "parallel": gen_parallel,
            "repetition_penalty": MERGED_HF_REPETITION_PENALTY_DEFAULT,
            "top_p": MERGED_HF_TOP_P_DEFAULT,
            "enable_thinking": enable_thinking,
        },
        "judge_request": {
            "max_tokens": args.judge_max_tokens,
            "temperature": args.judge_temperature,
            "parallel": int(judge_ep["parallel"]),
        },
        "judge_cache": {
            "enabled": judge_cache_dir is not None,
            "dir": str(judge_cache_dir) if judge_cache_dir is not None else None,
        },
        "generation_cache": {
            "enabled": generation_cache_dir is not None,
            "dir": str(generation_cache_dir) if generation_cache_dir is not None else None,
        },
        "metrics_config": {
            "bertscore_model": args.bertscore_model,
            "bertscore_device": args.bertscore_device,
        },
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config_hash_sha256": hashlib.sha256(
            (exp_dir / "training_config.yaml").read_bytes()
        ).hexdigest(),
        "training_config": yaml.safe_load(
            (exp_dir / "training_config.yaml").read_text(encoding="utf-8")
        ) or {},
        "platinum": {
            "path": str(platinum_path.resolve()),
            "rows_loaded": len(platinum),
        },
    }
    (paths.eval_dir / "evaluation_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    log.phase_start("Reports")
    write_evaluation_html(
        out_path=paths.eval_dir / "evaluation.html",
        manifest=manifest,
        metrics=metrics,
        dataset_rows=dataset_rows,
    )
    log.phase_done(extra="html+json")

    log.info("Stage10 summary")
    for d in dataset_rows:
        name = str(d.get("name", "dataset"))
        rows = int(d.get("rows", 0))
        jc = d.get("judge_counts") if isinstance(d.get("judge_counts"), dict) else {}
        r = d.get("rouge") if isinstance(d.get("rouge"), dict) else {}
        bs = d.get("bertscore") if isinstance(d.get("bertscore"), dict) else {}
        bs_f1 = bs.get("f1", "n/a") if "error" not in bs else "err"
        log.info(
            f"  - {name}: rows={rows} "
            f"A={int(jc.get('A', 0))} B={int(jc.get('B', 0))} TIE={int(jc.get('TIE', 0))} "
            f"rougeL={r.get('rougeL', 'n/a')} bertscore_f1={bs_f1}"
        )
    log.info(f"output={paths.eval_dir}")
    total_secs = int(max(0.0, time.monotonic() - run_started))
    mm, ss = divmod(total_secs, 60)
    hh, mm = divmod(mm, 60)
    log.info(f"total_elapsed={hh:02d}:{mm:02d}:{ss:02d}")
    log.info(f"evaluate: wrote {paths.eval_dir}")


if __name__ == "__main__":
    main()
