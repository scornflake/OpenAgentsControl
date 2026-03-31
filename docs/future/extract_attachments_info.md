# Plan: attachment metadata for answer-selection experiments and reports

**Status:** design-only (not implemented).

This document describes how to surface **attachment-related metadata** for tickets that **actually appear in training pipelines**—that is, rows in **`stage_2_audit.jsonl`** (per dataset under `server/data/datasets/<dataset_id>/`), joined to the shared **`tickets.ndjson`** line for the same `ticket_id`. The goal is to relate model behavior and labels to **images/files** the text-only reply model does not see as pixels (HTML reports, optional dataset diffs, downstream analysis).

Legacy on-disk name **`answers.jsonl`** is **not** read by tooling; rename to **`stage_2_audit.jsonl`** (same JSONL content) per [DATA_FORMAT.md § On-disk rename](../training/DATA_FORMAT.md#on-disk-filename-answersjsonl--stage_2_auditjsonl).

**Note on “stage” numbers:** different docs number pipeline steps differently (e.g. root [README.md](../../README.md) vs [data/datasets/README.md](../../server/data/datasets/README.md) vs [DATA_FORMAT.md](../training/DATA_FORMAT.md)). Prefer **command names** (`select-answers`, `visualize-experiment`, `export-sft`) over a single global stage id.

**Context:** Gold agent replies in `comments[].body` often say “see attached screenshot” while files live in `comments[].attachments`. [ticket_answering_methodology.md §4–5](../training/ticket_answering_methodology.md) notes that **abstention** is appropriate when evidence is missing from text; attachment stats help **measure** how often that situation occurs.

---

## Goals

1. **Per training-relevant ticket:** for each row in **`stage_2_audit.jsonl`**, join to `tickets.ndjson` on `ticket_id`, use `comment_idx` from the audit row, and record structured facts about attachments on the **thread** and on the **gold** comment (`comments[comment_idx]`).
2. **Expose** those facts wherever humans or scripts review labels (e.g. static HTML from `visualize-experiment`, optional columns for batch review)—e.g. “this ticket had 2 images on the gold reply” without opening Zendesk.
3. **Expose** aggregate and per-ticket fields in **experiment reports** alongside existing metrics—e.g. breakdowns when `gold_comment_has_attachment == true` vs false.

**Non-goals for the metadata plan:** downloading file bytes, vision-model inputs, or storing binaries in-repo. (A separate optional subsection at the end covers **byte download** as future work.)

---

## Data to extract (proposed schema)

Iterate **`stage_2_audit.jsonl`** (deduplicated by `ticket_id` per your consumer rules). For each row, load the matching ticket object from **`tickets.ndjson`** and use the row’s **`comment_idx`** for the gold comment.

| Field | Type | Meaning |
|--------|------|--------|
| `attachment_count_thread` | int | Total attachments across all `comments[]` (or only `public` comments—policy flag). |
| `attachment_count_gold_comment` | int | Attachments on `comments[comment_idx]` specifically. |
| `attachment_mime_types_thread` | list[str] | e.g. `image/png`, `application/pdf` (from Zendesk `content_type` on each attachment object). |
| `body_references_attachment_phrase` | bool | Heuristic: gold comment `body` matches patterns like “attach”, “screenshot”, “image”, “see below” (tunable regex list). |
| `gold_comment_body_length` | int | Characters after strip (for context). |

Optional extensions:

- `requester_attachment_count` vs `agent_attachment_count` (by `author_id` heuristics).
- `ticket_has_inline_image_markdown` — body contains `![]` or Zendesk image URLs already in text.
- Deduplication keys: Zendesk attachment **`id`** and/or **`content_url`** (see References).

Full **audit row** fields (`ticket_id`, `comment_idx`, `comment_id`, `answered`, …) are documented in [DATA_FORMAT.md §2](../training/DATA_FORMAT.md#2-stage_2_auditjsonl-per-experiment).

---

## Pipeline placement (commands, not a single stage id)

**When:** After **`select-answers`** has produced **`stage_2_audit.jsonl`** (and **`chatml.jsonl`**) for a dataset (see [data/datasets/README.md](../../server/data/datasets/README.md) and [DATA_FORMAT.md](../training/DATA_FORMAT.md)).

**Compute:** pure extraction (no LLM): for each audit row, resolve `ticket_id` → line in `tickets.ndjson`, validate `comment_idx` in range, walk `comments[]` and attachment arrays.

**Where to attach output:**

- **HTML report:** [`server/training/data/visualize_experiment.py`](../../server/training/data/visualize_experiment.py) — `visualize-experiment` joins **`stage_2_audit.jsonl`** + `tickets.ndjson` today; a natural place for per-ticket “Attachments: …” lines.
- **Dataset diff:** [`server/training/data/compare_processed.py`](../../server/training/data/compare_processed.py) — optional if you want attachment-aware comparisons between two **`stage_2_audit.jsonl`** runs.

**Training exports:** **`export-sft`** output remains **text-only** unless you explicitly extend formats later; this plan does not require changing SFT JSONL for metadata-only analysis. (Legacy **`unsloth-data.jsonl`** export was removed — use **`chatml.jsonl`** with **`export-sft`**.)

If review is **batch-only** (no HTML change), emit the same fields as extra **columns** in a CSV/JSONL sidecar keyed by `ticket_id` for downstream notebooks.

---

## Report integration (experiment HTML / summary)

1. **Per-ticket section:** if the report has a block per ticket, add **“Attachments”** (human-readable one-liner + optional table).
2. **Aggregate section:** e.g. % with `attachment_count_gold_comment > 0`, % with `body_references_attachment_phrase` true; optional stratification by label or confidence (join to **`stage_2_audit.jsonl`** fields).
3. **Versioning:** record **Zendesk API / projection shape** and **heuristic regex version** in report footer so experiment runs stay comparable.

---

## Technical implementation sketch

1. **Parser:** `attachment_features(ticket_record: dict, comment_idx: int) -> AttachmentFeatures` — where `ticket_record` is one parsed line from `tickets.ndjson` (shape: `ticket`, `comments`, …).
2. **Caller:** iterate **`stage_2_audit.jsonl`**; for each row, pass `comment_idx` and the joined ticket record; validate `comment_idx` against `len(comments)`.
3. **Tests:** fixtures with 0, 1, many attachments; missing `attachments` key on a comment; `attachments: []`.
4. **Wire:** extend **`visualize_experiment`** (and optionally **`compare_processed`**) when implementing.

---

## Intuitive summary

**Why:** Support staff often point at pictures; the text-only reply model is “blind.” Counting attachments and “mentions” in the gold reply shows **how often** the labeled dataset assumes **non-text** evidence.

**Review:** Readers of the HTML report (or sidecar tables) see whether a ticket is **attachment-heavy** without opening Zendesk—useful for interpreting failures and abstention.

**Stakeholders:** See how representative **text-only** training is, and whether **vision** or tooling work should be prioritized.

---

## Open decisions (when implementing)

- Count **private** comments or only `public: true`?
- Deduplicate attachment **ids** if the same file appears twice?
- Language-specific keywords for `body_references_attachment_phrase` (EN-only vs multi-language)?

---

## Out of scope (optional later): download attachment bytes from Zendesk

This is **separate** from surfacing metadata from **`tickets.ndjson`** and from audit rows in **`stage_2_audit.jsonl`**. If you later need files on disk (e.g. next to raw export), consider:

- **Layout:** e.g. `data/raw_zendesk/{ticket_id}.json` and `data/raw_zendesk/{ticket_id}/{attachment_id}_{sanitized_name}`; idempotent skips if the file exists.
- **Sources:** raw per-ticket JSON from `pull` already includes comment `attachments` with **`content_url`** (stage 2 projection keeps `attachments` — [`server/config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml)).
- **Security:** Zendesk docs warn some **`content_url`** values may be **non-Zendesk** hosts. **Do not** send API credentials to arbitrary domains; use Support API auth only when the host matches your Zendesk subdomain (e.g. `{subdomain}.zendesk.com`).
- **HTTP:** extend [`server/training/zendesk/client.py`](../../server/training/zendesk/client.py) with streaming binary GETs; reuse 429 / rate-limit behavior.
- **CLI sketch:** optional `pull --attachments`; optional `download-attachments` scanning existing `raw_zendesk/*.json`; optional [`server/1-extract.zsh`](../../server/1-extract.zsh) dispatch.
- **`pull --clear-all`:** today removes `sync_state.json` and numeric `*.json` only; attachment subdirs could remain unless clear-all is extended.

---

## References

- [ticket_answering_methodology.md §4–6](../training/ticket_answering_methodology.md) — abstention, attachments, empirical notes.
- [DATA_FORMAT.md](../training/DATA_FORMAT.md) — `tickets.ndjson` `comments[].attachments`, **`stage_2_audit.jsonl`** join keys ([§3](../training/DATA_FORMAT.md#3-join-and-how-labels-map-to-the-thread)).
- Zendesk / projected comment attachments: typically **`id`**, **`file_name`**, **`content_type`**, **`content_url`**, thumbnails (no file bytes in NDJSON).
- [`server/config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml) — `comments.each.include` lists `attachments`.
