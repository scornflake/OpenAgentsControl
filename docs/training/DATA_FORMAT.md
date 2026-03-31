# Data formats (processed tickets, labels, and SFT export)

This document is the **field-level** reference for on-disk artifacts used to build training and evaluation data. **Training methodology** (temporal cut, abstention target \(y_{\mathrm{none}}\), splits, metrics) lives in [ticket_answering_methodology.md](ticket_answering_methodology.md). **Stage 10 evaluation and platinum overrides** are documented in [evaluation.md](evaluation.md).

**Layout (Phase 2 ingest):**

1. [`tickets.ndjson`](#1-ticketsndjson) — stage 2: one Zendesk ticket per line (projected fields).
2. [`configuration.yaml`](#configurationyaml-per-experiment) — per-dataset config (`schema_version: 2`, `approach: multi-turn` \| `summarize`).
3. [`chatml.jsonl`](#chatmljsonl-primary-sft-input) — **primary** stage 3 output for SFT export: ChatML **`messages`** + quality fields.
4. [`stage_2_audit.jsonl`](#2-stage_2_auditjsonl-per-experiment) — gold-selection / grading audit (append-only JSONL).
5. [Join and label use](#3-join-and-how-labels-map-to-the-thread) — how `comment_idx` relates to `comments[]`.
6. [Ingest `approach` (`multi-turn` / `summarize`)](#4-ingest-approach-multi-turn--summarize) — Phase 2 config vs generic-row aliases in Stage 6.
7. [SFT JSONL (`export-sft` → training)](#5-sft-jsonl-export-sft--training) — `train.jsonl` / `val.jsonl` / `test.jsonl` with HF **`messages`**, then Stage 6.
8. **On-disk rename:** If you still have **`answers.jsonl`**, rename it to **`stage_2_audit.jsonl`** (same JSONL content). Tools **do not** read **`answers.jsonl`** ([master plan step 6 §6.1](../plans/ingest_refactor_master_plan.md)).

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

## `configuration.yaml` (per experiment)

**Location:** `data/datasets/{dataset_id}/configuration.yaml` (frozen snapshot created by stage 3; prompt paths are basenames beside the file).

**Phase 2 requires** `schema_version: 2` and **`approach: multi-turn`** \| **`summarize`**, plus `experiment`, `provider`, `generation`, `system_prompt_file`, `user_prompt_file`, `input`, `agent_ids_config`, and optional quality / normalizer flags — validated by [`dataset_config.py`](../../server/training/data/dataset_config.py). Source template in-repo: [`config/configuration.yaml`](../../server/config/configuration.yaml).

---

## `chatml.jsonl` (primary SFT input)

**Location:** `data/datasets/{dataset_id}/chatml.jsonl`.

**Produced by:** `select-answers` (Phase 2). Each line is one JSON object: Hugging Face–style **`messages`** (`role` / `content` for `system`, `user`, `assistant` turns built in ingest), plus **`ticket_id`**, **`comment_idx`**, **`answered`** (bool), **`question_quality`** (`high` \| `med` \| `low`), and **`question_quality_confidence`**. Text normalization and HTML stripping happen **only** in ingest — not in `export-sft`. There is **no** `llm_response` field here; raw gold-selection JSON from the LLM lives on **`stage_2_audit.jsonl`** as **`llm_response`**. For rate-limit / `max_tokens` notes and measured `llm_response` lengths, see [openai_rate_limits.md](openai_rate_limits.md).

---

## 2. `stage_2_audit.jsonl` (per experiment)

**Location:** `data/datasets/{dataset_id}/stage_2_audit.jsonl`.

**Format:** one JSON object per line, **append-only** across resumed runs; last row per `ticket_id` wins when deduplicating (see `select-answers` implementation). This is the **authoritative audit log** for gold selection and grading in Phase 2.

Schema for successful LLM output is defined in [`select_answer_schema.py`](../../server/training/data/select_answer_schema.py) (`answered`, `comment_idx`, `confidence`, `reasoning`, `ticket_summary`, `comments_summary`). Persisted rows are flattened and include provenance fields (plus Phase 2 fields such as **`question_quality`** where applicable).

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

### On-disk filename: `answers.jsonl` → `stage_2_audit.jsonl`

Stage 3 writes **`stage_2_audit.jsonl`** (and **`chatml.jsonl`**). If an old tree only has **`answers.jsonl`**, **rename** it to **`stage_2_audit.jsonl`**; dataset utilities require the new name and will not read **`answers.jsonl`** ([`resolve_audit_jsonl_path`](../../server/training/data/data_preparation_layout.py)).

---

## 3. Join and how labels map to the thread

- **Join:** `stage_2_audit.jsonl` / **`chatml.jsonl`** `ticket_id` = `tickets.ndjson` line’s `ticket.id`.
- **Gold text:** For a valid audit row, the reference agent message is `comments[comment_idx].body` on the matching ticket record.
- **Temporal cut for training:** For methodology around context before the gold reply, see [ticket_answering_methodology.md §3 Approach A](ticket_answering_methodology.md#approach-a--full-thread-supervised-fine-tuning-gold-agent-reply) (legacy framing); Phase 2 **`chatml.jsonl`** rows encode the chosen structure in ingest.

Not every ticket in `tickets.ndjson` has a completed row in **`stage_2_audit.jsonl`** (labeled subset is smaller).

---

## 4. Ingest `approach` (`multi-turn` / `summarize`)

| Layer | Meaning |
|-------|--------|
| **Phase 2 `configuration.yaml`** | **`approach: multi-turn`** — thread-style ChatML rows; **`approach: summarize`** — summary-conditioned rows using LLM-written `ticket_summary` / `comments_summary` from gold selection. |
| **`training_config.yaml`** (Stage 6 / 9 / 10) | **`approach: multi-turn`** \| **`summarize`** (required). Legacy **`C`** / **`D`** are accepted as **aliases** for the same two shapes when **`training.train sft`** must materialize **generic** rows that lack prebuilt **`messages`**. **`A`** / **`B`** text-blob materialization was removed ([master plan step 6](../plans/ingest_refactor_master_plan.md)). |

**Historical** (pre–Phase 2 generic export): single user-blob vs summary-blob prompting was documented as “Approach A” vs “Approach B” — see [historical-approach-a-full-thread.md](historical-approach-a-full-thread.md) and [historical-approach-b-summary.md](historical-approach-b-summary.md) (**archived**). Methodology discussion: [ticket_answering_methodology.md §3](ticket_answering_methodology.md#3-three-possible-training--testing-approaches).

---

## 5. SFT JSONL (`export-sft` → training)

**`export-sft`** (`python -m training.data export-sft`, e.g. `./5-export-sft.zsh <dataset-dir>`) reads **`chatml.jsonl`** and the dataset’s **`configuration.yaml`** (for `input` → `tickets.ndjson`, date windows, etc.). It **does not** rebuild prompts from raw Zendesk or run body strip; it only **filters** (rows with **`suppressed: true`** are omitted from train/val/test; platinum exclusions; optional **`--trainable-only`** = `answered` true and not suppressed; **`--min-quality`** defaulting to **`med`** on `question_quality`; optional date / `--as-of`) and **splits** (hash or temporal, default ratios 0.85 / 0.10 / 0.05). Rows already contain HF chat **`messages`** (`system` / `user` / `assistant`); export passes them through and writes `server/data/datasets/{dataset_id}/sft/{train,val,test,excluded}.jsonl`. If [`platinum.jsonl`](#6-platinum-ground-truth-platinumjsonl) has a non-excluded row for a ticket, the **last `assistant`** turn is replaced with **`ideal_response`** before emitting `messages`. **`export_manifest.json`** (schema version **7**) records `export_row_format: "chatml_messages"`, **`chatml_jsonl`**, **`chatml_sha256`**, `min_quality`, `trainable_only`, splits, skip counts, and optional `platinum`.

**Retired:** The legacy **`export-unsloth-data`** CLI (which wrote **`unsloth-data.jsonl`**) was removed; stage 3 already emits **`chatml.jsonl`**. For LoRA SFT, use **`export-sft`** then `./6-train-sft.zsh` (see [ingest_refactor_retire_export_unsloth_data.md](../plans/completed/ingest_refactor_retire_export_unsloth_data.md)).

**Stage 6** ([`python -m training.train sft`](../../server/training/train/sft.py)) loads `sft/train.jsonl` (and optional `val.jsonl`). Rows from **`export-sft`** contain **`messages`**; the trainer uses them **as-is**. The **`approach`** field in `training_config.yaml` is used only when a JSONL row **omits** **`messages`** (rare); then **`build_messages_from_generic_row`** uses **`multi-turn`** / **`summarize`** or legacy **`C`** / **`D`** aliases — not **A** / **B** ([step 6](../plans/ingest_refactor_master_plan.md)).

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
  "suppressed": false,
  "gold_from_role": "agent",
  "question_quality": "high",
  "question_quality_confidence": "high"
}
```

Default output path: `server/data/datasets/{dataset_id}/sft/{train,val,test}.jsonl`. Use `./6-train-sft.zsh <experiment-dir>` so `training_config.yaml` supplies `dataset_dir` and `base_model` (and `approach` for tooling that still expects it).

### Tests (Phase 4 split / export)

From `server/`:  
`pytest training/tests/test_export_sft.py training/tests/test_chatml_sft_export.py training/tests/test_export_sft_cli.py training/tests/test_export_sft_answered_only.py training/tests/test_export_sft_no_formatting.py training/tests/test_export_sft_integration.py training/tests/test_compare_processed.py training/tests/test_ingest_chatml_pipeline.py training/tests/test_chatml_builders.py training/tests/test_sft_chatml_audit.py -v`

**Legacy manifests:** Older **`export_manifest.json`** (schema version &lt; 7) may use older key names. Current **`export-sft`** reads **`chatml.jsonl`** and does not join a separate audit file into SFT rows (audit remains in **`stage_2_audit.jsonl`** for tooling and provenance).

---

## 6. Platinum ground truth (`platinum.jsonl`)

**Location:** `server/data/platinum/platinum.jsonl` (relative to `server/`).

**Role:** Optional **manual** gold replies keyed by `ticket_id`. When present, **export-sft** applies `ideal_response` to the **last assistant** turn when emitting HF **`messages`**, and Stage 10 still uses platinum as the generation/judge **gold** (aligned when the dataset was exported after curation). Empty or missing file means “no overrides.”

**Format:** One JSON object per line; **last row per `ticket_id` wins** (same append-only convention as other dataset JSONL files).

| Field | Type | Description |
|-------|------|-------------|
| `ticket_id` | int | Join key to `tickets.ndjson` / SFT rows. |
| `ideal_response` | string | Canonical reply text (platinum gold). |
| `rubric_points` | array of strings | Reserved; use `[]` until wired (see [evaluation.md](evaluation.md)). |
| `updated_at` | string | ISO 8601 timestamp. |
| `source` | string (optional) | e.g. `manual`, `imported`. |
| `excluded` | boolean (optional) | If **true**, no SFT rows for this `ticket_id` are emitted by **export-sft** (all splits); stage 10 **evaluate** drops matching rows from eval datasets when loading platinum, and **generate-batch** skips those examples. `ideal_response` may be `""`. Does not edit **`stage_2_audit.jsonl`** or **`chatml.jsonl`**. |

**Strategy and pipeline behavior:** [evaluation.md](evaluation.md).

---

## Snapshot counts (optional)

Labeled export size and class balance drift over time. For one snapshot, see [ticket_answering_methodology.md §6](ticket_answering_methodology.md#6-quick-empirical-notes-this-export-only). Re-count from **`chatml.jsonl`** and **`stage_2_audit.jsonl`** when reporting results.
