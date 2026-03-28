# Glossary (losses, training, and related notation)

Short definitions for terms used when discussing ticket models, confidence, and training objectives. Symbols are standard in deep learning unless noted. Where math appears, an **Intuition** line gives a non-mathematical way to think about it.

---

## CE — cross-entropy (loss)

For **discrete** targets (next token id, class index), the model outputs a probability distribution \(p_\theta(\cdot \mid x)\) over a finite set (often via [softmax](#softmax) over logits). The **cross-entropy** between the true distribution \(q\) and the model \(p_\theta\) is:

\[
H(q, p_\theta) = -\sum_k q(k)\, \log p_\theta(k \mid x).
\]

When the label is **one-hot** (exactly one correct class or token), this reduces to **negative log-likelihood** of the correct item: \(-\log p_\theta(y^\* \mid x)\). In causal language modeling over a sequence \(y = (y_1,\ldots,y_T)\), one typically sums (or averages) per-token losses:

\[
\mathcal{L}_{\mathrm{CE}} = -\sum_{t=1}^{T} \log p_\theta(y_t \mid x, y_{<t}).
\]

**“CE on the assistant span only”** means masking so loss is computed only on tokens belonging to the target reply, not the prompt.

**Intuition:** You show the model a **customer email** and the **correct support reply** (word by word). Training nudges the model so that, at each next word, it gives **higher probability to the word that actually appeared** in that good reply. High CE means “the model would have been **surprised** by the real next word” — like a student who keeps guessing wrong the next word in a sentence you’re dictating.

---

## BCE — binary cross-entropy (loss)

For a **binary** label \(y \in \{0,1\}\) and a predicted probability \(\hat{p} = \sigma(z)\) (logit \(z\)), **binary cross-entropy** is:

\[
\mathcal{L}_{\mathrm{BCE}} = -\bigl[ y \log \hat{p} + (1-y)\log(1-\hat{p}) \bigr].
\]

Used for heads that predict “answerable vs not,” “correct vs incorrect,” etc. The multi-class generalization is **multiclass cross-entropy** (same formula as CE with one-hot \(q\)).

**Intuition:** A separate **yes/no meter** on the ticket: “Is it **safe to auto-send a full fix**?” If the truth is **no** but the meter says **90% yes**, the loss is large — like a security guard who keeps buzzing people in when they should not enter.

---

## NLL — negative log-likelihood

For a correct label \(y^\*\), **NLL** is \(-\log p_\theta(y^\* \mid x)\). For one-hot classification, NLL and CE are the same up to constants. For sequences, “sum of NLLs” is the usual language-modeling objective.

**Intuition:** **How surprised** the model is by the **right** answer. If the model thought the right word was almost impossible, NLL is huge (bad). If it assigned high chance to what actually happened, NLL is small (good). Think: “after the fact, how **wrong** was your gut feeling about what would happen next?”

---

## Softmax

Maps a vector of **logits** \(z \in \mathbb{R}^K\) to a probability vector:

\[
\mathrm{softmax}(z)_k = \frac{e^{z_k}}{\sum_{j} e^{z_j}}.
\]

Temperature scaling divides logits by \(T > 0\) before softmax to sharpen or flatten distributions (used in [calibration](#calibration-of-probabilities)).

**Intuition:** You have **raw scores** for each option (like judges’ points). Softmax turns them into **percentages that add up to 100%** — a proper “split your belief” across choices. The biggest score still wins, but the **margin** matters: a runaway winner vs a photo finish looks different after softmax.

---

## SFT — supervised fine-tuning

**Supervised fine-tuning** means updating a pretrained model on **input–target pairs** \((x, y)\) with a supervised loss (usually [CE](#ce--cross-entropy-loss) on \(y\)). Distinct from pretraining (self-supervised on raw text) and from RLHF-style preference training.

**Intuition:** The model already “speaks English”; you give it **flashcards**: *given this ticket thread, this is the reply we want.* It **adjusts** toward matching those pairs — like a new hire reading approved email templates until their style matches the team.

---

## AMP — automatic mixed precision

**Automatic mixed precision (AMP)** means the training loop runs most forward/backward math in a **narrower float format** (typically **16-bit**) instead of **float32** everywhere, while keeping numerically sensitive pieces in higher precision where frameworks choose to. In PyTorch this is usually driven by **`torch.autocast`**; in Hugging Face **Transformers**, [`TrainingArguments`](https://huggingface.co/docs/transformers/main_classes/trainer) exposes two **separate** switches: **`bf16`** (bfloat16) and **`fp16`** (IEEE half). They are **different dtypes** — not two names for the same thing.

**Intuition:** Instead of doing every multiplication with **full calculator precision**, the trainer uses a **shorter number format** for the heavy lifting so the GPU finishes faster and uses less memory — but it still avoids blowing up the loss by being careful **where** it uses the short format.

---

## Base load vs training AMP

These are **orthogonal** controls; confusing the labels causes broken mental models.

| Idea | What it answers | Typical knobs (Hugging Face / this repo) |
|------|-----------------|------------------------------------------|
| **Base weight load** | How the **frozen pretrained** weights are **placed in VRAM** for fine-tuning: full float vs **quantized** (e.g. 4-bit NF4 for QLoRA-style setups). | `load_in_4bit`, `load_in_8bit`, or neither; in this repo, YAML/CLI `base_load` and manifest `base_load_mode` select **4-bit** vs **non_quantized** load via Unsloth ([`unsloth_load_kwargs`](../../server/training/train/unsloth_compat.py)). |
| **Training AMP** | Whether the **trainer** uses **bf16** or **fp16** mixed precision for the compute graph ([AMP](#amp--automatic-mixed-precision)). | `TrainingArguments(bf16=True)` vs `fp16=True`; here often inferred from the model config via [`config_use_bfloat16`](../../server/training/train/unsloth_compat.py). |

**QLoRA pattern:** the **base** can be **4-bit** while **adapter** weights still train in higher precision — so “base load” and “training AMP” are still different layers.

**Intuition:** **Base load** is *which truck you use to deliver the furniture* (compact vs full-size). **Training AMP** is *whether the movers use power tools or hand tools* for the assembly — related to speed and space, but not the same decision.

---

## GGUF export quantization (stage 7)

Stage 7 ([`export-gguf`](../../server/training/train/export_gguf.py), [`7-export-gguf.zsh`](../../server/7-export-gguf.zsh)) merges the LoRA adapter and writes **GGUF** (or HF-sharded) weights for **llama.cpp / LM Studio**. The CLI flag **`--quant`** selects the **file quantization method** passed to Unsloth (`q4_k_m`, `q5_k_m`, `q8_0`, `f16`, `bf16`, …).

That **`bf16`** / **`f16`** label is **not** the same thing as:

- SFT **`base_load_mode`** (`4bit` vs `non_quantized` — how the *frozen base* was loaded during training), or
- **Training AMP** (`TrainingArguments` bf16/fp16 for the optimizer’s compute dtype).

It only names **how the merged weights are encoded in the exported GGUF artifact**. See [Base load vs training AMP](#base-load-vs-training-amp) for the training-time concepts.

---

## WFT — ambiguous acronym

**“WFT” is not a single standard acronym** in the same way as CE or BCE. In documentation here it may mean either:

1. **Weighted fine-tuning** (informal): fine-tuning where each example’s contribution to the loss is multiplied by a **weight** \(w_i\) (e.g. from a confidence score): \(\sum_i w_i \mathcal{L}_i / \sum_i w_i\).
2. A **typo** for **SFT** ([supervised fine-tuning](#sft--supervised-fine-tuning)) or for **NLL** in some keyboards/autocorrect contexts.

If another source uses “WFT,” check their definition explicitly.

**Intuition (weighted fine-tuning):** Some practice problems **count double** on the quiz (important tickets) and others count half (noisy labels). The model still learns from all of them, but mistakes on **heavy** examples hurt the score more.

---

## Calibration (of probabilities)

A classifier’s predicted probabilities **match long-run frequencies**. For example, among all cases where the model says “70% confident,” roughly 70% should be positive. **Poor calibration** means probabilities are usable for ranking but not for trusting absolute percentages. Metrics include **ECE** (expected calibration error) and **Brier score**.

**Intuition:** A weather app that says “30% chance of rain” should be **right in the long run**: out of 100 days it labeled 30%, it should rain on about 30 of them. If it almost never rains on those days, the **number** is miscalibrated even if “rain vs shine” ordering is sometimes useful.

---

## ECE — expected calibration error

A common binning metric: group predictions by confidence, compare average confidence to average accuracy per bin. Lower ECE is better **calibration** ([calibration](#calibration-of-probabilities)).

**Intuition:** Sort predictions into buckets: “I was **90–100%** sure,” “**70–80%**,” etc. In each bucket, check **how often you were actually right**. Big gaps (say 90% average confidence but only 60% accuracy) mean **miscalibration** — like a student who always says “I’m 95% sure” but is wrong half the time.

---

## Focal loss (brief)

A variant of CE that **down-weights easy examples** and up-weights hard ones, used heavily in classification with imbalance. Useful when “confidence” is related to **hard vs easy** examples.

**Intuition:** The training diet spends **less energy** on questions everyone already gets right, and **more** on the ones people keep missing — like a tutor who skims the easy homework and spends the hour on the two hard problems.

---

## Entropy (predictive)

For distribution \(p\) over classes or tokens, **entropy** \(H(p) = -\sum_k p(k)\log p(k)\) measures uncertainty. High entropy ⇒ model is spread across options; sometimes used as a **confidence proxy** from the model itself (distinct from a human or LLM label called “confidence”).

**Intuition:** **Low entropy:** the model is **almost sure** of one next word (one clear favorite). **High entropy:** it’s **torn** — many next words look plausible (spread-out guess). For support, high entropy on a draft reply can be a **hint** to escalate instead of sending.

---

## Gold / reference target

In **supervised** training, the **gold** (or **reference**) target is the token sequence you ask the model to match — here, typically the normalized `comments[comment_idx].body` for the chosen agent reply. “Gold” does not mean “objectively perfect”; it means “the label you treat as correct for the loss.” Distinct from **model prediction** at inference.

**Intuition:** The **answer key** in the back of the workbook — the text you grade against. It might still have typos or debatable wording; it’s just **the standard you chose** for training.

---

## Canonical abstention / escalation string (`y_none`)

A **fixed**, product-approved assistant message used when the model **must not** invent a concrete resolution: e.g. escalate to a human, say the issue cannot be answered from the thread, or ask for specific missing information. Docs often write this as \(y_{\mathrm{none}}\) in equations. Every `answered == false` example can use the **same** string so the model learns a **consistent** deferral behavior (see [gold target](#gold--reference-target) for contrast: here the “right answer” is **not** a bespoke fix).

**Intuition:** The **canned paragraph** you’re allowed to send when you **don’t** know — same wording every time, like “I need to hand this to a specialist; they’ll follow up.” It’s the opposite of a **gold** reply that solves the ticket: here the “right” move is to **stop** and route.

---

## Teacher forcing

Standard way to train a **causal** language model on a fixed target string \(y = (y_1,\ldots,y_T)\). At timestep \(t\), the model receives the **true** prefix \(y_{<t}\) as input and is trained to predict \(y_t\). At inference, the model typically feeds **its own** previous predictions (exposure bias is possible). Contrast with free-running generation during training (used in some seq2seq setups).

**Intuition:** When teaching someone to finish a sentence, you **tell them each correct word as you go** and only ask for the **next** word. At exam time they must produce the whole thing **without** you feeding the right words — training with “training wheels” on the prefix.

---

## Prompt and completion

Many fine-tuning pipelines split each example into:

- **Prompt** \(x\): instructions + context (everything before the target reply).
- **Completion** \(y\): the desired assistant output.

Loss is usually applied only on **completion** tokens ([loss masking](#loss-masking-label-masking)). Same idea as “instruction” + “response” in chat models.

**Intuition:** The **prompt** is the worksheet header: ticket text + “Your job: write the reply.” The **completion** is **only** the reply you’re practicing — the part you **grade**, not the printed instructions at the top.

---

## Chat template / role markers

**Chat templates** are model-specific wrappers (special tokens, turn order) that convert structured turns into one token sequence. **Role markers** label who spoke (system / user / assistant, or Customer / Agent). Training and inference must use the **same** template family as the base checkpoint to avoid distribution shift.

**Intuition:** The **envelope format** for a conversation: “System: … User: … Assistant: …” Some models only understand certain stamps and line breaks. If you train with one layout and deploy with another, it’s like switching languages midstream — the model gets confused even if the **words** are the same.

---

## Loss masking (label masking)

A binary mask over token positions: positions with mask **0** do not contribute to the [CE](#ce--cross-entropy-loss) sum; mask **1** do. Typical pattern: mask **0** on the prompt, **1** on the target completion so the model is not rewarded for low loss on fixed instructions.

**Intuition:** On an exam, you **only score the student’s essay**, not the printed question text at the top. Masking says: “don’t give credit for ‘predicting’ words that were **already given** in the prompt.”

---

## Text normalization (for training)

Deterministic cleanup applied to raw Zendesk `body` (and sometimes metadata) before tokenization: e.g. HTML → plain text, stripping `zd-comment` wrappers, normalizing quotes/newlines, optional removal of repeated email headers. Goal is **consistent** targets across examples, not semantic rewriting (that would be a different label).

**Intuition:** **Wash and chop** ingredients the same way every time before cooking — same recipe, comparable dishes. You’re not changing the **meaning** of the ticket; you’re removing **formatting noise** so “Hello” and “<p>Hello</p>” don’t count as different foods.

---

## Data leakage (train/test leakage)

**Leakage** means information from **test** (or future) data influences **training**, so reported metrics are optimistic. Examples: putting the target reply inside the prompt; overlapping `ticket_id` in train and test; duplicating the same customer’s near-identical tickets across splits when evaluating user-level generalization. [Temporal splits](ticket_answering_methodology.md) reduce time-order leakage.

**Intuition:** The model **peeked at the exam key** (or next week’s tickets) while studying. Grades look great but **real** performance on unseen problems drops. Another flavor: putting the **correct reply** inside the **prompt** — the task becomes “repeat what you see,” not “solve the ticket.”

---

## Related (not abbreviated in this doc)

- **RLHF / DPO**: preference-based training; uses different losses than plain CE on a single gold string. **Intuition:** Instead of one “right answer,” humans pick **which of two drafts** they prefer; the model learns **taste**, not just copying a single template.
- **Conformal prediction**: statistical method to produce **prediction sets** with valid coverage; related to uncertainty quantification. **Intuition:** Instead of one guess, output a **small list** of plausible answers guaranteed to contain the truth often enough — like “the answer is one of these three” when you’re honestly unsure.

More training-data terms used in [ticket_answering_methodology.md](ticket_answering_methodology.md): [gold target](#gold--reference-target), [canonical abstention](#canonical-abstention--escalation-string-y_none), [teacher forcing](#teacher-forcing), [prompt/completion](#prompt-and-completion), [normalization](#text-normalization-for-training), [masking](#loss-masking-label-masking). Fine-tuning numerics: [AMP](#amp--automatic-mixed-precision), [base load vs training AMP](#base-load-vs-training-amp).
