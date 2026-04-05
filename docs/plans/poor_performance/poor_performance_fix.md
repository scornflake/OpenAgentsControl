# Plan: addressing poor SFT and eval results (multi-turn vs summarized)

**Context:** Fine-tunes on [`server/data/datasets/openai-4o`](../../../server/data/datasets/openai-4o) (multi-turn) and [`server/data/datasets/openai-4o-summarized`](../../../server/data/datasets/openai-4o-summarized) (summarize) have produced weak outcomes; multi-turn often looks worse than summarized. This document captures **root causes** grounded in the ChatML builders, training path, and batch generation code—not only hyperparameters.

**Related docs:** [SFT data flow and prompt contracts](../../training/sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md §5](../../training/DATA_FORMAT.md), [select answer schema](../../../server/training/data/select_answer_schema.py).

---

## 1. Multi-turn + `gold_from_role: customer` breaks the assistant-SFT and eval contracts

### What the code does

In [`server/training/ingest/chatml.py`](../../../server/training/ingest/chatml.py), `build_multi_turn_row` appends the chosen gold comment as the **last** message, but its role is **`assistant` only when the gold is an agent comment**; otherwise it is **`user`**:

```python
final_role = "assistant" if gold_from_role == "agent" else "user"
messages.append(_msg(final_role, gold_nc.text))
```

On a representative export (`openai-4o` `sft/train.jsonl`), **customer** and **agent** gold rows are both large fractions of the train split (on the order of half each), so many examples end with a **terminal `user` turn**, not a terminal `assistant` turn.

### Why that hurts training

[`docs/training/sft_data_flow_and_prompt_contracts.md`](../../training/sft_data_flow_and_prompt_contracts.md) states that SFT uses the chat template with `add_generation_prompt=False` and that cross-entropy applies to the **assistant** span (TRL/Unsloth chat-templated SFT). The same doc describes the conversation as going through the **gold assistant** turn. When the gold comment is encoded as **`user`**, the selected gold text is **not** the supervised assistant completion: loss falls on **earlier** assistant turns in the thread, not on the label the pipeline chose as “gold.” The model does not learn “emit this gold reply as the assistant” for those rows.

### Why that hurts offline eval

[`server/training/train/generate_batch.py`](../../../server/training/train/generate_batch.py) defines `gold_text` by scanning backward for the **last `assistant`** message only. For customer-gold multi-turn rows, that is typically the **previous agent message**, not the selected gold (customer) comment.

Prompt construction uses:

- If the last message is `assistant`, strip it for conditioning.
- Otherwise use **all** messages (including a final `user` gold).

So for customer-gold rows, generation can be conditioned on the full thread **including** the final customer comment, while **`gold` for scoring is still the last assistant in the transcript**—a **reference mismatch**. Summarize rows always end with `assistant`, so this particular bug pattern **does not** apply there, which can make **multi-turn look systematically worse** in automated comparisons even when both setups are weak.

### Fix direction (planning only)

- **Training:** Align supervision with the task definition: either (a) only export rows where the gold is an agent reply, (b) reframe customer-gold examples so the trainable target is explicitly the next **assistant** turn (if one exists in data), or (c) use a loss setup that supervises the intended span (if you intentionally want to predict a non-assistant token block—unusual for “support agent” SFT).
- **Eval:** Derive reference text from the same definition as stage 3 (e.g. use `gold_from_role` and the last `user` vs last `assistant` content consistently), or use [`sft_supervision_content`](../../../server/training/data/chatml_sft_export.py) semantics so train and eval agree.

---

## 2. Summarize supervision is often not “agent reply” text

[`server/training/ingest/chatml.py`](../../../server/training/ingest/chatml.py) `build_summarize_row` always places `comments_summary` in the **`assistant`** role. The JSON schema in [`server/training/data/select_answer_schema.py`](../../../server/training/data/select_answer_schema.py) instructs the selector model to phrase `comments_summary` differently for staff vs customer gold; for **customer** gold it asks for **outcome-first / resolution-first** wording.

That produces short, coherent **assistant** slots that read like **resolution summaries**, not necessarily what a human agent would type next. Training can look **cleaner** than noisy multi-turn (and eval `gold_text` aligns with the last assistant), but quality can still be **bad** on rubrics that expect real agent voice, steps, or tone. Multi-turn agent-gold rows at least use raw agent prose when the label is correct—when the alignment issues in §1 do not apply.

### Fix direction

- Tighten the schema or a second pass so `comments_summary` in the assistant slot matches the **inference task** (e.g. always “next agent message” style).
- Or change the task definition to “summarize resolution” everywhere (train, chat UI, eval prompts) so behavior is consistent.

---

## 3. Data yield, curation, and model capacity

Export manifests under `server/data/datasets/*/sft/export_manifest.json` show large **`suppressed`** and **`quality_below_floor`** skip counts relative to retained train rows. **Platinum** overrides apply to only a handful of tickets in those manifests, so there is little human correction of gold.

Training configs (e.g. [`server/data/experiments/openai4o-multi-turn/training_config.yaml`](../../../server/data/experiments/openai4o-multi-turn/training_config.yaml)) use a **small** base model (**Qwen3.5-0.8B**), **LoRA**, and **long** `max_seq` (6144). Multi-turn threads add quoted email, signatures, and length; summarized rows collapse that into short paraphrases. A small model on long, noisy context gets a **harder** optimization problem than summarize, **on top of** the misalignment in §1.

### Fix direction

- Improve upstream data (suppression rules, quality floor, body strip) and/or **platinum** coverage where labels are wrong.
- Try larger bases or shorter effective context (strip harder, or cap turns) once §1–§2 are sane.
- Note: `chat_system_message_extra` in experiment YAML is documented as affecting stage 9 chat only, **not** SFT—avoid expecting it to fix a train/inference system prompt mismatch without changing training data or eval prompts.

---

## Suggested priority

1. **Fix multi-turn customer-gold alignment** for SFT loss and for `generate_batch` (and any merged-HF path that shares the same gold/prompt rules).
2. **Clarify summarize target** (agent reply vs outcome summary) and make schema + eval + chat consistent.
3. **Iterate on data volume/quality and model size** after the label and metric pipeline are trustworthy.

Update this plan when manifests, row counts, or trainer masking behavior change.
