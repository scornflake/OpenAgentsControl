from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tqdm import tqdm

from training.zendesk.client import ZendeskAsyncClient
from training.zendesk.config import ZendeskConfig, print_zendesk_connection_banner
from training.zendesk.spam import should_skip_ticket
from training.zendesk.state import SyncState
from training.zendesk.timefmt import format_start_time_line, zendesk_iso_to_unix_seconds

# Zendesk incremental export: ~10 requests/minute for these endpoints.
_INCREMENTAL_MIN_INTERVAL_SEC = 6.5


def _now_unix() -> int:
    return int(time.time())


def _clamp_start_time(unix_sec: int) -> int:
    """API requires start_time more than ~1 minute in the past."""
    latest = _now_unix() - 120
    return min(unix_sec, latest)


def _incremental_cursor_unix_for_ticket(t: dict[str, Any]) -> int:
    """
    Unix seconds aligned with Zendesk incremental export ordering.

    Prefer generated_timestamp (matches incremental cursor / end_time); fall back to updated_at.
    """
    gt = t.get("generated_timestamp")
    if isinstance(gt, int):
        return gt
    updated = t.get("updated_at")
    if not updated:
        raise ValueError(f"Ticket {t.get('id')} has no generated_timestamp or updated_at")
    return zendesk_iso_to_unix_seconds(str(updated))


def _parse_resume_skip_ids(loaded: dict[str, Any] | None) -> set[int]:
    """Ticket ids already written at the current incremental start_time (see incremental_resume_skip_ids)."""
    if not loaded:
        return set()
    out: set[int] = set()
    raw_list = loaded.get("incremental_resume_skip_ids")
    if isinstance(raw_list, list):
        for x in raw_list:
            if isinstance(x, int):
                out.add(x)
            elif isinstance(x, str) and x.strip().isdigit():
                out.add(int(x.strip()))
    legacy = loaded.get("incremental_resume_skip_ticket_id")
    if isinstance(legacy, int):
        out.add(legacy)
    elif isinstance(legacy, str) and legacy.strip().isdigit():
        out.add(int(legacy.strip()))
    return out


def _default_initial_start_time() -> int:
    env = os.environ.get("ZENDESK_INITIAL_START_TIME", "").strip()
    if env.isdigit():
        return int(env)
    # Default: 10 years lookback for first full backfill.
    return _now_unix() - 86400 * 365 * 10


async def _resolve_start_time_from_since_id(
    client: ZendeskAsyncClient, ticket_id: int
) -> tuple[int, str]:
    body = await client.get_ticket(ticket_id)
    ticket = body.get("ticket") or body
    updated = ticket.get("updated_at")
    if not updated:
        raise ValueError(f"Ticket {ticket_id} has no updated_at")
    unix_sec = zendesk_iso_to_unix_seconds(str(updated))
    return unix_sec, str(updated)


def _clear_all_local(data_dir: Path, *, confirmed: bool) -> int:
    """Remove sync_state.json and numeric ticket JSON files. No Zendesk calls."""
    if not confirmed:
        print("Refusing --clear-all without --yes.")
        return 2
    data_dir.mkdir(parents=True, exist_ok=True)
    state = data_dir / "sync_state.json"
    if state.is_file():
        state.unlink()
        print(f"Removed {state}")
    ticket_re = re.compile(r"^\d+\.json$")
    removed = 0
    for p in data_dir.iterdir():
        if p.is_file() and ticket_re.match(p.name):
            p.unlink()
            removed += 1
    print(f"Removed {removed} per-ticket JSON file(s) under {data_dir}")
    return 0


def _write_ticket_file(
    raw_dir: Path,
    ticket: dict[str, Any],
    comments: list[dict[str, Any]],
) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    tid = int(ticket["id"])
    path = raw_dir / f"{tid}.json"
    record = {
        "ticket": ticket,
        "comments": comments,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source": "zendesk",
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")


async def _fetch_comments_for_tickets(
    client: ZendeskAsyncClient,
    tickets: list[dict[str, Any]],
    concurrency: int,
):
    """Yield ``(ticket, comments, error_or_None)`` as each ticket completes."""
    sem = asyncio.Semaphore(max(1, concurrency))

    async def one(
        t: dict[str, Any],
    ) -> tuple[dict[str, Any], list[dict[str, Any]], Exception | None]:
        async with sem:
            try:
                comments = await client.list_comments(int(t["id"]))
                return t, comments, None
            except Exception as e:
                return t, [], e

    tasks = [asyncio.ensure_future(one(t)) for t in tickets]
    for fut in asyncio.as_completed(tasks):
        yield await fut


async def _run_pull_async(args: argparse.Namespace) -> int:
    data_dir = Path(args.data_dir)
    raw_dir = data_dir
    state_path = data_dir / "sync_state.json"
    state_store = SyncState(state_path)

    if getattr(args, "clear_all", False):
        return _clear_all_local(data_dir, confirmed=bool(getattr(args, "yes", False)))

    max_tickets: int | None = getattr(args, "limit", None)
    if getattr(args, "next_one", False):
        max_tickets = 1
    if max_tickets is not None and max_tickets < 1:
        print("--limit must be at least 1")
        return 2

    concurrency = int(getattr(args, "concurrency", 6) or 6)
    if concurrency < 1:
        print("--concurrency must be at least 1")
        return 2

    cfg = ZendeskConfig.from_env()
    print_zendesk_connection_banner(cfg)

    if args.reset_state and not args.dry_run:
        if state_path.is_file():
            state_path.unlink()
        print("Removed sync state file (reset).")

    async with ZendeskAsyncClient(cfg) as client:
        loaded_state: dict[str, Any] | None = None
        since_note = ""
        if args.since_id is not None:
            unix_from_ticket, iso_raw = await _resolve_start_time_from_since_id(
                client, args.since_id
            )
            start_time = _clamp_start_time(unix_from_ticket)
            since_note = (
                f" (--since_id={args.since_id}: ticket updated_at={iso_raw} "
                f"-> start_time {unix_from_ticket}, clamped for API to {start_time})"
            )
        else:
            loaded_state = state_store.load()
            if loaded_state and "next_start_time_unix" in loaded_state:
                start_time = int(loaded_state["next_start_time_unix"])
            else:
                start_time = _default_initial_start_time()
            start_time = _clamp_start_time(start_time)

        resume_skip_ids = _parse_resume_skip_ids(loaded_state)

        print(format_start_time_line(start_time, "start_time for this run") + since_note, flush=True)

        bounded = max_tickets is not None
        want_progress = (not getattr(args, "no_progress", False)) and (
            bounded or getattr(args, "progress", False)
        )
        pbar: tqdm | None = None
        if want_progress:
            pbar = tqdm(
                total=max_tickets if bounded else None,
                unit="ticket",
                desc="Zendesk pull",
                leave=True,
            )

        next_url: str | None = None
        current_start = start_time
        pages = 0
        tickets_written = 0
        ignored_spam_scrubbed = 0
        comment_errors_total = 0
        stopped_for_limit = False
        last_end_time: int | None = None
        last_end_of_stream = True
        last_next_page: str | None = None
        last_written_ticket: dict[str, Any] | None = None

        try:
            while True:
                if max_tickets is not None and tickets_written >= max_tickets:
                    break

                if pages > 0:
                    await asyncio.sleep(_INCREMENTAL_MIN_INTERVAL_SEC)
                if next_url:
                    body = await client.incremental_tickets_page_url(next_url)
                else:
                    body = await client.incremental_tickets_page(current_start)

                pages += 1
                raw_tickets = body.get("tickets") or []
                tickets = list(raw_tickets)
                # Same Unix second can include many tickets; API order is not necessarily by id.
                # Drop any ticket ids we've already written at this start_time (tracked in state).
                if resume_skip_ids and next_url is None and tickets:
                    removed_ids = sorted(
                        int(t["id"]) for t in tickets if int(t["id"]) in resume_skip_ids
                    )
                    if removed_ids:
                        print(
                            "  (resume) skipping ticket id(s) already written at this incremental cursor "
                            f"(same start_time bucket): {removed_ids}"
                        )
                    tickets = [t for t in tickets if int(t["id"]) not in resume_skip_ids]
                last_end_time = body.get("end_time")
                last_end_of_stream = bool(body.get("end_of_stream", True))
                next_page = body.get("next_page")
                last_next_page = next_page if isinstance(next_page, str) else None

                processed_in_page = 0
                skipped_spam_on_page = 0
                batch: list[dict[str, Any]] = []
                for t in tickets:
                    if max_tickets is not None and tickets_written + len(batch) >= max_tickets:
                        stopped_for_limit = True
                        break
                    if should_skip_ticket(t):
                        skipped_spam_on_page += 1
                        continue
                    batch.append(t)
                ignored_spam_scrubbed += skipped_spam_on_page
                if skipped_spam_on_page:
                    print(
                        f"  ignored {skipped_spam_on_page} spam/scrubbed ticket(s) on this page "
                        "(no comments fetched)"
                    )

                if args.dry_run:
                    for t in batch:
                        tid = int(t["id"])
                        print(f"  [dry-run] would fetch comments and write {tid}.json")
                        tickets_written += 1
                        processed_in_page += 1
                        last_written_ticket = t
                        if pbar is not None:
                            pbar.update(1)
                            pbar.set_postfix_str(f"id={tid}", refresh=False)
                        if max_tickets is not None and tickets_written >= max_tickets:
                            stopped_for_limit = True
                elif batch:
                    page_errors = 0
                    async for t, comments, err in _fetch_comments_for_tickets(
                        client, batch, concurrency
                    ):
                        processed_in_page += 1
                        if err is not None:
                            page_errors += 1
                            print(
                                f"  WARNING: failed to fetch comments for ticket "
                                f"{t.get('id')}: {err}",
                                flush=True,
                            )
                            continue
                        tid = int(t["id"])
                        _write_ticket_file(raw_dir, t, comments)
                        cursor = _incremental_cursor_unix_for_ticket(t)
                        if (
                            last_written_ticket is None
                            or cursor > _incremental_cursor_unix_for_ticket(last_written_ticket)
                        ):
                            last_written_ticket = t
                        tickets_written += 1
                        if pbar is not None:
                            pbar.update(1)
                            pbar.set_postfix_str(f"id={tid}", refresh=False)
                        elif tickets_written % 50 == 0:
                            print(f"  ... wrote {tickets_written} tickets so far")
                        if max_tickets is not None and tickets_written >= max_tickets:
                            stopped_for_limit = True
                            break
                    comment_errors_total += page_errors
                    if page_errors:
                        print(
                            f"  {page_errors} ticket(s) had comment fetch errors on this page"
                        )

                if stopped_for_limit:
                    skipped_same_page = len(raw_tickets) - processed_in_page
                    more_pages = bool(last_next_page)
                    ticket_cursor_for_note = (
                        not args.dry_run
                        and max_tickets is not None
                        and tickets_written > 0
                        and last_written_ticket is not None
                    )
                    if skipped_same_page > 0 or more_pages:
                        if ticket_cursor_for_note:
                            print(
                                "NOTE: --limit / --next-one stopped early. "
                                f"{skipped_same_page} ticket(s) on this incremental page were not written in this run; "
                                "sync state uses the last written ticket's incremental cursor so the next run can "
                                "continue with the rest of this page."
                                + (
                                    " Further incremental pages were not fetched in this run."
                                    if more_pages
                                    else ""
                                )
                            )
                        else:
                            print(
                                "WARNING: --limit / --next-one stopped early. "
                                f"Skipped {skipped_same_page} ticket(s) on this incremental page"
                                + (
                                    "; further incremental pages were not fetched"
                                    if more_pages
                                    else ""
                                )
                                + ". Those tickets may not appear in files until they change in Zendesk. "
                                "Run `pull` without --limit for a full catch-up."
                            )
                    break

                if isinstance(next_page, str) and next_page:
                    next_url = next_page
                    continue
                break
        finally:
            if pbar is not None:
                pbar.close()

        use_ticket_cursor = (
            stopped_for_limit
            and not args.dry_run
            and max_tickets is not None
            and tickets_written > 0
            and last_written_ticket is not None
        )
        if use_ticket_cursor:
            next_for_state = _clamp_start_time(_incremental_cursor_unix_for_ticket(last_written_ticket))
            next_source = "last_written_ticket"
        else:
            next_for_state = last_end_time if last_end_time is not None else start_time
            next_source = "incremental_end_time"

        if not args.dry_run:
            payload: dict[str, Any] = {
                "next_start_time_unix": int(next_for_state),
                "next_start_time_note": (
                    "Unix epoch seconds (UTC). Pass as start_time to the next incremental export."
                ),
                "next_start_time_source": next_source,
                "last_run_at_iso_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "last_end_of_stream": last_end_of_stream,
                "last_response_end_time_unix": last_end_time,
                "pages_fetched": pages,
                "tickets_processed": tickets_written,
            }
            if use_ticket_cursor and last_written_ticket is not None:
                tid = int(last_written_ticket["id"])
                payload["next_start_time_ticket_id"] = tid
                new_cursor = int(next_for_state)
                prev_cursor: int | None = None
                if loaded_state and "next_start_time_unix" in loaded_state:
                    prev_cursor = int(loaded_state["next_start_time_unix"])
                if prev_cursor is not None and prev_cursor == new_cursor:
                    merged_skip = set(_parse_resume_skip_ids(loaded_state))
                else:
                    merged_skip = set()
                merged_skip.add(tid)
                payload["incremental_resume_skip_ids"] = sorted(merged_skip)
            state_store.save(payload)

        print(
            f"Pages fetched: {pages}, ticket files written (or dry-run lines): {tickets_written}"
            + (
                f", ignored spam/scrubbed: {ignored_spam_scrubbed}"
                if ignored_spam_scrubbed
                else ""
            )
            + (
                f", comment fetch errors: {comment_errors_total}"
                if comment_errors_total
                else ""
            )
        )
        if last_end_time is not None:
            print(
                format_start_time_line(
                    int(last_end_time),
                    "end_time from last incremental response (Zendesk cursor)",
                )
            )
        if not args.dry_run:
            label = (
                "saved next_start_time_unix for the next run (from last written ticket)"
                if use_ticket_cursor
                else "saved next_start_time_unix for the next run"
            )
            print(format_start_time_line(int(next_for_state), label))
        else:
            print("(dry-run: did not write ticket files or sync_state.json)")

    return 0


def run_pull(args: argparse.Namespace) -> int:
    return asyncio.run(_run_pull_async(args))
