from __future__ import annotations

import argparse
import sys

from training.zendesk import __version__
from training.zendesk.list_agents import run_list_agents
from training.zendesk.pull import run_pull
from training.zendesk.to_ndjson import run_to_ndjson


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m training.zendesk",
        description=(
            "Zendesk ingest: pull raw tickets + comments, convert to NDJSON (stage 2), "
            "or list agent/admin users for zendesk_author_ids.yaml."
        ),
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    pull = sub.add_parser("pull", help="Stage 1: incremental export to data/raw_zendesk/{id}.json")
    pull.add_argument(
        "--data-dir",
        default="data/raw_zendesk",
        help="Directory for per-ticket JSON and sync_state.json (default: data/raw_zendesk)",
    )
    pull.add_argument(
        "--since-id",
        type=int,
        dest="since_id",
        metavar="TICKET_ID",
        help=(
            "Zendesk numeric ticket id: fetch that ticket, use its updated_at as incremental "
            "start_time (Unix seconds UTC), then run incremental export and overwrite matching files."
        ),
    )
    pull.add_argument(
        "--dry-run",
        action="store_true",
        help="Print incremental pages only; do not write ticket files or sync_state.json",
    )
    pull.add_argument(
        "--reset-state",
        action="store_true",
        help="Delete sync_state.json before run (does not delete ticket JSON files)",
    )
    pull.add_argument(
        "--next-one",
        action="store_true",
        help="Write only the first ticket from the incremental stream (same as --limit 1; for eyeball testing)",
    )
    pull.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help="Stop after writing N tickets from the stream (default: no limit). Shows a progress bar unless --no-progress. Use 1 or --next-one for a single sample.",
    )
    pull.add_argument(
        "--progress",
        action="store_true",
        help="Show a ticket progress bar for unlimited pulls (no --limit); off by default for large backfills",
    )
    pull.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable the progress bar (for --limit / --next-one, bar is on by default)",
    )
    pull.add_argument(
        "--clear-all",
        action="store_true",
        help="Delete sync_state.json and all per-ticket *.json in --data-dir, then exit (no API calls). Requires --yes.",
    )
    pull.add_argument(
        "--yes",
        action="store_true",
        help="Confirm destructive operations (--clear-all)",
    )
    pull.add_argument(
        "--concurrency",
        type=int,
        default=6,
        metavar="N",
        help=(
            "Max concurrent ticket comment fetches per incremental page (default: 6). "
            "Incremental export stays serial; rate limits are enforced via response headers and 429."
        ),
    )
    pull.set_defaults(_run=lambda a: run_pull(a))

    ndj = sub.add_parser(
        "to-ndjson",
        help="Stage 2: per-ticket raw JSON under --data-dir to one NDJSON file",
    )
    ndj.add_argument(
        "--data-dir",
        default="data/raw_zendesk",
        help="Input directory with per-ticket JSON",
    )
    ndj.add_argument(
        "--output",
        default="data/processed/tickets.ndjson",
        help="Output NDJSON path (default: data/processed/tickets.ndjson)",
    )
    ndj.add_argument(
        "--full",
        action="store_true",
        help="Write full per-ticket JSON (no YAML projection); ignores --fields-config",
    )
    ndj.add_argument(
        "--fields-config",
        default="config/zendesk_export_fields.yaml",
        help="YAML field whitelist (default: config/zendesk_export_fields.yaml); ignored with --full",
    )
    ndj.add_argument(
        "--strict",
        action="store_true",
        help=(
            "Fail if any ticket would be skipped as spam/scrubbed or oversized (default: skip with stderr log)"
        ),
    )
    ndj.add_argument(
        "--authors-config",
        default="config/zendesk_author_ids.yaml",
        help="YAML mapping author_id -> display name (default: config/zendesk_author_ids.yaml)",
    )
    ndj.add_argument(
        "--validate-agent-authors",
        action="store_true",
        help=(
            "Require every non-requester comment author_id to appear in --authors-config "
            "(needs ticket.requester_id as int)"
        ),
    )
    ndj.add_argument(
        "--body-strip-config",
        default="config/zendesk_body_strip.yaml",
        help="YAML rules for signature/trailer stripping on description and comment bodies (default: config/zendesk_body_strip.yaml); ignored with --full",
    )
    ndj.add_argument(
        "--body-strip-verbose",
        action="store_true",
        help="Log each strip to stderr (ticket id, field, rule)",
    )
    ndj.add_argument(
        "--max-field-tokens",
        type=int,
        default=16384,
        metavar="N",
        help=(
            "Skip tickets where ticket.description or any comment body exceeds N tokens "
            "(tiktoken o200k_base). 0 disables (default: 16384)."
        ),
    )
    ndj.set_defaults(_run=lambda a: run_to_ndjson(a))

    agents = sub.add_parser(
        "list-agents",
        help=(
            "Print agent and admin user ids and names (paste into config/zendesk_author_ids.yaml); "
            "includes deleted/deactivated (active=false) unless --active-only"
        ),
    )
    agents.add_argument(
        "--active-only",
        action="store_true",
        help="Only list users with active=true (excludes deleted/deactivated Zendesk users)",
    )
    agents.set_defaults(_run=lambda a: run_list_agents(a))

    return p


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
