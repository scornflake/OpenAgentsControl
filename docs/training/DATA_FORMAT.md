# Data formats (processed tickets, labels, and SFT export)

This document is the **field-level** reference for on-disk artifacts used to build training and evaluation data. **Training methodology** (temporal cut, abstention target \(y_{\mathrm{none}}\), splits, metrics) lives in [ticket_answering_methodology.md](ticket_answering_methodology.md). **Stage 10 evaluation and platinum overrides** are documented in [evaluation.md](evaluation.md).

**Layout:**

1. [`tickets.ndjson`](#1-ticketsndjson) — stage 2: one Zendesk ticket per line (projected fields).
2. [`answers.jsonl`](#2-answersjsonl-per-experiment) — labeling / selection output (append-only; used with `select-answers` and some utilities).
3. [`sharegpt.jsonl`](#sharegptjsonl-primary-sft-input) — **primary** ingest output for training: ShareGPT turns + `answered` / `question_quality` (Phase 2).
4. [Join and label use](#3-join-and-how-labels-map-to-the-thread) — how `comment_idx` relates to `comments[]`.
5. [Approach A vs B](#4-approach-a-full-thread-vs-approach-b-summary-conditioned) — legacy framing for generic rows; ingest emits multi-turn or summarize ShareGPT (see [Approach C.md](Approach%20C.md) / [Approach D.md](Approach%20D.md)).
6. [SFT JSONL (`export-sft` → training)](#5-sft-jsonl-export-sft--training) — `train.jsonl` / `val.jsonl` / `test.jsonl` with HF **`messages`**, then Stage 6.

Paths below are relative to the **`server/`** directory unless stated otherwise.

---

## 1. `tickets.ndjson`

**Location:** `data/datasets/tickets.ndjson` (default; override via `to-ndjson --output`).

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

**Location:** `data/datasets/{dataset_id}/answers.jsonl`.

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

When the model output cannot be validated, a stub row is still appended for debugging (and the same ticket is listed in `parse_failures.jsonl`). Stub rows include e.g. `parse_failed`, `parse_failure_reason`, `source: "llm_parse_fail"`, nullable `comment_idx` / `answered` / summaries, and raw `llm_response`. These rows **do not** count as mapped labels until a later successful row exists for the same `ticket_id` (see [`server/data/datasets/README.md`](../../server/data/datasets/README.md)).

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

## `sharegpt.jsonl` (primary SFT input)

**Location:** `data/datasets/{dataset_id}/sharegpt.jsonl`.

**Produced by:** ingest / `select-answers` (Phase 2). Each line is one JSON object: ShareGPT **`conversations`** (`system` / `human` / `gpt` turns built in ingest), plus **`ticket_id`**, **`comment_idx`**, **`answered`** (bool), **`question_quality`** (`high` \| `med` \| `low`), and **`question_quality_confidence`**. Text normalization and HTML stripping happen **only** in ingest — not in `export-sft`.

---

## 5. SFT JSONL (`export-sft` → training)

**`export-sft`** (`python -m training.data export-sft`, e.g. `./5-export-sft.zsh <dataset-dir>`) reads **`sharegpt.jsonl`** and the dataset’s **`configuration.yaml`** (for `input` → `tickets.ndjson`, date windows, etc.). It **does not** rebuild prompts from raw Zendesk or run body strip; it only **filters** (platinum exclusions, optional `--answered-only`, **`--min-quality`** defaulting to **`med`** on `question_quality`, optional date / `--as-of`) and **splits** (hash or temporal, default ratios 0.85 / 0.10 / 0.05). It maps ShareGPT turns to Hugging Face chat **`messages`** (`system` / `user` / `assistant`) and writes `server/data/datasets/{dataset_id}/sft/{train,val,test,excluded}.jsonl`. If [`platinum.jsonl`](#6-platinum-ground-truth-platinumjsonl) has a non-excluded row for a ticket, the **last `gpt`** turn is replaced with **`ideal_response`** before emitting `messages`. **`export_manifest.json`** (schema version ≥ 5) records `sharegpt_jsonl`, `min_quality`, splits, skip counts, and optional `platinum`.

**Stage 6** ([`python -m training.train sft`](../../server/training/train/sft.py)) loads `sft/train.jsonl` (and optional `val.jsonl`). Rows already contain **`messages`**; the trainer uses them **as-is** (the **`approach`** flag in `training_config.yaml` is for **generic** rows without `messages`, or for chat/eval code paths that still materialize from generic shapes).

- **Loss masking:** Cross-entropy on the **assistant** span; see [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md).
- **Inference / eval:** `evaluate.py` uses prebuilt **`messages`** when present on disk.

### Example sketch — one `train.jsonl` row (current)

```json
{
  "messages": [
    { "role": "system", "content": "…" },
    { "role": "user", "content": "…" },
    { "role": "assistant", "content": "…" }
  ],
  "ticket_id": 1,
  "comment_idx": 2,
  "answered": true,
  "question_quality": "high",
  "question_quality_confidence": "high"
}
```

Default output path: `server/data/datasets/{dataset_id}/sft/{train,val,test}.jsonl`. Use `./6-train-sft.zsh <experiment-dir>` so `training_config.yaml` supplies `dataset_dir` and `base_model` (and `approach` for tooling that still expects it).

### Tests (Phase 4 split / export)

From `server/`:  
`python -m unittest training.tests.test_export_sft training.tests.test_sharegpt_sft_export training.tests.test_export_sft_cli training.tests.test_export_sft_answered_only training.tests.test_export_sft_no_formatting training.tests.test_export_sft_integration training.tests.test_compare_processed -v`

**Legacy:** Older **`export_manifest.json`** (schema version &lt; 5) described generic rows built from `answers.jsonl` + tickets; that path has been removed from `export-sft`. See [INGEST_REFACTOR_LEGACY_PATHS.md](INGEST_REFACTOR_LEGACY_PATHS.md) for tools that still mention `answers.jsonl` for maintenance or follow-up.

---

## 6. Platinum ground truth (`platinum.jsonl`)

**Location:** `server/data/platinum/platinum.jsonl` (relative to `server/`).

**Role:** Optional **manual** gold replies keyed by `ticket_id`. When present, **export-sft** applies `ideal_response` to the **last assistant (`gpt`)** turn when emitting HF **`messages`**, and Stage 10 still uses platinum as the generation/judge **gold** (aligned when the dataset was exported after curation). Empty or missing file means “no overrides.”

**Format:** One JSON object per line; **last row per `ticket_id` wins** (same append-only convention as `answers.jsonl`).

| Field | Type | Description |
|-------|------|-------------|
| `ticket_id` | int | Join key to `tickets.ndjson` / SFT rows. |
| `ideal_response` | string | Canonical reply text (platinum gold). |
| `rubric_points` | array of strings | Reserved; use `[]` until wired (see [evaluation.md](evaluation.md)). |
| `updated_at` | string | ISO 8601 timestamp. |
| `source` | string (optional) | e.g. `manual`, `imported`. |
| `excluded` | boolean (optional) | If **true**, no SFT rows for this `ticket_id` are emitted by **export-sft** (all splits); stage 10 **evaluate** drops matching rows from eval datasets when loading platinum, and **generate-batch** skips those examples. `ideal_response` may be `""`. Does not edit `answers.jsonl` or `sharegpt.jsonl`. |

**Strategy and pipeline behavior:** [evaluation.md](evaluation.md).

---

## Snapshot counts (optional)

Labeled export size and class balance drift over time. For one snapshot, see [ticket_answering_methodology.md §6](ticket_answering_methodology.md#6-quick-empirical-notes-this-export-only). Re-count from `answers.jsonl` when reporting results.
