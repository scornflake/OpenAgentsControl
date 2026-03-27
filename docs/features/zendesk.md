# Zendesk data pipeline

This document covers **getting data out of Zendesk** and **preparing train / validation / test** material for fine-tuning. Stage 1 lives in [`training/zendesk/`](../../server/training/zendesk/).

Related: [DATA_FORMAT.md](../training/DATA_FORMAT.md) (processed tickets, labels, SFT export), [initial_review.md](../initial_review.md) (high-level checklist).

---

## Pipeline overview

| Stage | What | Output |
|-------|------|--------|
| **Manager CLI** | `python -m training.zendesk` from **`server/`** directory | Subcommands `pull`, `to-ndjson` |
| **Stage 1 — pull** | Time-based incremental ticket export + comments | `data/raw_zendesk/{ticket_id}.json` + `data/raw_zendesk/sync_state.json` |
| **Stage 2 — raw → NDJSON** | YAML field projection + validation (optional `--full`) | `data/processed/tickets.ndjson` (default; override `--output`) |
| **Stage 3 — answer selection** | LLM picks gold agent comment per ticket | `python -m training.data select-answers` |
| **Stage 5 — SFT export** | Join NDJSON + `answers.jsonl` → train/val/test **`messages` JSONL** (hash or temporal split) | `python -m training.data export-sft` ([DATA_FORMAT.md](../training/DATA_FORMAT.md)) |

### Environment variables (stage 1)

| Variable | Required | Purpose |
|----------|----------|---------|
| `ZENDESK_SUBDOMAIN` | yes | Subdomain only (e.g. `mycompany` for `mycompany.zendesk.com`) |
| `ZENDESK_EMAIL` | yes | Agent email tied to the API token |
| `ZENDESK_API_TOKEN` | yes | API token (Settings → API) |
| `ZENDESK_INITIAL_START_TIME` | no | Unix epoch **seconds** (UTC) for the **first** run when `sync_state.json` is missing. Default: ~10 years ago (full backfill). |
| `ZENDESK_RATE_LIMIT_WATERMARK` | no | If `X-Rate-Limit-Remaining` / `ratelimit-remaining` is **≤** this integer (default **5**), the client sleeps for `ratelimit-reset` seconds (or the fallback below) before continuing. See [Zendesk rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/). |
| `ZENDESK_RATE_LIMIT_PACE_FALLBACK_SEC` | no | When remaining is at/below the watermark but **`ratelimit-reset`** is missing, sleep this many seconds (default **60**). |

You can set these in the shell or in a **`.env`** file in the `server/` directory. Copy [`.env.example`](../../server/.env.example) to `.env` and edit (`.env` is gitignored).

Run from the `server/` directory so `python -m training.zendesk` resolves (`training` is a package) and the loader finds `.env`.

On **Windows**, from the `server/` directory you can run **`1-extract-next.cmd`** (same as `pull --next-one`), or **`1-extract-n.cmd N`** for **`pull --limit N`** (progress bar on by default). Extra args are forwarded (e.g. `1-extract-n.cmd 20 --data-dir data/raw_zendesk`). For **stage 2** anytime (no API), run **`2-zendesk-to-ndjson.cmd`** (same as `to-ndjson`; optional args forwarded, e.g. `--output data/processed/tickets.ndjson`). Optionally, **`3-split-datasets.cmd`** can shard raw `tickets.ndjson` into NDJSON train/val/test files for **non-SFT** workflows (SFT splits are produced by **`export-sft`**, not this script). After **stage 4** answer selection (`4-grade-experiment-answers*.cmd`), you can generate a static HTML report with **`4-visualize.cmd`** (or `python -m training.data visualize-experiment`).

### Commands

```text
python -m training.zendesk pull [--data-dir data/raw_zendesk] [--since-id TICKET_ID] [--dry-run] [--reset-state]
                               [--next-one | --limit N] [--concurrency N] [--progress] [--no-progress]
                               [--clear-all --yes]
python -m training.zendesk to-ndjson [--data-dir data/raw_zendesk] [--output data/processed/tickets.ndjson]
                               [--full] [--fields-config config/zendesk_export_fields.yaml]
                               [--authors-config config/zendesk_author_ids.yaml] [--validate-agent-authors]
```

- **`--since-id`:** Loads that ticket, uses its `updated_at` as the incremental `start_time` (after API-safe clamping), then exports incrementally and **overwrites** any `{id}.json` returned.
- **`--dry-run`:** Fetches incremental pages only; does not write ticket files or `sync_state.json`.
- **`--reset-state`:** Deletes `sync_state.json` only (not ticket JSON).
- **`--next-one`:** Same as **`--limit 1`**: write only the first ticket from the current incremental stream (good for eyeballing one `*.json`). If the API returns more tickets on that page, `sync_state.json` still advances using the **last written ticket's** incremental cursor (`generated_timestamp` / `updated_at`), so the next run can continue with the rest of the page instead of jumping past it.
- **`--limit N`:** Stop after **N** tickets. While a page still has unwritten rows, state uses the same **last written ticket** cursor as above (not the full-page `end_time`). A **tqdm** progress bar runs by default for bounded pulls; use **`--no-progress`** to disable, or **`--progress`** on unlimited pulls to show a running count.
- **`--concurrency N`:** Maximum number of **ticket comment** fetches to run in parallel for each incremental page (default **6**). Incremental export pages stay **strictly serial** (~6.5s between pages). Overall throughput still respects your Zendesk plan: the client reads **`X-Rate-Limit-Remaining`** / **`ratelimit-remaining`** and sleeps for **`ratelimit-reset`** when remaining is low, and retries **429** with **`Retry-After`** ([rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/)). Lower **`--concurrency`** on stricter plans if you see many 429s.
- **`--clear-all --yes`:** Deletes `sync_state.json` and every numeric per-ticket `*.json` under `--data-dir`. **No Zendesk API calls**; credentials not required. Refuses without **`--yes`**.

---

## Timestamps (Zendesk incremental API)

- Incremental export uses query parameter **`start_time`**: **Unix epoch seconds, UTC** (seconds since `1970-01-01T00:00:00Z`). Not Windows FILETIME; not milliseconds unless a specific endpoint documents otherwise.
- The `pull` command prints each value as an **integer** labeled **Unix epoch seconds (UTC)** and the same instant in **ISO 8601 UTC**.
- Ticket `GET` uses **`updated_at`** as ISO strings; `--since-id` converts that to Unix seconds for `start_time`.
- Zendesk [incremental export](https://developer.zendesk.com/api-reference/ticketing/ticket-management/incremental_exports/) for `GET /api/v2/incremental/*` is capped at about **10 requests per minute** (stricter than the account-wide Support API limit); the client waits **6.5s** between incremental **pages**.
- **Comment** requests run in parallel (up to **`--concurrency`**) and share the account-wide limit with other Support API traffic. The client **paces** using response headers when **`X-Rate-Limit-Remaining`** / **`ratelimit-remaining`** is at or below the watermark, sleeping for **`ratelimit-reset`** seconds (see env vars above), and still handles **429** with **`Retry-After`**. See [Rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/).

---

<a id="extraction-to-local-1a"></a>

## Extraction to local (1a)

### Behaviour

- **Default:** read/write **`sync_state.json`** so daily or on-demand runs continue from the last successful incremental cursor (`next_start_time_unix`, usually from the previous run's `end_time`; after **`--limit` / `--next-one`** stops mid-page, from the last written ticket's cursor — see `next_start_time_source` in the JSON). Because Zendesk's incremental `start_time` is inclusive (and many tickets can share the same Unix second), the next run may repeat tickets; the pull stores **`incremental_resume_skip_ids`** (ticket ids already written at this `next_start_time_unix`) so those rows are dropped from the first incremental page and the rest of the page can proceed.
- **`--since-id`:** Uses that ticket's **`updated_at`** as the incremental `start_time`, then exports; **overwrites** `data/raw_zendesk/{id}.json` for returned tickets; still **updates** `sync_state.json` at the end.
- **Storage:** one JSON file per ticket: **`data/raw_zendesk/{ticket_id}.json`**. Raw dir is gitignored.

### Checklist

- [x] Choose export path: Zendesk Support API **incremental** (`/api/v2/incremental/tickets.json`) + ticket comments; credentials via env; raw data under **`data/raw_zendesk/`**.
- [x] Pull tickets; pull **comments** (include public and internal — filter when building training JSONL in a later step); preserve order and timestamps from API payloads.
- [x] Persist **sync state** and per-ticket JSON; same ticket id **overwrites** on re-fetch.
- [x] Pagination via `next_page`, incremental throttling, 429 handling with retry.
- [x] **`training/zendesk/`** package with **manager** CLI: `pull` (stage 1), `to-ndjson` (stage 2).

---

## Raw → NDJSON (ingest stage 2)

- [x] **`to-ndjson`** walks `data/raw_zendesk/{ticket_id}.json` (numeric stems only; skips `sync_state.json`), applies the same **spam / SCRUBBED** filter as downstream ingest ([`spam.should_skip_stored_export`](../../server/training/zendesk/spam.py)), and writes **one JSON object per line** (compact UTF-8) to **`--output`** (default **`data/processed/tickets.ndjson`**). By default it **projects** fields using [`config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml) (same top-level shape as raw exports: `ticket`, `comments`, root metadata — subset of keys). Use **`--full`** to write the full per-ticket object without projection. **`ticket.via`** can be narrowed with **`via_pick`** (dot paths under `ticket.via`, e.g. `channel`, `source.from.address`, `source.from.name`). If a path is missing (e.g. web tickets with empty `source.from`), that path is omitted — no error. Optional **[`config/zendesk_author_ids.yaml`](../../server/config/zendesk_author_ids.yaml)** maps Zendesk user ids to display names; with **`--validate-agent-authors`**, every comment whose **`author_id`** is not the ticket **`requester_id`** must appear in that map (so agent replies are known). After projection, if [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) has **`diagnostics.drop_ticket_if_detected`**, tickets where **diagnostic/crash** detectors would strip anything (support bundles, crash pastes, crash-only subjects, etc.) are **skipped** entirely (logged as `diagnostic_or_crash`). Otherwise **`apply_body_strip_to_record`** runs as usual. Tickets are also **skipped** if **`ticket.description`** or any **`comments[].body`** exceeds **16384** tokens per field ([tiktoken](https://github.com/openai/tiktoken) encoding **`o200k_base`**). Override with **`--max-field-tokens N`**; **`--max-field-tokens 0`** disables the check. Skips are logged to stderr; the run continues. Atomic temp write, per-record validation, fail-fast on errors (see implementation).

---

<a id="separating-into-datasets-1b"></a>

## Separating into datasets (1b)

### Checklist

- [ ] Define **split policy** (time-based holdout, ticket-id hash, stratification by category, etc.) — avoid leakage (same ticket or thread in both train and eval).
- [ ] Reserve a **test** set used only for batch generation / API eval (e.g. `data/processed/<dataset_id>/sft/test.jsonl` from `export-sft`).
- [ ] Reserve a **validation** set for tuning, early stopping, or human spot-checks (if not using test for that).
- [ ] Build the **training** pool; **exclude** test/validation ticket ids strictly.
- [x] Convert labeled data to training/eval JSONL per [DATA_FORMAT.md](../training/DATA_FORMAT.md): `python -m training.data export-sft` (join `tickets.ndjson` + experiment `answers.jsonl`; Approach A or B).
- [ ] Optionally create a replay JSONL (e.g. sample from train) and pass it to `python -m training.train continue-sft --replay ...`.

---

## Docs and repo hygiene

- [x] Root [README.md](../../README.md) links this file and documents `python -m training.zendesk pull`.
- [x] [.gitignore](../../.gitignore): `server/data/raw_zendesk/`, `server/data/processed/`, `.env`.

---

## Risks

- Incremental endpoint field names and cursor semantics follow Zendesk's current API documentation.
- Raw JSON may contain **PII**; restrict filesystem access and retention.
