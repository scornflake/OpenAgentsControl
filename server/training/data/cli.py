from __future__ import annotations

import argparse
import sys
from pathlib import Path

from training.data import __version__
from training.data.export_sft import parse_as_of_cli, run_export_sft
from training.data.select_answers import run_select_answers
from training.data.split_ndjson import run_split_ndjson
from training.data.visualize_experiment import run_visualize_experiment


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m training.data",
        description="Dataset utilities: NDJSON split (stage 3), answer selection (stage 4), SFT export (post–stage 4), and experiment HTML reports.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser(
        "split",
        help="Stage 3: split stage-2 NDJSON into train, validation, and test NDJSON files (deterministic hash by ticket id)",
    )
    sp.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Input NDJSON (one ticket object per line), e.g. data/processed/tickets.ndjson",
    )
    sp.add_argument(
        "--out-train",
        type=Path,
        default=Path("data/processed/train.ndjson"),
        help="Output path for training shard (default: data/processed/train.ndjson)",
    )
    sp.add_argument(
        "--out-val",
        type=Path,
        default=Path("data/processed/val.ndjson"),
        help="Output path for validation shard (default: data/processed/val.ndjson)",
    )
    sp.add_argument(
        "--out-test",
        type=Path,
        default=Path("data/processed/test.ndjson"),
        help="Output path for test shard (default: data/processed/test.ndjson)",
    )
    sp.add_argument(
        "--seed",
        default="support-trainer",
        help="String mixed into the hash for reproducible splits (default: support-trainer)",
    )
    sp.add_argument(
        "--train-ratio",
        type=float,
        default=0.8,
        metavar="F",
        help="Fraction of tickets for training (default: 0.8)",
    )
    sp.add_argument(
        "--val-ratio",
        type=float,
        default=0.1,
        metavar="F",
        help="Fraction for validation (default: 0.1)",
    )
    sp.add_argument(
        "--test-ratio",
        type=float,
        default=0.1,
        metavar="F",
        help="Fraction for test (default: 0.1)",
    )
    sp.set_defaults(_run=_run_split)

    # -- select-answers (stage 4) -------------------------------------------
    sa = sub.add_parser(
        "select-answers",
        help="Stage 4: LLM-assisted selection of the best agent answer per ticket",
    )
    sa.add_argument(
        "--config",
        type=Path,
        default=Path("config/answer_selection.yaml"),
        help="Path to answer-selection config YAML (default: config/answer_selection.yaml)",
    )
    sa.add_argument(
        "--dry-run",
        action="store_true",
        help="Show ticket counts and experiment path without loading the LLM or processing",
    )
    sa.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help="Process at most N unmapped tickets this run (for manual testing; omit for full corpus)",
    )
    sa.add_argument(
        "--skip-llm-probe",
        action="store_true",
        help="Skip the pre-flight smoke inference after loading the LLM (not recommended)",
    )
    sa.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable the tqdm progress bar (plain log output only)",
    )
    sa.set_defaults(_run=_run_select_answers)

    ve = sub.add_parser(
        "visualize-experiment",
        help="Render answers.jsonl + tickets NDJSON as a static Tailwind HTML report",
    )
    ve.add_argument(
        "--experiment-dir",
        type=Path,
        required=True,
        help="Experiment folder containing answers.jsonl and config.yaml (e.g. data/experiments/baseline-qwen35)",
    )
    ve.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output HTML path (default: <experiment-dir>/report.html)",
    )
    ve.add_argument(
        "--tickets",
        type=Path,
        default=None,
        help="Override path to tickets NDJSON (default: config.yaml 'input')",
    )
    ve.add_argument(
        "--no-metadata",
        action="store_true",
        help="Omit confidence/source/model badges and reasoning block",
    )
    ve.add_argument(
        "--hide-confidence",
        action="append",
        default=None,
        metavar="LEVEL",
        help="Omit answer rows with this confidence (repeatable; case-insensitive). In-page filters still apply to emitted rows.",
    )
    ve.add_argument(
        "--hide-source",
        action="append",
        default=None,
        metavar="LABEL",
        help="Omit answer rows with this source label (repeatable; case-insensitive), e.g. --hide-source llm",
    )
    ve.add_argument(
        "--zendesk-subdomain",
        default=None,
        metavar="SUBDOMAIN",
        help="Zendesk subdomain for agent ticket links when ticket URL is missing (overrides config and ZENDESK_SUBDOMAIN)",
    )
    ve.add_argument(
        "--last",
        default=None,
        metavar="DUR",
        help=(
            "Restrict the report to the most recent duration of answer-linked tickets by ticket.created_at "
            "(e.g. 6m, 1y, 14d, 2w). Anchored to latest created_at in answers.jsonl; ignores config date_window."
        ),
    )
    ve.set_defaults(_run=_run_visualize_experiment_cli)

    ex = sub.add_parser(
        "export-sft",
        help="After stage 4: join tickets + answers.jsonl → train/val/test messages JSONL (Approach A or B)",
    )
    ex.add_argument(
        "--experiment-dir",
        type=Path,
        required=True,
        help="Experiment folder with answers.jsonl and config.yaml (e.g. data/experiments/baseline-qwen35-s)",
    )
    ex.add_argument(
        "--config",
        type=Path,
        default=None,
        help="SFT export YAML (default: config/sft_export.yaml)",
    )
    ex.add_argument(
        "--approach",
        choices=("A", "B"),
        default="A",
        help="A = full-thread user prompt; B = ticket_summary-conditioned (default: A)",
    )
    ex.add_argument(
        "--answered-only",
        action="store_true",
        help="Include only answered==true rows (Approach B D+ style)",
    )
    ex.add_argument(
        "--split",
        dest="split_mode",
        choices=("hash", "temporal"),
        default="temporal",
        help="hash = deterministic by ticket id; temporal = sort by ticket.created_at then slice (default: temporal)",
    )
    ex.add_argument(
        "--seed",
        default="support-trainer",
        help="Seed for hash split (default: support-trainer)",
    )
    ex.add_argument(
        "--train-ratio",
        type=float,
        default=0.85,
        metavar="F",
    )
    ex.add_argument(
        "--val-ratio",
        type=float,
        default=0.10,
        metavar="F",
    )
    ex.add_argument(
        "--test-ratio",
        type=float,
        default=0.05,
        metavar="F",
    )
    ex.add_argument(
        "--as-of",
        default=None,
        metavar="DATE_OR_DT",
        help="UTC cutoff: exclude tickets with ticket.created_at after this instant (date YYYY-MM-DD = end of that UTC day)",
    )
    ex.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (default: <experiment-dir>/sft)",
    )
    ex.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Working directory for resolving relative paths in configs (default: current directory)",
    )
    ex.set_defaults(_run=_run_export_sft)

    return p


def _run_split(args: argparse.Namespace) -> int:
    return run_split_ndjson(
        input_path=args.input,
        out_train=args.out_train,
        out_val=args.out_val,
        out_test=args.out_test,
        seed=args.seed,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
    )


def _run_select_answers(args: argparse.Namespace) -> int:
    return run_select_answers(
        config_path=args.config,
        dry_run=args.dry_run,
        limit=args.limit,
        skip_llm_probe=args.skip_llm_probe,
        no_progress=args.no_progress,
    )


def _run_visualize_experiment_cli(args: argparse.Namespace) -> int:
    return run_visualize_experiment(
        experiment_dir=args.experiment_dir,
        out_path=args.out,
        tickets_path=args.tickets,
        no_metadata=args.no_metadata,
        hide_confidence=args.hide_confidence,
        hide_source=args.hide_source,
        zendesk_subdomain=args.zendesk_subdomain,
        last=args.last,
    )


def _run_export_sft(args: argparse.Namespace) -> int:
    as_of = parse_as_of_cli(args.as_of)
    return run_export_sft(
        experiment_dir=args.experiment_dir,
        sft_config_path=args.config,
        approach=args.approach,
        answered_only=args.answered_only,
        split_mode=args.split_mode,
        seed=args.seed,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        as_of=as_of,
        out_dir=args.out_dir,
        base_dir=args.base_dir,
    )


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)
    fn = getattr(args, "_run", None)
    if fn is None:
        parser.print_help()
        return 2
    return int(fn(args))


if __name__ == "__main__":
    raise SystemExit(main())
