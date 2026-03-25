# Training data flow and prompt contracts (reference)

This document traces how supervised examples move from **`train.jsonl`** into the **SFT training step**, how that differs from the raw **chat JSON** on disk, and what you must supply at **inference** (interactive chat or API) for **Approach A** (full thread) vs **Approach B** (summary-conditioned).

Companion docs: field schemas in [DATA_FORMAT.md](DATA_FORMAT.md), methodology in [ticket_answering_methodology.md](ticket_answering_methodology.md).

---

## 1. End-to-end pipeline

```mermaid
flowchart LR
  subgraph sources["Labeled sources"]
    ND["tickets.ndjson"]
    ANS["answers.jsonl"]
  end
  subgraph export["Stage 5: export-sft"]
    EXP["export_sft._build_messages"]
    CFG["config/sft_export.yaml\n+ sft_system.txt"]
  end
  subgraph artifacts["Per-experiment `sft/`"]
    TRAIN["train.jsonl"]
    MAN["export_manifest.json"]
  end
  subgraph train_step["Stage 6: SFT"]
    DS["datasets.load_dataset JSONL"]
    MAP["Dataset.map:\nmessages → text\n(apply_chat_template,\nadd_generation_prompt=False)"]
    TRL["TRL SFTTrainer\n(dataset_text_field=text)"]
  end
  ND --> EXP
  ANS --> EXP
  CFG --> EXP
  EXP --> TRAIN
  EXP --> MAN
  TRAIN --> DS
  DS --> MAP
  MAP --> TRL
```

1. **Inputs:** `answers.jsonl` (labels: `ticket_id`, `answered`, `comment_idx`, `ticket_summary`, …) joins to **`tickets.ndjson`** on `ticket.id`.
2. **`python -m training.data export-sft`** (see [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py)) builds one training example per labeled ticket: **three chat turns** (`system` → `user` → `assistant`), plus metadata. Writes `train.jsonl`, `val.jsonl`, `test.jsonl` and **`export_manifest.json`** (approach, hashes, counts).
3. **`python -m training.train sft --data …/train.jsonl`** loads JSON lines into a Hugging Face `Dataset`, then **maps** each row’s **`messages`** list through **`tokenizer.apply_chat_template(..., add_generation_prompt=False)`** into a single **`text`** string per row ([`trl_compat.py`](../../server/training/train/trl_compat.py)). The trainer sees only that **`text`** column (metadata such as `ticket_id` is not passed through to `SFTTrainer`).

---

## 2. What one line of `train.jsonl` contains

Each line is a JSON object. The field used to build the training string is **`messages`**: a **length-3** list in fixed order (mapped to **`text`** before `SFTTrainer`; see §5.2).

| Key | Purpose |
|-----|---------|
| **`messages`** | `[system, user, assistant]` — the conversational SFT example. |
| **`ticket_id`** | Traceability back to Zendesk / labels. |
| **`ticket_prompt`** | Copy of the **user** turn only (same string as `messages[1].content`). Used by eval/judge helpers to show “context without system” — not used by `sft.py` for loss. |
| **`approach`** | `"A"` or `"B"` — documents which user template was used. |
| **`answered`** | Whether the gold was real agent text or canonical abstention. |
| **`comment_idx`** | Gold index into `comments[]` (for audits). |

The training script ([`server/training/train/sft.py`](../../server/training/train/sft.py)) loads JSONL with `datasets.load_dataset("json", …)`. [`train_and_save_adapter`](../../server/training/train/sft_common.py) builds an `SFTTrainer` whose training/eval datasets contain **only** a **`text`** column (see below): each value is the full chat-formatted string for one example. On-disk fields like **`ticket_id`** remain in the JSONL for tooling and audits but are **dropped** before training.

---

## 3. How examples are built (export) — Approach A vs B

Logic lives in **`_build_messages`** in [`export_sft.py`](../../server/training/data/export_sft.py) and user text in [`ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py).

### 3.1 Shared pieces

- **System prompt:** Text from **`system_prompt_file`** in [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) (default [`server/config/prompts/sft_system.txt`](../../server/config/prompts/sft_system.txt)). Same file is hashed into **`export_manifest.json`** so inference can verify nothing drifted.
- **Temporal cut:** For index `k = comment_idx`, the user prompt may only use **`comments[0]` … `comments[k-1]`**. The gold body at `comments[k]` appears **only** in the assistant turn — never in the user turn (avoids leakage).
- **Assistant target:**
  - If `answered == true`: stripped/normalized body at `comments[k]` (Zendesk HTML strip via body-strip config).
  - If `answered == false`: the **`y_none`** string from `sft_export.yaml` (canonical abstention text).

### 3.2 Approach A — full thread in the user turn

`format_approach_a` builds a **single user message** containing metadata plus a serialized thread:

- `Subject`, `Tags`, optional `Ticket description (web form)`, then **`Thread so far:`** with each prior comment as `[Customer|Agent role, public|private] <body>`, then a closing instruction.

Closing line in code:

```text
Write the next public agent reply. Be accurate and on-brand.
```

### 3.3 Approach B — summary-conditioned user turn

`format_approach_b` uses **`ticket_summary`** from `answers.jsonl` (not the raw thread):

- `Subject`, `Tags`, **`Problem summary:`** + the summary text, then:

```text
Write the next agent reply. Be accurate and on-brand.
```

Note the small wording difference from Approach A (“public” appears only in A).

---

## 4. Minimal concrete examples (illustrative)

These are **structure** examples; real bodies are longer and HTML-stripped.

### 4.1 Approach A — one JSON line (abbreviated)

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a professional support agent for a software product. Follow company tone: clear, friendly, and accurate. Do not invent facts or steps that are not supported by the conversation. If the safe action is to escalate, say so briefly."
    },
    {
      "role": "user",
      "content": "Subject: License key not received\n\nTags: licensing, billing\n\nTicket description (web form):\nI paid yesterday but have no key.\n\nThread so far:\n[Customer, public] I paid yesterday — still no license email.\n\n[Agent, public] Thanks — checking your order now.\n\nWrite the next public agent reply. Be accurate and on-brand."
    },
    {
      "role": "assistant",
      "content": "We found your order; I’ve resent the license to your email. If it doesn’t arrive in 10 minutes, check spam or reply here."
    }
  ],
  "ticket_id": 12345,
  "ticket_prompt": "Subject: License key not received\n\nTags: licensing, billing\n\nTicket description (web form):\nI paid yesterday but have no key.\n\nThread so far:\n[Customer, public] I paid yesterday — still no license email.\n\n[Agent, public] Thanks — checking your order now.\n\nWrite the next public agent reply. Be accurate and on-brand.",
  "approach": "A",
  "answered": true,
  "comment_idx": 3
}
```

### 4.2 Approach B — same ticket id, different user content

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a professional support agent for a software product. ..."
    },
    {
      "role": "user",
      "content": "Subject: License key not received\n\nTags: licensing, billing\n\nProblem summary:\nCustomer completed purchase but has not received a license key email; agent acknowledged and is investigating.\n\nWrite the next agent reply. Be accurate and on-brand."
    },
    {
      "role": "assistant",
      "content": "We found your order; I’ve resent the license to your email. If it doesn’t arrive in 10 minutes, check spam or reply here."
    }
  ],
  "ticket_id": 12345,
  "ticket_prompt": "Subject: License key not received\n\nTags: licensing, billing\n\nProblem summary:\nCustomer completed purchase but has not received a license key email; agent acknowledged and is investigating.\n\nWrite the next agent reply. Be accurate and on-brand.",
  "approach": "B",
  "answered": true,
  "comment_idx": 3
}
```

### 4.3 Abstention (`answered == false`)

The **assistant** turn is exactly **`y_none`** from config (multi-line string allowed), e.g.:

```text
I don't have enough context to send a safe, accurate reply. I'll escalate this to a teammate who can review the thread and follow up.
```

The **user** turn is still built with the same Approach A or B rules up to `comment_idx` (temporal cut); only the assistant label changes.

---

## 5. “Conversational format” on disk vs the training pass

### 5.1 What you store: chat JSON (`messages` array)

On disk, each example is **structured chat**: roles and string contents. This is portable, readable, and matches what many APIs call “messages.”

### 5.2 What the trainer sees: a single templated string per example

[`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py) does **not** pass TRL a `formatting_func`. Instead it:

1. **Batched `Dataset.map`:** for each row, reads the **`messages`** list and sets **`text`** to **`tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)`**.
2. **Removes** all original columns (so only **`text`** remains for the trainer).
3. Builds **`SFTConfig`** with **`dataset_text_field="text"`** and constructs **`SFTTrainer`** with **`processing_class`** = the HF tokenizer (no `formatting_func`).

So each training row is **one string** in the model’s **chat format** (special tokens, role headers, etc. depend on the **base model** you pass to `--model`, e.g. Llama vs Qwen).

**`add_generation_prompt=False`** is critical: the template must include the **full** conversation through the **assistant** reply, because SFT uses **teacher forcing** on the gold completion. This is **not** the same string you send to an API for “generate the next message only.”

### 5.3 Loss masking (conceptual)

After templating and tokenization, the trainer computes loss on the **target completion** portion (the supervised assistant span), not on the system+user prompt tokens. So:

- **User + system** tokens: condition the model.
- **Assistant** tokens: contribute the supervised cross-entropy.

Exact masking is handled inside TRL/Unsloth for chat-templated SFT; you do **not** implement masks yourself when using this pipeline.

### 5.4 Summary comparison

| Aspect | `train.jsonl` on disk | Inside `sft` training step (HF `Dataset` passed to `SFTTrainer`) |
|--------|------------------------|----------------------------|
| Shape | `messages`: list of `{role, content}` dicts plus optional metadata keys | **`text`**: one **templated** string per row (model-specific); other columns removed after map |
| Assistant turn | Present (gold or `y_none`) | Included in the string; model is trained to predict it given the prefix |
| `add_generation_prompt` | N/A | **`False`** when building `text` (full sequence for SFT) |
| Base-model dependency | None (generic chat JSON) | **Strong** — template tokens must match inference model family |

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
2. **`user`:** A string that matches **`format_approach_a`** for the live ticket: subject, tags, optional description, **`Thread so far:`** with `[Customer|Agent, public|private]` lines for **all comments before** the reply you want the model to imitate, plus the closing **“Write the next public agent reply…”** line.

You are **not** required to paste from `train.jsonl`; you **are** required to match the **format** so token distributions align.

**Project CLI:** [`python -m training.train chat`](../../server/training/train/chat_local.py) reads **`approach`** from `sft/export_manifest.json`. For Approach **A**, by default it expects you to **paste the full user message** exactly as it would appear in `messages[1].content` (multiline, until `###END###`). Alternatively **`--user-file`** or **`--stdin-user`** for one-shot runs.

### 6.3 Approach B — interactive / API

**Required content:**

1. **`system`:** Same as training.
2. **`user`:** Built from **`format_approach_b(ticket_dict, ticket_summary)`** — subject, tags, **`Problem summary:`** + summary text, and the **“Write the next agent reply…”** line.

At inference you must supply a **problem summary** (your production summarizer, or a human-written summary). It does **not** need to match the historical `ticket_summary` in `answers.jsonl` byte-for-byte, but it should be the **same kind** of signal you expect in production; otherwise metrics are misleading.

**Project CLI:** For Approach **B**, the chat tool prompts for **summary** text and combines it with **`--subject`** and **`--tags`** via `format_approach_b`. **`--summary "..."`** runs a single generation non-interactively.

### 6.4 Batch eval (`generate-batch`)

[`server/training/train/generate_batch.py`](../../server/training/train/generate_batch.py) reads **`test.jsonl`**, and for each example takes **`messages`**, **drops the final assistant turn** (if present), and sends the remainder to an OpenAI-compatible **Chat Completions** API. So the **prompt** is **`[system, user]`** only — consistent with inference. It does **not** use `apply_chat_template` itself; the **remote API** applies the provider’s chat formatting for the **serving** model (use the same base family as your fine-tuned checkpoint when that model is hosted behind the API).

### 6.5 GGUF / llama-cli caveat

If you use **GGUF** + `llama-cli`, the bundled **`chat`** command warns that it does **not** automatically apply export manifest templates. Prefer **merged HF** / **hf-sharded** from the same pipeline for prompt-aligned local chat.

---

## 7. Quick checklist

| Step | Check |
|------|--------|
| Export | `export_manifest.json` lists **`approach`**, **`system_prompt_sha256`**, config paths. |
| Training | **`--model`** matches the tokenizer/chat template family you will use at inference (adapter is tied to that base). |
| Inference A | User string matches **`format_approach_a`** (thread only **before** the reply you want). |
| Inference B | User string matches **`format_approach_b`** with a real **problem summary** pipeline. |
| Template | Training: `add_generation_prompt=False`; generation: `add_generation_prompt=True`. |

---

## 8. Source index

| Topic | Location |
|-------|----------|
| Build `messages` + splits | [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py) |
| Approach A/B user strings | [`server/training/prompts/ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) |
| Default `y_none`, system file | [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) |
| Chat template in training | [`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py) — `messages` → `text` via `apply_chat_template`, `SFTConfig.dataset_text_field="text"` |
| SFT CLI | [`server/training/train/sft.py`](../../server/training/train/sft.py) |
| Local inference alignment | [`server/training/train/chat_local.py`](../../server/training/train/chat_local.py) |
| OpenAI-style batch eval | [`server/training/train/generate_batch.py`](../../server/training/train/generate_batch.py) |
