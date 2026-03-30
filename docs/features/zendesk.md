# Zendesk data pipeline

How tickets are **pulled from Zendesk**, turned into **processed NDJSON**, optionally **labeled** for gold replies, and exported for **SFT**. Implementation: [`server/training/zendesk/`](../../server/training/zendesk/) (CLI) and [`server/training/data/`](../../server/training/data/) (stages 3+).

Related: [DATA_FORMAT.md](../training/DATA_FORMAT.md) (SFT rows, splits), [initial_review.md](../initial_review.md).

**Run Python and shell scripts from `server/`** so `python -m training.…` resolves and `.env` is found.

---

## Pipeline (stages 1–6)

Shell wrappers live in `server/`; they prefer `server/.venv/bin/python` when present.

| Stage | Role | Wrapper | Under the hood |
|-------|------|---------|----------------|
| **1** | Incremental ticket export + comments | [`1-extract.zsh`](../../server/1-extract.zsh) | `python -m training.zendesk pull` — first arg a positive integer → `--limit N`; otherwise → `--next-one` (extra args forwarded) |
| **2** | Raw JSON → one NDJSON line per ticket | [`2-zendesk-to-ndjson.zsh`](../../server/2-zendesk-to-ndjson.zsh) | `python -m training.zendesk to-ndjson` |
| **3** | LLM picks best agent comment per ticket (ingest **`approach: multi-turn`** \| **`summarize`**) | [`3-grade-experiment-answers.zsh`](../../server/3-grade-experiment-answers.zsh) | `python -m training.data select-answers --config <configuration.yaml>` — first arg is the dataset config; `few` mode adds `--limit` (default 5, override with `FEW_LIMIT`); `--clean` resets stage-3 outputs via Python |
| **3 (helpers)** | Optional Unsloth JSONL export | [`3-export-unsloth-data.zsh`](../../server/3-export-unsloth-data.zsh) | `export-unsloth-data` |
| **4** (optional) | HTML report or two-dataset HTML diff | [`4-visualize.zsh`](../../server/4-visualize.zsh), [`4-compare-processed.zsh`](../../server/4-compare-processed.zsh) | `visualize-experiment`, `compare-processed` |
| **5** | `sharegpt.jsonl` → train/val/test JSONL under `sft/` | [`5-export-sft.zsh`](../../server/5-export-sft.zsh) | `python -m training.data export-sft` — if you omit `--answered-only`, the script passes it by default |
| **6** | LoRA SFT (local GPU) | [`6-train-sft.zsh`](../../server/6-train-sft.zsh) | `python -m training.train sft` — reads `<experiment-dir>/training_config.yaml`, uses `<dataset_dir>/sft/{train,val}.jsonl` |

Stage **3** writes under `data/datasets/<experiment>/`: frozen `configuration.yaml`, prompt copies, `sharegpt.jsonl`, `stage_2_audit.jsonl`, and related artifacts (see `select_answers.py`). Use `select-answers --clean` to remove derived outputs before re-running.

**Also:** `python -m training.zendesk list-agents` — dump user ids/names for [`config/zendesk_author_ids.yaml`](../../server/config/zendesk_author_ids.yaml).

**Stage 6b — OpenAI API fine-tuning:** [`6-openai-finetune.zsh`](../../server/6-openai-finetune.zsh) would call `python -m training.train openai-finetune`, but the script **always exits with an intentional hard block** until you remove that block locally.

**Optional later steps:** [`7-export-gguf.zsh`](../../server/7-export-gguf.zsh), [`8-export-merged.zsh`](../../server/8-export-merged.zsh), [`9-chat.zsh`](../../server/9-chat.zsh) — see each script’s header.

---

## Environment (stage 1)

| Variable | Required | Purpose |
|----------|----------|---------|
| `ZENDESK_SUBDOMAIN` | yes | Subdomain only (e.g. `mycompany` for `mycompany.zendesk.com`) |
| `ZENDESK_EMAIL` | yes | Agent email for the API token |
| `ZENDESK_API_TOKEN` | yes | API token |
| `ZENDESK_INITIAL_START_TIME` | no | Unix **seconds** (UTC) for the **first** run if `sync_state.json` is missing. Default: ~10 years back. |
| `ZENDESK_RATE_LIMIT_WATERMARK` | no | If `X-Rate-Limit-Remaining` / `ratelimit-remaining` ≤ this (default **5**), sleep until reset. |
| `ZENDESK_RATE_LIMIT_PACE_FALLBACK_SEC` | no | If at/below watermark but reset header is missing, sleep this many seconds (default **60**). |

Use `server/.env` (see [`server/.env.example`](../../server/.env.example)).

---

## `pull`

```text
python -m training.zendesk pull [--data-dir data/raw_zendesk] [--since-id TICKET_ID] [--dry-run] [--reset-state]
                               [--next-one | --limit N] [--concurrency N] [--progress] [--no-progress]
                               [--clear-all --yes]
```

- **`--since-id`:** Load ticket, use `updated_at` as incremental `start_time` (API-clamped), overwrite returned `{id}.json`, update `sync_state.json`.
- **`--dry-run`:** Incremental pages only; no writes.
- **`--reset-state`:** Delete `sync_state.json` before the run (per-ticket JSON kept).
- **`--next-one` / `--limit N`:** Stop after one or N writes. Cursor uses the **last written** ticket so mid-page resumes work; **`incremental_resume_skip_ids`** avoids duplicates when `start_time` is inclusive.
- **`--concurrency`:** Parallel **comment** fetches per page (default **6**). Incremental **pages** are serial with **~6.5s** between pages. Client respects rate-limit headers and **429** / **Retry-After**.
- **`--clear-all --yes`:** Remove `sync_state.json` and all numeric `*.json` under `--data-dir` — **no API calls.**

---

## `to-ndjson`

```text
python -m training.zendesk to-ndjson [--data-dir data/raw_zendesk] [--output data/datasets/tickets.ndjson]
                               [--full] [--fields-config …] [--authors-config …] [--validate-agent-authors]
                               [--body-strip-config …] [--body-strip-verbose] [--max-field-tokens N]
```

- Reads numeric `*.json` under `--data-dir` (skips `sync_state.json`).
- Drops rows matching [`training.zendesk.spam`](../../server/training/zendesk/spam.py) (spam phrases, `SCRUBBED` subject, merged-duplicate shell tickets).
- **`--full`:** Write full stored export objects; no field projection or body-strip transforms.
- Otherwise: project with [`config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml) (`ticket.via` can be narrowed via `ticket.via_pick` in that YAML). Optional [`config/zendesk_author_ids.yaml`](../../server/config/zendesk_author_ids.yaml); **`--validate-agent-authors`** requires non-requester comment authors in the map.
- Body strip uses [`config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml): if **`diagnostics.drop_ticket_if_detected`** would fire, the whole ticket is skipped (`diagnostic_or_crash`); else stripping runs. **`--max-field-tokens`** (default 16384, `tiktoken` **`o200k_base`**; `0` disables) skips oversized description/comment bodies.
- Atomic temp write, fail-fast on projection/JSON errors.

---

## Timestamps and rate limits

- Incremental export uses **`start_time`** as Unix **seconds** UTC.
- **`pull`** logs each `start_time` as integer seconds plus ISO UTC.
- Zendesk incremental ticket export is capped around **10 requests/minute**; the client waits **6.5s** between incremental **pages**.
- Comment fetches share the wider Support API limit; watermark pacing and **429** handling apply as in the env table above.

---

## Splits and eval

Train/val/test splits for SFT are produced by **`export-sft`** (hash or temporal, etc. — see [DATA_FORMAT.md](../training/DATA_FORMAT.md)), not by a separate “shard NDJSON” step in this repo.

---

## Gitignore

Raw exports and large processed artifacts are ignored — see [`.gitignore`](../../.gitignore) (`server/data/raw_zendesk/`, `server/data/datasets/`, experiment artifacts, `.env`).

---

## Risks

- Incremental API field names and cursor semantics follow Zendesk’s current docs.
- Raw JSON may contain **PII**; control filesystem access and retention.
