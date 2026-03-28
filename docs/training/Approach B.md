# Approach B — Summary-conditioned user prompt

Definitive description of **Approach B** in this repo: what it is for, what data it uses, how training builds prompts, and what you must match at inference.

See also: [Approach A.md](Approach%20A.md), [Approach C.md](Approach%20C.md), [Approach D.md](Approach%20D.md), [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md](DATA_FORMAT.md).

## What Approach B means

**Approach B** trains the model to write the **next agent reply** given:

- Ticket **subject** (and the same fixed **tags** line as in code), and  
- A **problem summary** — in training, this is the **`ticket_summary`** field from `answers.jsonl` (produced during labeling, typically LLM-written).

It does **not** put the full prior thread in the user prompt. That reduces context size and can be cheaper at inference, but the summary is an **additional model-dependent signal** (distribution shift if the summarizer changes). The task (“produce the next agent reply”) is implied by SFT: the model predicts the assistant turn from subject, tags, and problem summary.

## Inputs (data pipeline)

1. **`tickets.ndjson`** — Same source as Approach A (for targets, audits, and fields on generic rows).
2. **`answers.jsonl`** — Must include a usable **`ticket_summary`** string for rows you train on with Approach B. If `ticket_summary` is missing or wrong, the user prompt is wrong (see `build_messages_from_generic_row` for Approach B in `ticket_user_prompt.py`).
3. **Stage 5** — Same generic JSONL export as Approach A; each row includes `prior_comments` (for Approach A) **and** `ticket_summary` (for Approach B).
4. **Shared config** — Same system prompt, `y_none`, body strip, etc.

## How the user message is built (ground truth: code)

Implementation: `format_approach_b` in `server/training/prompts/ticket_user_prompt.py`.

- `Subject: …`
- **`Tags: (none)`** (same hardcoded tags line as Approach A in current code).
- **`Problem summary:`** + `ticket_summary` from the label row.

## Training step (Stage 6)

- `training_config.yaml` sets `approach: B`.
- `./6-train-sft.zsh` passes `--approach B` into `sft.py`, which calls `build_messages_from_generic_row(..., approach="B")`.
- Same LoRA SFT stack, `max_seq` drop behavior, and artifacts layout as Approach A.

## Assistant target

Identical to Approach A: gold agent body or **`y_none`** when `answered == false`.

## Expected outputs

Same as Approach A: adapter and run metadata under `<experiment-dir>/artifacts/`; downstream merge/GGUF are separate steps.

## Inference parity

You must supply a **problem summary** produced the same way you expect in production (your summarizer, human summary, etc.). It need not match historical `ticket_summary` byte-for-byte, but it should be the **same kind** of signal; otherwise metrics and behavior can be misleading.

**Project CLI:** `python -m training.train chat` reads **`approach`** from `training_config.yaml`. For Approach B, it prompts for **summary** text (or `--summary` for one-shot) together with subject/tags.

## Example experiment in this repo

`server/data/experiments/qwen35-b/training_config.yaml` — `approach: B` with `dataset_dir: data/processed/openai-4o`. The dataset id does **not** define B; **`approach: B`** in `training_config.yaml` does.

## When to prefer B vs A

- **B:** Shorter prompts; inference aligned with a **summary-first** product.  
- **A:** Richer thread context; better when nuance lives in the full conversation and summaries are unreliable.

Tradeoffs: [ticket_answering_methodology.md](ticket_answering_methodology.md), [DATA_FORMAT.md §4](DATA_FORMAT.md).
