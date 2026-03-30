# Training data flow and prompt contracts

## Current pipeline (Phase 2)

Stage 3 writes **`sharegpt.jsonl`** and **`stage_2_audit.jsonl`** from **`configuration.yaml`** (`schema_version: 2`, **`approach: multi-turn`** \| **`summarize`**). Stage 5 **`export-sft`** reads **`sharegpt.jsonl`** (+ dataset config, `tickets.ndjson`, filters) and writes **`sft/{train,val,test}.jsonl`** with Hugging Face **`messages`** already populated. Stage 6 **`python -m training.train sft`** consumes those rows **as-is** when **`messages`** is present.

Field-level schemas and paths: [DATA_FORMAT.md](DATA_FORMAT.md) §5. Generic-row materialization (no prebuilt **`messages`**) uses **`build_messages_from_generic_row`** in [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) with **`multi-turn`** / **`summarize`** or legacy **`C`** / **`D`** aliases only — **A**/**B** text-blob paths were removed ([master plan step 6](../plans/ingest_refactor_master_plan.md)).

---

## From `messages` to training loss (Stage 6)

When each JSONL line already has **`messages`** (normal after **`export-sft`**):

1. **`datasets.load_dataset("json", …)`** loads rows.
2. A **`Dataset.map`** may add **`ticket_prompt`** / metadata; chat rows are unchanged if **`messages`** is complete.
3. [`trl_compat`](../../server/training/train/trl_compat.py) maps **`messages`** → **`text`** with **`tokenizer.apply_chat_template(..., tokenize=False, add_generation_prompt=False)`**.
4. **`SFTTrainer`** trains on the **`text`** column (`dataset_text_field="text"`).

**`add_generation_prompt=False`** is required for supervised fine-tuning: the template must include the **full** conversation through the **gold assistant** turn (teacher forcing on that completion). For **inference** (no gold in the prompt), use **`add_generation_prompt=True`** so the model continues after the user turn.

**Loss masking:** Cross-entropy applies to the **assistant** span (conditioned on system + user); exact masking is handled inside TRL/Unsloth for chat-templated SFT — you do not hand-roll masks when using this stack.

**Base model:** The chat template and special tokens depend on the **`--model`** / tokenizer family (e.g. Llama vs Qwen); training and inference should use a **compatible** template family.

---

## Parity with inference (`training.train chat`)

Local chat loads **`training_config.yaml`** (**`approach: multi-turn`** \| **`summarize`**) and uses **`sft/export_manifest.json`** for system-prompt provenance when available. Web and terminal UIs build prompts in the **multi-turn** or **summarize** shapes aligned with training ([`chat_local.py`](../../server/training/train/chat_local.py)).

---

## Historical reference (pre–ShareGPT-first export)

Older documentation described a **generic-row** path: Stage 5 joined **`tickets.ndjson`** + audit labels into rows with **`system_prompt`**, **`ticket`**, **`prior_comments`**, **`ticket_summary`**, **`assistant_target`**, and materialized **`messages`** at SFT time with **`--approach A|B|C|D`**. **`export-sft`** no longer emits that as the primary flow; **`answers.jsonl`** is not a reader for tooling — rename on-disk files to **`stage_2_audit.jsonl`**.

Archived methodology write-ups (concepts only; code paths for **A**/**B** removed):

- [historical-approach-a-full-thread.md](historical-approach-a-full-thread.md) — historical “full-thread blob” framing  
- [historical-approach-b-summary.md](historical-approach-b-summary.md) — historical “summary blob” framing  
- [multi-turn-generic-row.md](multi-turn-generic-row.md), [summarize-generic-row.md](summarize-generic-row.md) — map to **multi-turn** / **summarize** + generic-row **C**/**D** aliases  

Batch generation ([`generate_batch.py`](../../server/training/train/generate_batch.py)) and stage 10 **evaluate** expect **`messages`** on disk or build eval rows consistently with training; see [evaluation.md](evaluation.md).

---

## Source index

| Topic | Location |
|-------|----------|
| ShareGPT + SFT export | [`export_sft.py`](../../server/training/data/export_sft.py) |
| Generic row → `messages` | [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) (`build_messages_from_generic_row`) |
| Chat template in training | [`trl_compat.py`](../../server/training/train/trl_compat.py) |
| SFT CLI | [`sft.py`](../../server/training/train/sft.py) |
| Local chat | [`chat_local.py`](../../server/training/train/chat_local.py) |
