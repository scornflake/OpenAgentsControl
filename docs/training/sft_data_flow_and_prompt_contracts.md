# Training data flow and prompt contracts (reference)

> **Current pipeline (Phase 2 ingest):** Stage 3 writes **`sharegpt.jsonl`** and **`stage_2_audit.jsonl`** from **`configuration.yaml`** (`schema_version: 2`, **`approach: multi-turn`** \| **`summarize`**). Stage 5 **`export-sft`** reads **`sharegpt.jsonl`** (+ dataset config and `tickets.ndjson`) and writes **`sft/{train,val,test}.jsonl`** with Hugging Face **`messages`** already populated. Stage 6 **`training.train sft`** consumes those rows **as-is**. Field-level detail: [DATA_FORMAT.md](DATA_FORMAT.md) §5.

> **Below — legacy path:** Generic-row SFT built from **`answers.jsonl`** + tickets, **`export_sft._build_generic_row`**, and **`--approach A|B|C|D`** materialization in the trainer. Still relevant for older experiments and for chat/eval code until [ingest refactor legacy cleanup §2](../plans/ingest_refactor_legacy_cleanup.md) is complete.

---

This document traces how supervised examples move from **`train.jsonl`** into the **SFT training step** for the **legacy generic-row** path, and what you must supply at **inference** (interactive chat or API) for **Approach A** (full thread, single user blob), **Approach B** (summary-conditioned, single user), **Approach C** (multi-turn full thread), and **Approach D** (multi-turn summary-conditioned).

**Definitive approach write-ups:** [Approach A.md](Approach%20A.md), [Approach B.md](Approach%20B.md), [Approach C.md](Approach%20C.md), [Approach D.md](Approach%20D.md). Companion docs: field schemas in [DATA_FORMAT.md](DATA_FORMAT.md), methodology in [ticket_answering_methodology.md](ticket_answering_methodology.md).

**Important (legacy generic rows):** Where Stage 5 (`export-sft`) emitted **generic** JSON lines (no pre-baked `messages`), Stage 6 (`training.train sft`) materialized chat **`messages`** from each row using `--approach A|B|C|D`. On-disk `train.jsonl` was the **same file** for all approaches; choosing the wrong `--approach` misaligns prompts. **ShareGPT-first exports** use prebuilt **`messages`** instead; see the callout above.

---

## 1. End-to-end pipeline

```mermaid
flowchart LR
  subgraph sources["Labeled sources"]
    ND["tickets.ndjson"]
    ANS["answers.jsonl"]
  end
  subgraph export["Stage 5: export-sft"]
    EXP["export_sft._build_generic_row"]
    CFG["config/sft_export.yaml\n+ sft_system.txt"]
  end
  subgraph artifacts["Dataset `sft/`"]
    TRAIN["train.jsonl\n(generic rows)"]
    MAN["export_manifest.json"]
  end
  subgraph train_step["Stage 6: SFT"]
    DS["datasets.load_dataset JSONL"]
    MAT["Dataset.map:\ngeneric row → messages\n(build_messages_from_generic_row)"]
    MAP["Dataset.map:\nmessages → text\n(apply_chat_template,\nadd_generation_prompt=False)"]
    TRL["TRL SFTTrainer\n(dataset_text_field=text)"]
  end
  ND --> EXP
  ANS --> EXP
  CFG --> EXP
  EXP --> TRAIN
  EXP --> MAN
  TRAIN --> DS
  DS --> MAT
  MAT --> MAP
  MAP --> TRL
```

1. **Inputs:** `answers.jsonl` (labels: `ticket_id`, `answered`, `comment_idx`, `ticket_summary`, …) joins to **`tickets.ndjson`** on `ticket.id`.
2. **`python -m training.data export-sft`** (see [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py)) builds one **generic** row per labeled ticket (fields such as `system_prompt`, `ticket`, `prior_comments`, `ticket_summary`, `assistant_target`, …). Writes `train.jsonl`, `val.jsonl`, `test.jsonl` and **`export_manifest.json`** (hashes, split settings, counts, and projection hints such as `ticket_description_projection` — **not** which approach you will train with).
3. **`python -m training.train sft --data …/train.jsonl --approach A|B|C|D`** loads JSON lines, **maps** each row to **`messages`** via **`build_messages_from_generic_row`** ([`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py)), then maps **`messages`** → **`text`** with **`tokenizer.apply_chat_template(..., add_generation_prompt=False)`** ([`trl_compat.py`](../../server/training/train/trl_compat.py)). `SFTTrainer` trains on the **`text`** column only.

---

## 2. What one line of `train.jsonl` contains (Stage 5 output)

Each line is a JSON object: **generic** schema, **no** `messages` array yet. Main fields (see [`export_sft.py`](../../server/training/data/export_sft.py) `_build_generic_row`):

| Key | Purpose |
|-----|---------|
| **`system_prompt`** | Full system string (same as `sft_export.yaml` / `sft_system.txt`). |
| **`ticket`** | `subject`, `tags`, `description` — **opening message** for A/C (`comments[0]` when `comment_idx >= 1`, else Zendesk description; see [DATA_FORMAT.md](DATA_FORMAT.md)). |
| **`prior_comments`** | `comments[1..comment_idx-1]` only (role, public, body) — used for **Approach A** and **C**. |
| **`ticket_summary`** | From `answers.jsonl` — used for **Approach B**. |
| **`assistant_target`** | Gold reply text or `y_none` when `answered == false`. |
| **`ticket_id`**, **`comment_idx`**, **`answered`**, **`target_public`** | Traceability / audits. |

The training script ([`server/training/train/sft.py`](../../server/training/train/sft.py)) loads JSONL with `datasets.load_dataset("json", …)`, maps each row to **`messages`** (three turns) using **`--approach`**, adds **`ticket_prompt`** (= user content), then [`trl_compat.build_sft_trainer`](../../server/training/train/trl_compat.py) maps **`messages`** → **`text`**. The `SFTTrainer` dataset ends up with **`text`** only; generic fields are dropped after templating.

---

## 3. How examples are built — export vs materialization (Approach A vs B)

- **Export:** [`_build_generic_row`](../../server/training/data/export_sft.py) joins `tickets.ndjson` + `answers.jsonl`, applies body strip / filters, and writes **one generic row per ticket** with **`prior_comments`**, **`ticket_summary`**, **`assistant_target`**, etc. Export does **not** choose A or B.
- **Materialization:** At SFT time, **`build_messages_from_generic_row`** in [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) turns a generic row into **`[system, user, assistant]`** — **Approach A** uses `prior_comments` → `format_approach_a…`; **Approach B** uses `ticket_summary` → `format_approach_b`.

### 3.1 Shared pieces

- **System prompt:** Text from **`system_prompt_file`** in [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) (default [`server/config/prompts/sft_system.txt`](../../server/config/prompts/sft_system.txt)). Same file is hashed into **`export_manifest.json`** so inference can verify nothing drifted.
- **Temporal cut:** For index `k = comment_idx`, the generic row puts the opening customer text in **`ticket.description`** (from **`comments[0]`** when `k >= 1`) and **`prior_comments`** lists **`comments[1]` … `comments[k-1]`** only (no duplicate of comment 0). The gold body at `comments[k]` appears **only** in **`assistant_target`** — never in the user turn (avoids leakage). For **`k == 0`**, **`ticket.description`** is the Zendesk field and **`prior_comments`** is empty.
- **Assistant target:**
  - If `answered == true`: stripped/normalized body at `comments[k]` (Zendesk HTML strip via body-strip config).
  - If `answered == false`: the **`y_none`** string from `sft_export.yaml` (canonical abstention text).

### 3.2 Approach A — full thread in the user turn

`format_approach_a` builds the **user** message from **`ticket.description`** + **`prior_comments`** (see [Approach A.md](Approach%20A.md)): `Subject`, **`Tags: (none)`** in current code, optional **`Initial message:`**, **`Thread so far:`** with `[Customer|Agent, public|private] <body>` per prior entry. There is no separate closing instruction line; the next-reply task is implied by the chat format (assistant target in training).

### 3.3 Approach B — summary-conditioned user turn

`format_approach_b` uses **`ticket_summary`** on the generic row (from `answers.jsonl`), not the full thread: `Subject`, **`Tags: (none)`**, **`Problem summary:`** + summary text. Same as Approach A, no trailing instruction line in the user string.

---

## 4. Minimal concrete examples (illustrative)

Real bodies are longer and HTML-stripped.

### 4.1 Generic row — what Stage 5 writes on disk (abbreviated)

```json
{
  "system_prompt": "You are a professional support agent…",
  "ticket": { "subject": "License key not received", "tags": [], "description": "I paid yesterday but have no key." },
  "prior_comments": [
    { "role": "Customer", "public": true, "body": "I paid yesterday — still no license email." },
    { "role": "Agent", "public": true, "body": "Thanks — checking your order now." }
  ],
  "ticket_summary": "Customer paid but has not received a license key; agent is checking the order.",
  "assistant_target": "We found your order; I've resent the license…",
  "ticket_id": 12345,
  "comment_idx": 2,
  "answered": true,
  "target_public": true
}
```

The same line is fed to SFT with **`--approach A`** or **`--approach B`**; the user turn differs accordingly.

### 4.2 Three-turn chat after **Approach A** materialization

Equivalent to `build_messages_from_generic_row(row, approach="A")` (user text matches `format_approach_a`; tags line is **`Tags: (none)`** in code):

```json
{
  "messages": [
    { "role": "system", "content": "You are a professional support agent…" },
    {
      "role": "user",
      "content": "Subject: License key not received\n\nTags: (none)\n\nTicket description (web form):\nI paid yesterday but have no key.\n\nThread so far:\n[Customer, public] I paid yesterday — still no license email.\n\n[Agent, public] Thanks — checking your order now."
    },
    { "role": "assistant", "content": "We found your order; I've resent the license…" }
  ]
}
```

### 4.3 Three-turn chat after **Approach B** materialization

Same generic row, **`--approach B`**:

```json
{
  "messages": [
    { "role": "system", "content": "You are a professional support agent…" },
    {
      "role": "user",
      "content": "Subject: License key not received\n\nTags: (none)\n\nProblem summary:\nCustomer paid but has not received a license key; agent is checking the order."
    },
    { "role": "assistant", "content": "We found your order; I've resent the license…" }
  ]
}
```

### 4.4 Abstention (`answered == false`)

The **assistant** turn is exactly **`y_none`** from config (multi-line string allowed), e.g.:

```text
I don't have enough context to send a safe, accurate reply. I'll escalate this to a teammate who can review the thread and follow up.
```

The **user** turn is still built with the same Approach A or B rules up to `comment_idx` (temporal cut); only the assistant label changes.

---

## 5. “Conversational format” on disk vs the training pass

### 5.1 What Stage 5 stores: generic rows

On disk (`train.jsonl`), each example is a **generic** object: `system_prompt`, `ticket`, `prior_comments`, `ticket_summary`, `assistant_target`, etc. **No** `messages` field.

### 5.2 What `sft.py` adds, then what the trainer sees

After the first **`Dataset.map`**, each row has **`messages`** (three-turn chat). [`build_sft_trainer`](../../server/training/train/trl_compat.py) maps **`messages`** → **`text`**.

### 5.3 What the trainer sees: a single templated string per example

[`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py) does **not** pass TRL a `formatting_func`. Instead it:

1. **Batched `Dataset.map`:** for each row, reads the **`messages`** list and sets **`text`** to **`tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)`**.
2. **Removes** all original columns (so only **`text`** remains for the trainer).
3. Builds **`SFTConfig`** with **`dataset_text_field="text"`** and constructs **`SFTTrainer`** with **`processing_class`** = the HF tokenizer (no `formatting_func`).

So each training row is **one string** in the model’s **chat format** (special tokens, role headers, etc. depend on the **base model** you pass to `--model`, e.g. Llama vs Qwen).

**`add_generation_prompt=False`** is critical: the template must include the **full** conversation through the **assistant** reply, because SFT uses **teacher forcing** on the gold completion. This is **not** the same string you send to an API for “generate the next message only.”

### 5.4 Loss masking (conceptual)

After templating and tokenization, the trainer computes loss on the **target completion** portion (the supervised assistant span), not on the system+user prompt tokens. So:

- **User + system** tokens: condition the model.
- **Assistant** tokens: contribute the supervised cross-entropy.

Exact masking is handled inside TRL/Unsloth for chat-templated SFT; you do **not** implement masks yourself when using this pipeline.

### 5.5 Summary comparison

| Aspect | `train.jsonl` on disk (Stage 5) | After `sft.py` first map | Inside `SFTTrainer` (after `messages` → `text`) |
|--------|--------------------------------|---------------------------|--------------------------------------------------|
| Shape | Generic fields (`prior_comments`, `assistant_target`, …) | **`messages`**: three turns + `ticket_prompt` | **`text`**: one templated string per row |
| Assistant target | In `assistant_target` | In `messages[2]` | Included in `text`; teacher forcing |
| `add_generation_prompt` | N/A | N/A | **`False`** for full-sequence SFT |
| Base-model dependency | None (generic JSON) | Chat template applies at next step | **Strong** — must match inference tokenizer family |

---

## 6. Inference: what prompts you must use

At run time, the model only sees what you put in **`messages` before generation**. For parity with training:

- Use the **same system prompt file** as export (verified via `export_manifest.json` when using the project **chat** CLI).
- Build the **user** string with the **same approach** (A or B) and the **same formatting functions** as training: **`format_approach_a`** / **`format_approach_b`** in [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py).

If you change subject/tags/summary/thread serialization **without** re-exporting and re-training, you get **train/serve skew**.

### 6.1 Chat template flag: `add_generation_prompt=True`

For **generation** (no gold assistant in the prompt), the tokenizer should append the **assistant header / placeholder** so the model continues with the reply. The local HF path does this explicitly:

```python
tok.apply_chat_template(
    [{"role": "system", "content": ...}, {"role": "user", "content": ...}],
    tokenize=False,
    add_generation_prompt=True,  # inference
)
```

Training used **`False`** because the assistant content was already in `messages`.

### 6.2 Approach A — interactive / API

**Required content:**

1. **`system`:** Same text as training (from `sft_system.txt` or your deployed copy).
2. **`user`:** A string that matches **`format_approach_a`** for the live ticket: subject, tags, optional description, **`Thread so far:`** with `[Customer|Agent, public|private]` lines for **all comments before** the reply you want the model to imitate.

You are **not** required to paste from `train.jsonl`; you **are** required to match the **format** so token distributions align.

**Project CLI:** [`python -m training.train chat`](../../server/training/train/chat_local.py) reads **`approach`** from **`training_config.yaml`** (and loads `sft/export_manifest.json` from the dataset for system-prompt provenance). For Approach **A**, by default it expects you to **paste the full user message** exactly as it would appear in `messages[1].content` (multiline, until `###END###`). Alternatively **`--user-file`** or **`--stdin-user`** for one-shot runs.

### 6.3 Approach B — interactive / API

**Required content:**

1. **`system`:** Same as training.
2. **`user`:** Built from **`format_approach_b(ticket_dict, ticket_summary)`** — subject, tags, **`Problem summary:`** + summary text.

At inference you must supply a **problem summary** (your production summarizer, or a human-written summary). It does **not** need to match the historical `ticket_summary` in `answers.jsonl` byte-for-byte, but it should be the **same kind** of signal you expect in production; otherwise metrics are misleading.

**Project CLI:** For Approach **B**, the chat tool prompts for **summary** text and combines it with **`--subject`** and **`--tags`** via `format_approach_b`. **`--summary "..."`** runs a single generation non-interactively.

### 6.4 Batch eval (`generate-batch`)

[`server/training/train/generate_batch.py`](../../server/training/train/generate_batch.py) reads a JSONL and, for each example, expects a **`messages`** array in chat form, **drops the final assistant turn** (if present), and sends the remainder to an OpenAI-compatible **Chat Completions** API. **Stock `export-sft` `test.jsonl` is generic** (no `messages` field). For this tool, pre-materialize rows to `messages` (e.g. with the same `build_messages_from_generic_row` logic as [`evaluate.py`](../../server/training/train/evaluate.py)) or use evaluation pipelines that build prompts from generic rows. The **remote API** applies the provider’s chat formatting for the **serving** model.

### 6.5 GGUF / llama-cli caveat

If you use **GGUF** + `llama-cli`, the bundled **`chat`** command warns that it does **not** automatically apply export manifest templates. Prefer **merged HF** / **hf-sharded** from the same pipeline for prompt-aligned local chat.

---

## 7. Quick checklist

| Step | Check |
|------|--------|
| Export | `export_manifest.json` lists **`system_prompt_sha256`**, config paths, split counts (no approach — export is neutral). |
| Training | `training_config.yaml` **`approach`** matches **`--approach`** passed to SFT; **`--model`** matches the tokenizer family you will use at inference. |
| Inference A | User string matches **`format_approach_a`** (thread only **before** the reply you want). |
| Inference B | User string matches **`format_approach_b`** with a real **problem summary** pipeline. |
| Template | Training: `add_generation_prompt=False`; generation: `add_generation_prompt=True`. |

---

## 8. Source index

| Topic | Location |
|-------|----------|
| Generic rows + splits | [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py) (`_build_generic_row`) |
| Materialize `messages` from generic rows | [`server/training/prompts/ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) (`build_messages_from_generic_row`) |
| Default `y_none`, system file | [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) |
| Chat template in training | [`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py) — `messages` → `text` via `apply_chat_template`, `SFTConfig.dataset_text_field="text"` |
| SFT CLI | [`server/training/train/sft.py`](../../server/training/train/sft.py) |
| Local inference alignment | [`server/training/train/chat_local.py`](../../server/training/train/chat_local.py) |
| OpenAI-style batch eval (expects `messages`) | [`server/training/train/generate_batch.py`](../../server/training/train/generate_batch.py) |
| Eval / metrics from generic rows | [`server/training/train/evaluate.py`](../../server/training/train/evaluate.py) |
