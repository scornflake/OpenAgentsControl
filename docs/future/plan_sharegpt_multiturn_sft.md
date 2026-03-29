# Future plan: ShareGPT-style multi-turn SFT

## Disclaimer

This file lives under `docs/future/` — a **private backlog** note, not a product spec or committed roadmap. If anything here disagrees with code or primary docs under `docs/`, **the codebase and main docs win**. See [`AGENTS.md`](AGENTS.md).

## Current pipeline (brief)

1. **`answers.jsonl`** (per processed dataset, e.g. after stage 4) holds the **supervision pointer** for each training example: `ticket_id`, `comment_idx`, `answered`, LLM summaries, confidence, etc. It answers “which ticket,” “which comment is the target reply,” and filtering metadata — not the full tokenized chat.

2. **`export-sft`** ([`server/training/data/export_sft.py`](../../server/training/data/export_sft.py)) joins the tickets NDJSON with `answers.jsonl` and writes generic Stage-5 rows under `sft/`. On-disk **`tickets.ndjson`** still has Zendesk `ticket.description` and full `comments[]`. In each **generic row**, for `comment_idx >= 1`, **`ticket.description`** is the opening thread text from **`comments[0].body`** (after body strip), and **`prior_comments`** lists **`comments[1..comment_idx-1]`** only — so the first comment is **not** duplicated in `prior_comments`. For **`comment_idx == 0`**, **`ticket.description`** stays the Zendesk field and **`prior_comments`** is empty. See [DATA_FORMAT.md §5](../training/DATA_FORMAT.md) and `export_manifest.json` (`ticket_description_projection`, schema version).

3. **`sft.py`** ([`server/training/train/sft.py`](../../server/training/train/sft.py)) loads that generic JSONL and uses `--approach A|B|C|D`. Approach **A** materializes chat messages via [`build_messages_from_generic_row`](../../server/training/prompts/ticket_user_prompt.py): **one `user` message** with subject, optional **`Initial message:`** (from generic `ticket.description`), **`Thread so far:`** with `[Customer]/[Agent]` lines for **`prior_comments`**, plus **one `assistant` message** for the target reply.

## Idea: multi-turn / ShareGPT-style rows

The **semantic** task stays the same: given everything before `comment_idx`, predict the agent reply at that index (or a placeholder for unanswered rows).

The **serialization** would change: instead of embedding the whole prior thread inside a single `user` string, represent the history as **alternating chat turns** — e.g. standard `messages` with `role` `user` / `assistant`, or ShareGPT-style `conversations` with `from` `human` / `gpt` — one segment per comment through the supervised cut point.

**Why consider it**

- Chat templates apply **explicit role tokens** per turn; the model sees structural boundaries between customer and agent speech rather than only bracket labels inside one user blob.
- Training matches **native multi-turn** inference if the product eventually drives the model with real turn boundaries instead of the Approach A string format.

This does not magically fix mis-labeled authors; role assignment still comes from the same ticket + agent-id rules as today.

## What likely stays vs changes

| Layer | Likely role |
|--------|----------------|
| **`answers.jsonl`** | **Can stay** as-is for this idea: it already identifies `ticket_id` + `comment_idx` (and filters). No inherent need to move stage 3/4 to a ShareGPT schema. |
| **SFT export** (`export-sft` output) | **Would change** if you commit to multi-turn: new row shape (e.g. `messages` or `conversations`), plus clear rules for **which tokens are supervised** (typically last assistant turn only). |
| **Training** (`sft.py` + dataset mapping) | **Would change**: today assumes generic rows and `build_messages_from_generic_row`; a multi-turn path would map JSONL rows to chat `messages` (or use TRL/Unsloth helpers that accept ShareGPT) and keep **loss masking** consistent with the format. |
| **Manifest / provenance** | If `train.jsonl` schema changes, bump or extend export manifest versioning as needed. |

**Related code in-repo:** [`export-unsloth-data --conversations`](../../server/training/data/export_unsloth_data.py) builds ShareGPT-shaped `conversations` (system + human/gpt through `comment_idx`) from the same inputs. **Flat** mode sets **`ticket_desc`** with the same opening-text rule as generic `ticket.description` (`flat_export_ticket_desc`). It is **not** wired into `sft.py` today (default `3-export-unsloth-data.zsh` uses flat rows without `--conversations`).

## Open questions / risks

1. **Unanswered rows** — Generic export uses `y_none` for `assistant_target` where `answered` is false. A multi-turn format must still define **what is supervised** (e.g. empty assistant, special token, or skip) without confusing the trainer’s masking.

2. **Train / deploy alignment** — If production UIs (e.g. [`chat_local`](../../server/training/train/chat_local.py)) keep using Approach A-style **single user** prompts, multi-turn-only training may induce **distribution shift** unless inference moves to the same turn structure.

3. **Schema and splits** — Hash/temporal splits and filters keyed off `answers.jsonl` can remain; validating end-to-end behavior and updating any tooling that assumes generic SFT columns is extra work.

4. **Approach B** — Summary-conditioned (B) rows are a different axis; this note focuses on replacing Approach A’s **flattened thread** with **explicit turns**, not on dropping B.

## Related

- Near-term tasks: [`docs/TODO.md`](../TODO.md)
- Stage 4 / `answers.jsonl` labeling tradeoffs: [`plan_stage4_labeling_approach.md`](plan_stage4_labeling_approach.md)
