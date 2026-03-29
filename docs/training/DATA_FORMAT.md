# Data formats (processed tickets, labels, and SFT export)

This document is the **field-level** reference for on-disk artifacts used to build training and evaluation data. **Training methodology** (temporal cut, abstention target \(y_{\mathrm{none}}\), splits, metrics) lives in [ticket_answering_methodology.md](ticket_answering_methodology.md). **Stage 10 evaluation and platinum overrides** are documented in [evaluation.md](evaluation.md).

**Layout:**

1. [`tickets.ndjson`](#1-ticketsndjson) — stage 2: one Zendesk ticket per line (projected fields).
2. [`answers.jsonl`](#2-answersjsonl-per-experiment) — stage 4: one labeled row per ticket (subset of tickets), keyed by `ticket_id`.
3. [Join and label use](#3-join-and-how-labels-map-to-the-thread) — how `comment_idx` relates to `comments[]`.
4. [Approach A vs B](#4-approach-a-full-thread-vs-approach-b-summary-conditioned) — what differs when you build prompts (see [ticket_answering_methodology.md](ticket_answering_methodology.md) for full detail).
5. [SFT JSONL (generic export vs training)](#5-sft-jsonl-generic-export-vs-training) — `train.jsonl` / eval files from `export-sft`, then Stage 6 materialization.

Paths below are relative to the **`server/`** directory unless stated otherwise.

---

## 1. `tickets.ndjson`

**Location:** `data/processed/tickets.ndjson` (default; override via `to-ndjson --output`).

**Format:** one UTF-8 JSON object per line (NDJSON). Produced from `data/raw_zendesk/{ticket_id}.json` with field projection from [`config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml) (use `--full` to skip projection).

### Top-level keys

| Key | Description |
|-----|-------------|
| `fetched_at` | ISO 8601 timestamp when the record was written (stage 2). |
| `source` | e.g. `"zendesk"`. |
| `ticket` | Zendesk ticket object (subset of API fields). |
| `comments` | Array of comment objects, **chronological** order as in the export. |

### `ticket` (projected)

Typical keys include: `id`, `url`, `created_at`, `updated_at`, `type`, `subject`, `description`, `priority`, `status`, `tags`, `requester_id`, `submitter_id`, `assignee_id`, `is_public`, `via`. When `via` is narrowed, only paths listed under `via_pick` in the YAML config are kept (e.g. `channel`, `source.from.address`, `source.from.name`).

Required by validation: at least `id` and `subject` (see config).

### `comments[]` (each)

| Key | Description |
|-----|-------------|
| `id` | Zendesk comment id. |
| `type` | Comment type when present. |
| `author_id` | Zendesk user id; used with agent maps to label Customer vs Agent in prompts. |
| `body` | HTML or plain text; may be long. |
| `public` | Whether the comment is public. |
| `created_at` | ISO 8601 timestamp. |
| `attachments` | Array of attachment metadata (URLs, filenames, `content_type`, sizes, thumbnails — **no** file bytes in JSON). |

Bodies may contain HTML; **normalization** for training (strip HTML, collapse whitespace) is a separate step — see [terms.md](terms.md).

---

## 2. `answers.jsonl` (per experiment)

**Location:** `data/processed/{dataset_id}/answers.jsonl`.

**Format:** one JSON object per line, **append-only** across resumed runs; last row per `ticket_id` wins when deduplicating (see `select-answers` implementation).

Schema for successful LLM output is defined in [`select_answer_schema.py`](../../server/training/data/select_answer_schema.py) (`answered`, `comment_idx`, `confidence`, `reasoning`, `ticket_summary`, `comments_summary`). Persisted rows are flattened and include provenance fields.

### Successful row (`source: "llm"`, no parse failure)

| Field | Type | Description |
|-------|------|-------------|
| `ticket_id` | int | Join key: `ticket.id` in `tickets.ndjson`. |
| `comment_id` | int \| null | Zendesk id of `comments[comment_idx]` when present. |
| `comment_idx` | int | 0-based index into that ticket’s `comments[]`. |
| `answered` | bool | Whether the chosen agent comment qualifies as gold training text; `false` means no satisfactory resolution (see [ticket_answering_methodology.md](ticket_answering_methodology.md)). |
| `llm_response` | string | Raw model text (includes JSON as returned by the model). |
| `confidence` | string | Labeler self-assessment: `high` \| `medium` \| `low` (schema enum). **Not** used as a default training weight — see [confidence_refactor.md](confidence_refactor.md). |
| `source` | string | e.g. `"llm"`. |
| `model` | string \| null | Model id used for the run. |
| `reasoning` | string | Short rationale for the label. |
| `ticket_summary` | string | LLM-written summary of the user’s problem (not the full thread). **LLM output** — noisy for strict ground truth. |
| `comments_summary` | string | LLM-written summary of the thread. **LLM output.** |
| `created_at` | string | ISO 8601 timestamp when the row was written. |

### Parse-failure stub (`parse_failed: true`)

When the model output cannot be validated, a stub row is still appended for debugging (and the same ticket is listed in `parse_failures.jsonl`). Stub rows include e.g. `parse_failed`, `parse_failure_reason`, `source: "llm_parse_fail"`, nullable `comment_idx` / `answered` / summaries, and raw `llm_response`. These rows **do not** count as mapped labels until a later successful row exists for the same `ticket_id` (see [`server/data/processed/README.md`](../../server/data/processed/README.md)).

---

## 3. Join and how labels map to the thread

- **Join:** `answers.jsonl.ticket_id` = `tickets.ndjson` line’s `ticket.id`.
- **Gold text:** For a valid row, the reference agent message is `comments[comment_idx].body` on the matching ticket record.
- **Temporal cut for training:** The prompt must include only context **before** the gold reply (indices `0 .. comment_idx-1`) plus ticket metadata; including the gold body in the prompt causes **leakage**. Full procedure: [ticket_answering_methodology.md §3 Approach A](ticket_answering_methodology.md#approach-a--full-thread-supervised-fine-tuning-gold-agent-reply).

Not every ticket in `tickets.ndjson` has a row in `answers.jsonl` (labeled subset is smaller).

---

## 4. Approach A (full-thread) vs Approach B (summary-conditioned)

Both use the same **`answers.jsonl`** labels; they differ in **what goes into the user prompt** \(x\).

| | **Approach A** | **Approach B** |
|---|----------------|----------------|
| **Prompt** | Opening text from `comments[0]` in generic `ticket.description`, then `comments[1..comment_idx-1]` as `prior_comments` + subject (tags line fixed — see [Approach A.md](Approach%20A.md)). NDJSON on disk still has Zendesk `ticket.description` + full `comments[]`; Stage 5 projects into the generic row. | **`ticket_summary`** from `answers.jsonl` plus subject; no full thread in the user prompt ([Approach B.md](Approach%20B.md)). |
| **Target** | Normalized `comments[comment_idx].body`, or a canonical abstention string when `answered == false`. | Same targets. |
| **Tradeoff** | Richest context; best for nuanced threads. | Cheaper inference; **summaries are LLM-generated** — distribution shift if the summarizer changes. |

Details: [ticket_answering_methodology.md §3](ticket_answering_methodology.md#3-three-possible-training--testing-approaches), [Approach A.md](Approach%20A.md), [Approach B.md](Approach%20B.md).

---

## 5. SFT JSONL (generic export vs training)

**Stage 5** (`python -m training.data export-sft`) writes **generic** JSON lines under `server/data/processed/{dataset_id}/sft/{train,val,test}.jsonl` (see [`export_sft.py`](../../server/training/data/export_sft.py)). Each object includes **`system_prompt`**, **`ticket`**, **`prior_comments`**, **`ticket_summary`**, **`assistant_target`**, **`ticket_id`**, **`comment_idx`**, **`answered`**, etc. There is **no** `messages` field on disk. For `comment_idx >= 1`, **`ticket.description`** is the stripped body of **`comments[0]`** (opening message), not the raw Zendesk description field; **`prior_comments`** lists **`comments[1]` … `comments[comment_idx-1]`** only. For **`comment_idx == 0`**, **`ticket.description`** is the Zendesk field and **`prior_comments`** is empty. If [`platinum.jsonl`](#6-platinum-ground-truth-platinumjsonl) has a row for that `ticket_id`, **`assistant_target`** is set from **`ideal_response`** (after the usual target is built). **`export_manifest.json`** records schema version, optional `ticket_description_projection` / `prior_comments_indices`, and a `platinum` block when the platinum file exists.

**Stage 6** ([`python -m training.train sft`](../../server/training/train/sft.py)) loads that JSONL and passes **`--approach A|B|C|D`**. It materializes a **`messages`** array per row (three turns for A/B; multi-turn for C/D), then the trainer maps `messages` → templated **`text`**. See [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md).

- **Loss masking:** Cross-entropy on the **assistant** span (gold reply or \(y_{\mathrm{none}}\)); see TRL/Unsloth behavior in that doc.
- **Inference / eval:** Build prompts with `messages[:-1]` (drop gold assistant) so the model predicts the reply; **`evaluate.py`** builds `messages` from generic rows using the experiment’s `approach`.

### Example sketch — generic row (Stage 5)

```json
{
  "system_prompt": "…",
  "ticket": { "subject": "…", "tags": [], "description": "<opening = comments[0].body when comment_idx >= 1>" },
  "prior_comments": [ { "role": "Agent", "public": true, "body": "…" } ],
  "ticket_summary": "…",
  "assistant_target": "<normalized reply or y_none>",
  "ticket_id": 1,
  "comment_idx": 2,
  "answered": true
}
```

### Example sketch — three-turn `messages` after materialization

The same generic row yields different `messages` for A, B, C, or D; wording is fixed in [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py). Full detail: [Approach A.md](Approach%20A.md), [Approach B.md](Approach%20B.md), [Approach C.md](Approach%20C.md), [Approach D.md](Approach%20D.md).

Default output path: `server/data/processed/{dataset_id}/sft/{train,val,test}.jsonl`. Use `./6-train-sft.zsh <experiment-dir>` so `training_config.yaml` supplies `dataset_dir`, `base_model`, and **`approach`** (passed through as `--approach`).

---

## 6. Platinum ground truth (`platinum.jsonl`)

**Location:** `server/data/platinum/platinum.jsonl` (relative to `server/`).

**Role:** Optional **manual** gold replies keyed by `ticket_id`. When present, Stage 5 **export-sft** writes `ideal_response` into **`assistant_target`** for that ticket, and Stage 10 still uses platinum as the generation/judge **gold** (aligned when the dataset was exported after curation). Empty or missing file means “no overrides.”

**Format:** One JSON object per line; **last row per `ticket_id` wins** (same append-only convention as `answers.jsonl`).

| Field | Type | Description |
|-------|------|-------------|
| `ticket_id` | int | Join key to `tickets.ndjson` / SFT rows. |
| `ideal_response` | string | Canonical reply text (platinum gold). |
| `rubric_points` | array of strings | Reserved; use `[]` until wired (see [evaluation.md](evaluation.md)). |
| `updated_at` | string | ISO 8601 timestamp. |
| `source` | string (optional) | e.g. `manual`, `imported`. |
| `excluded` | boolean (optional) | If **true**, no generic SFT rows for this `ticket_id` are emitted by **export-sft** (all splits); stage 10 **evaluate** drops matching rows from eval datasets when loading platinum, and **generate-batch** skips those examples. `ideal_response` may be `""`. Does not edit `answers.jsonl`. |

**Strategy and pipeline behavior:** [evaluation.md](evaluation.md).

---

## Snapshot counts (optional)

Labeled export size and class balance drift over time. For one snapshot, see [ticket_answering_methodology.md §6](ticket_answering_methodology.md#6-quick-empirical-notes-this-export-only). Re-count from `answers.jsonl` when reporting results.
