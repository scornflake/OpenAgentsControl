from __future__ import annotations

import argparse
import sys
from pathlib import Path

from training.data import __version__
from training.data.compare_processed import run_compare_processed
from training.data.export_sft import parse_as_of_cli, run_export_sft
from training.data.export_unsloth_data import DEFAULT_CONVERSATION_SYSTEM_PROMPT, run_export_unsloth_data
from training.data.filter_oversized_processed import run_filter_oversized_processed
from training.data.strip_dropped_answers import run_strip_dropped_answers
from training.data.select_answers import run_select_answers
from training.data.visualize_experiment import run_visualize_experiment


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m training.data",
        description="Dataset utilities: answer selection / ingest, SFT export (sharegpt.jsonl → splits), oversized filtering, and experiment HTML reports.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    # -- select-answers (stage 3) -------------------------------------------
    sa = sub.add_parser(
        "select-answers",
        help="Stage 3: LLM-assisted selection of the best agent answer per ticket",
    )
    sa.add_argument(
        "--config",
        type=Path,
        default=Path("config/configuration.yaml"),
        help=(
            "Path to dataset configuration.yaml (default: config/configuration.yaml). "
            "Must have schema_version: 2 and an approach field (multi-turn | summarize)."
        ),
    )
    sa.add_argument(
        "--clean",
        action="store_true",
        help=(
            "Delete derived outputs under data/datasets/<experiment>/: sharegpt.jsonl, "
            "stage_2_audit.jsonl, parse_failures.jsonl, experiment_summary.md, legacy "
            "answers.jsonl if present, and sft/. Does not remove configuration.yaml or prompts."
        ),
    )
    sa.add_argument(
        "--yes",
        action="store_true",
        help="With --clean, skip confirmation (non-interactive safe)",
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
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder containing answers.jsonl and answer-selection config YAML (e.g. data/datasets/<dataset-id>)",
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
        help="Override path to tickets NDJSON (default: experiment config 'input')",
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
        help="After ingest: read sharegpt.jsonl + tickets → filter/split → train/val/test SFT JSONL (HF messages)",
    )
    ex.add_argument(
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder with sharegpt.jsonl and configuration.yaml (e.g. data/datasets/<dataset-id>)",
    )
    ex.add_argument(
        "--config",
        type=Path,
        default=None,
        help="SFT export YAML (default: config/sft_export.yaml)",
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
    ex.add_argument(
        "--platinum-path",
        type=Path,
        default=None,
        metavar="PATH",
        help=(
            "Platinum JSONL: override assistant_target per ticket_id (default: data/platinum/platinum.jsonl under --base-dir)"
        ),
    )
    ex.add_argument(
        "--min-quality",
        dest="min_quality",
        choices=("high", "med", "low"),
        default="med",
        help="Minimum question_quality tier to include: high, med, or low (default: med — trains on high and med)",
    )
    ex.set_defaults(_run=_run_export_sft)

    eu = sub.add_parser(
        "export-unsloth-data",
        help="Stage 3: join answers.jsonl + tickets NDJSON into unsloth-data.jsonl",
    )
    eu.add_argument(
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder with answers.jsonl and answer-selection config YAML (e.g. data/datasets/<dataset-id>)",
    )
    eu.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output JSONL path (default: <dataset-dir>/unsloth-data.jsonl)",
    )
    eu.add_argument(
        "--conversations",
        action="store_true",
        help="Export ShareGPT-style conversations (system + human/gpt turns through selected comment_idx)",
    )
    eu.add_argument(
        "--conversation-system-prompt",
        default=DEFAULT_CONVERSATION_SYSTEM_PROMPT,
        help=(
            "System prompt used in --conversations mode "
            f"(default: {DEFAULT_CONVERSATION_SYSTEM_PROMPT})"
        ),
    )
    eu_grp = eu.add_mutually_exclusive_group(required=True)
    eu_grp.add_argument(
        "--answered",
        dest="answered_only",
        action="store_const",
        const=True,
        help="Export only rows with answered=true (truthy)",
    )
    eu_grp.add_argument(
        "--unanswered",
        dest="answered_only",
        action="store_const",
        const=False,
        help="Export only rows with answered=false (falsy)",
    )
    eu.set_defaults(_run=_run_export_unsloth_data)

    fo = sub.add_parser(
        "filter-oversized-processed",
        help=(
            "Drop tickets over --max-field-tokens from tickets.ndjson and matching rows from "
            "dataset answers.jsonl (no LLM; rerun export-sft / openai-finetune after)"
        ),
    )
    fo.add_argument(
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder (e.g. data/datasets/openai-4o)",
    )
    fo.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Working directory for resolving tickets path (default: .)",
    )
    fo.add_argument(
        "--tickets",
        type=Path,
        default=None,
        help="Override tickets NDJSON path (default: answer_selection input)",
    )
    fo.add_argument(
        "--max-field-tokens",
        type=int,
        default=16384,
        metavar="N",
        help="Per-field token ceiling (default: 16384)",
    )
    fo.add_argument(
        "--dry-run",
        action="store_true",
        help="Print drops only; do not write files",
    )
    fo.add_argument(
        "--no-backup",
        action="store_true",
        help="Do not write .bak before overwriting",
    )
    fo.set_defaults(_run=_run_filter_oversized_processed_cli)

    sd = sub.add_parser(
        "strip-dropped-answers",
        help=(
            "Drop answers.jsonl rows whose ticket_id is not in the tickets NDJSON "
            "(after regenerating tickets; re-run export-sft / export-unsloth-data without stage 3)"
        ),
    )
    sd.add_argument(
        "--dataset-dir",
        type=Path,
        required=True,
        help="Processed dataset folder (e.g. data/datasets/openai-54mini) with answers.jsonl",
    )
    sd.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Working directory for resolving tickets path from config (default: .)",
    )
    sd.add_argument(
        "--tickets",
        type=Path,
        default=None,
        help="Override tickets NDJSON path (default: answer_selection.yaml input)",
    )
    sd.add_argument(
        "--dry-run",
        action="store_true",
        help="Print counts only; do not write answers.jsonl",
    )
    sd.add_argument(
        "--no-backup",
        action="store_true",
        help="Do not write answers.jsonl.bak before overwriting",
    )
    sd.set_defaults(_run=_run_strip_dropped_answers_cli)

    cp = sub.add_parser(
        "compare-processed",
        help="Stage 4: compare two processed datasets (answers.jsonl) and write an HTML diff report",
    )
    cp.add_argument(
        "--left-dir",
        type=Path,
        required=True,
        help="Left processed dataset folder (e.g. data/datasets/openai-4o)",
    )
    cp.add_argument(
        "--right-dir",
        type=Path,
        required=True,
        help="Right processed dataset folder (e.g. data/datasets/openai-54mini)",
    )
    cp.add_argument(
        "--left-label",
        default=None,
        help="Display label for left dataset (default: left folder name)",
    )
    cp.add_argument(
        "--right-label",
        default=None,
        help="Display label for right dataset (default: right folder name)",
    )
    cp.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output report path (default: <left-dir>/compare_<right-label>.html)",
    )
    cp.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Working directory for resolving configs when sft/export_manifest.json is absent (default: .)",
    )
    cp.add_argument(
        "--no-token-breakdown",
        action="store_true",
        help="Skip proposed SFT token estimates (Approach A/B vs export-sft row filters)",
    )
    cp.add_argument(
        "--answered-only",
        action="store_true",
        help="When no sft/export_manifest.json: include only answered==true rows (matches export-sft --answered-only)",
    )
    cp.set_defaults(_run=_run_compare_processed_cli)

    return p


def _run_select_answers(args: argparse.Namespace) -> int:
    return run_select_answers(
        config_path=args.config,
        dry_run=args.dry_run,
        limit=args.limit,
        skip_llm_probe=args.skip_llm_probe,
        no_progress=args.no_progress,
        clean=args.clean,
        yes=args.yes,
    )


def _run_visualize_experiment_cli(args: argparse.Namespace) -> int:
    return run_visualize_experiment(
        dataset_dir=args.dataset_dir,
        out_path=args.out,
        tickets_path=args.tickets,
        no_metadata=args.no_metadata,
        hide_confidence=args.hide_confidence,
        hide_source=args.hide_source,
        zendesk_subdomain=args.zendesk_subdomain,
        last=args.last,
    )


def _run_filter_oversized_processed_cli(args: argparse.Namespace) -> int:
    return run_filter_oversized_processed(
        dataset_dir=args.dataset_dir,
        base_dir=args.base_dir,
        tickets_path=args.tickets,
        max_field_tokens=args.max_field_tokens,
        dry_run=args.dry_run,
        no_backup=args.no_backup,
    )


def _run_strip_dropped_answers_cli(args: argparse.Namespace) -> int:
    return run_strip_dropped_answers(
        dataset_dir=args.dataset_dir,
        base_dir=args.base_dir,
        tickets_path=args.tickets,
        dry_run=args.dry_run,
        no_backup=args.no_backup,
    )


def _run_export_sft(args: argparse.Namespace) -> int:
    as_of = parse_as_of_cli(args.as_of)
    return run_export_sft(
        dataset_dir=args.dataset_dir,
        sft_config_path=args.config,
        answered_only=args.answered_only,
        split_mode=args.split_mode,
        seed=args.seed,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        as_of=as_of,
        out_dir=args.out_dir,
        base_dir=args.base_dir,
        platinum_path=args.platinum_path,
        min_quality=args.min_quality,
    )


def _run_export_unsloth_data(args: argparse.Namespace) -> int:
    return run_export_unsloth_data(
        dataset_dir=args.dataset_dir,
        answered_only=args.answered_only,
        out_path=args.out,
        conversations=args.conversations,
        conversation_system_prompt=args.conversation_system_prompt,
    )


def _run_compare_processed_cli(args: argparse.Namespace) -> int:
    return run_compare_processed(
        left_dir=args.left_dir,
        right_dir=args.right_dir,
        left_label=args.left_label,
        right_label=args.right_label,
        out_path=args.out,
        base_dir=args.base_dir,
        no_token_breakdown=args.no_token_breakdown,
        answered_only_no_manifest=args.answered_only,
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
