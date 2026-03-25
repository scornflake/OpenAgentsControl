# Training objective and how we measure success

This document describes **what the fine-tuning step optimizes** (the training function) and **how we measure progress** during optimization versus after training. It does not cover Zendesk extraction, answer-selection methodology, or deployment—except where labels affect what loss means.

Related files:

- Training hardware (CUDA / WSL2) and CLI tuning for VRAM (`--batch`, `--max-seq`, `--eval-batch`, …): [mlx_memory.md](mlx_memory.md)
- Data formats (sources + derived `messages` JSONL): [DATA_FORMAT.md](DATA_FORMAT.md)
- SFT export (join + split → `messages` JSONL): [server/training/data/export_sft.py](../server/training/data/export_sft.py), CLI `python -m training.data export-sft`
- Training loop: [server/training/train/sft.py](../server/training/train/sft.py) (`python -m training.train sft --data ...`; `--data` is required)
- Offline generation on a held-out JSONL: [server/training/train/generate_batch.py](../server/training/train/generate_batch.py)
- LLM-as-judge over gold vs generated: [server/training/train/judge.py](../server/training/train/judge.py)
- Stage 3 NDJSON splits (optional / unlabeled): [server/training/data/split_ndjson.py](../server/training/data/split_ndjson.py). **Labeled** SFT splits come from `export-sft`, not stage 3.

---

## 1. What we optimize

We use **supervised fine-tuning (SFT)** on chat examples. Each line is JSON with a `messages` array: **system** (instructions), **user** (context built from ticket data + labels), **assistant** (the **gold** reply or abstention target). Examples are **derived** from `tickets.ndjson` and experiment `answers.jsonl` (see [DATA_FORMAT.md](DATA_FORMAT.md)); **approach** (full-thread vs summary-conditioned) sets the user prompt — see [training_function2.md](training_function2.md).

**Training objective.** The optimizer minimizes the standard **causal language-model loss**: next-token **cross-entropy** on the supervised target (the model learns to predict the assistant reply given the prior turns). TRL’s `SFTTrainer` turns `messages` into tokenized training examples; consult TRL/Unsloth docs for how user vs assistant tokens are weighted or masked in your stack version.

**What we are not optimizing directly:**

- Customer satisfaction, reopen rate, or time-to-resolution
- “Best possible” answer in the abstract—only **agreement with the chosen gold** in distribution

Those require **downstream or offline metrics** (section 3). Gold labels come from the data pipeline (including stage 4 answer selection); **noisy or suboptimal gold replies** still reduce loss if the model matches them—another reason not to treat training loss as “support quality.”

---

## 2. During training: what we measure today

**Current behavior** ([server/training/train/sft.py](../server/training/train/sft.py)):

- **Training** split: `load_dataset` → `train_dataset`; **`--data` is required** (typically `data/experiments/<experiment>/sft/train.jsonl` after `export-sft`).
- **Optional validation:** pass `--eval-data` to a **val** JSONL (e.g. from `export-sft`) to enable `eval_dataset` and **eval loss** each epoch (`eval_strategy="epoch"`).
- `SFTTrainer` logs **training loss** every `logging_steps` (default **20**).
- `report_to="none"` — no Weights & Biases (or similar) unless you change it.

**How to read training loss**

- It measures **fit to the training distribution** (including label noise).
- Smooth decrease usually means optimization is working technically.
- **Lower training loss does not imply** better replies on held-out tickets, better tone, or better policy compliance. Use offline evaluation (section 3) for that.

### Ideas (not all implemented)

These are **recommended extensions**; the repo may not include them yet.

| Idea | Purpose |
|------|---------|
| **Validation set** | Pass **val** JSONL from `export-sft` via `--eval-data` (implemented). |
| **Early stopping / checkpoint selection** | Choose the checkpoint with **best eval loss** (or best composite) instead of “last epoch only.” |
| **Stability checks** | Watch for loss spikes, NaNs, divergence—**operational** health, not semantic quality. |
| **Fixed smoke generations** | Every *N* steps, run generation on a **small fixed set** of prompts (same decoding as production) and inspect manually—cheap sanity check for catastrophic forgetting or template drift. |

---

## 3. Testing / offline evaluation: primary quality signal

Treat **post-training evaluation** as the main proxy for “did we improve support behavior?” The pipeline should mirror **inference**: same system + user prompt shape as in your chosen SFT template (see [DATA_FORMAT.md](DATA_FORMAT.md)), **without** putting the gold reply in the prompt.

**Implemented flow**

| Step | Role | Code |
|------|------|------|
| Generate one reply per example | Model sees `messages[:-1]` (drops the gold assistant turn); `ticket_prompt` optional | [server/training/train/generate_batch.py](../server/training/train/generate_batch.py) |
| Compare to gold | Judge model scores rubric dimensions and picks a winner; `--parse-scores` for structured fields | [server/training/train/judge.py](../server/training/train/judge.py) |

**Metrics to aggregate from the judge** ([server/training/train/judge.py](../server/training/train/judge.py) prompt):

- **Relevance & correctness** (0–10)
- **Empathy & tone** (0–10)
- **Conciseness & clarity** (0–10)
- **Resolution effectiveness** (0–10)
- **WINNER: A, B, or TIE** (gold vs generated)

Today outputs are stored as **raw text** per example in `eval_results.jsonl` (default path in the script). Parsing numeric scores and `WINNER` into structured fields is optional but recommended for dashboards and regression tracking (see [initial_review.md](initial_review.md)).

**Regression discipline**

- Use a **fixed test JSONL** produced from the **test** bucket of [split_ndjson.py](../server/training/data/split_ndjson.py) plus the messages export (stage 1d), so each experiment run is comparable.
- Record **model id, adapter path, temperature, max tokens**, and **prompt template version** alongside scores.

### Optional / future metrics

| Metric | Role |
|--------|------|
| **Human rating** | Stratified sample; strongest signal for tone and policy when gold itself is imperfect. |
| **BLEU / ROUGE** | Cheap **n-gram overlap** with gold; weak when paraphrases are valid—diagnostic only, not primary. |
| **Embedding similarity** | Cosine similarity between gold and generated embeddings; correlates weakly with usefulness; optional. |
| **Checklist / policy tests** | Rule-based or classifier checks (e.g. must-not leak internals, must link to doc X for topic Y). |
| **DPO / RLHF** | If you later collect **pairwise preferences**, you can optimize a different objective; out of scope for baseline SFT. |

---

## 4. Two paths: optimization vs judgment

```mermaid
flowchart LR
  subgraph trainPath [Training loop]
    Gold[Gold assistant labels]
    SFT[SFT cross-entropy loss]
    Gold --> SFT
  end
  subgraph testPath [Offline eval]
    Holdout[Held-out prompts]
    Gen[Generate replies]
    Judge[Judge or human]
    Holdout --> Gen --> Judge
  end
```

- **Left:** the **training function** fits the model to historical (gold) replies.
- **Right:** **testing** asks whether **new** completions are good on unseen tickets—using a judge and/or humans, not training loss.

---

## Summary

| Phase | What is measured | Good for |
|-------|------------------|----------|
| **Training** | Loss (and optionally eval loss / perplexity if you add a val set) | Optimization stability, overfitting vs val, checkpoint choice |
| **Testing** | LLM judge rubric + winner; optionally human review | **Whether the product behaves well** on held-out data |

The **training function** is cross-entropy on supervised replies; the **success function** for product decisions should be **offline evaluation** (and eventually live metrics), not loss alone.
