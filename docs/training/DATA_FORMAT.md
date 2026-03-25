# Data formats (processed tickets, labels, and SFT export)

This document is the **field-level** reference for on-disk artifacts used to build training and evaluation data. **Training methodology** (temporal cut, abstention target \(y_{\mathrm{none}}\), splits, metrics) lives in [ticket_answering_methodology.md](ticket_answering_methodology.md).

**Layout:**

1. [`tickets.ndjson`](#1-ticketsndjson) — stage 2: one Zendesk ticket per line (projected fields).
2. [`answers.jsonl`](#2-answersjsonl-per-experiment) — stage 4: one labeled row per ticket (subset of tickets), keyed by `ticket_id`.
3. [Join and label use](#3-join-and-how-labels-map-to-the-thread) — how `comment_idx` relates to `comments[]`.
4. [Approach A vs B](#4-approach-a-full-thread-vs-approach-b-summary-conditioned) — what differs when you build prompts (see [ticket_answering_methodology.md](ticket_answering_methodology.md) for full detail).
5. [Derived `messages` JSONL](#5-derived-messages-jsonl-sft--trl) — chat JSONL for TRL / Unsloth (`train.jsonl`, eval files).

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

**Location:** `data/experiments/{experiment}/answers.jsonl`.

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

When the model output cannot be validated, a stub row is still appended for debugging (and the same ticket is listed in `parse_failures.jsonl`). Stub rows include e.g. `parse_failed`, `parse_failure_reason`, `source: "llm_parse_fail"`, nullable `comment_idx` / `answered` / summaries, and raw `llm_response`. These rows **do not** count as mapped labels until a later successful row exists for the same `ticket_id` (see [`server/data/experiments/README.md`](../../server/data/experiments/README.md)).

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
| **Prompt** | Serialized thread `comments[0..comment_idx-1]` + ticket metadata (subject, tags, etc.). | Primarily `ticket_summary` (+ optional `subject` / tags); **omit** or minimize full `comments[]` unless you add a small grounding snippet. |
| **Target** | Normalized `comments[comment_idx].body`, or a canonical abstention string when `answered == false`. | Same targets. |
| **Tradeoff** | Richest context; best for nuanced threads. | Cheaper inference; **summaries are LLM-generated** — distribution shift if the summarizer changes. |

Details, loss, and evaluation: [ticket_answering_methodology.md §3](ticket_answering_methodology.md#3-three-possible-training--testing-approaches).

---

## 5. Derived `messages` JSONL (SFT / TRL)

Downstream tools (e.g. [`python -m training.train sft`](../../server/training/train/sft.py)) expect **JSON lines** where each object has a `messages` array: `system`, `user`, `assistant` (and optionally extra turns). Exporter rows may also include **`ticket_id`**, **`ticket_prompt`** (duplicate of the user turn for eval/judge), **`approach`**, and **`answered`** — optional but recommended.

There is **no single** global user template: the **user** `content` must match the approach (A or B) and the **template version** you commit to for inference.

- **Loss masking:** Typically train cross-entropy only on the **assistant** span (gold reply or \(y_{\mathrm{none}}\)).
- **Inference / eval:** Build prompts with `messages[:-1]` (drop gold assistant) so the model predicts the reply.

### Example sketch — Approach A (full thread)

Illustrative only; field order and wording should stay consistent across train and inference.

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a support agent for …"
    },
    {
      "role": "user",
      "content": "Subject: …\n\nThread so far:\n[Customer] …\n[Agent] …\n\nWrite the next agent reply."
    },
    {
      "role": "assistant",
      "content": "<normalized text from comments[comment_idx].body, or canonical abstention if answered is false>"
    }
  ]
}
```

### Example sketch — Approach B (summary-conditioned)

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a support agent for …"
    },
    {
      "role": "user",
      "content": "Subject: …\n\nProblem summary:\n<ticket_summary from answers.jsonl>\n\nWrite the next agent reply."
    },
    {
      "role": "assistant",
      "content": "<same as Approach A>"
    }
  ]
}
```

Default output: `server/data/experiments/{experiment}/sft/{train,val,test}.jsonl` from `python -m training.data export-sft` (see [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py)). Point `python -m training.train sft` at `.../sft/train.jsonl` (and optionally `.../sft/val.jsonl` for eval).

---

## Snapshot counts (optional)

Labeled export size and class balance drift over time. For one snapshot, see [ticket_answering_methodology.md §6](ticket_answering_methodology.md#6-quick-empirical-notes-this-export-only). Re-count from `answers.jsonl` when reporting results.
