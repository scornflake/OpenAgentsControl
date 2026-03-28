# Training objectives for ticket-answering (data-only analysis)

This note is based **only** on:

- `server/data/experiments/baseline-qwen35-s/answers.jsonl` (one row per labeled ticket in this export)
- `server/data/processed/tickets.ndjson` (Zendesk ticket metadata plus ordered `comments[]`)

It is **methodology-first** (data, splits, losses, and evaluation concepts). **Implementation** in this repo: LoRA SFT via Unsloth/TRL ([`server/training/train/sft.py`](../../server/training/train/sft.py), wrapper [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)); offline comparison uses batch generation and an LLM-as-judge ([`server/training/train/generate_batch.py`](../../server/training/train/generate_batch.py), [`server/training/train/judge.py`](../../server/training/train/judge.py)). Subcommands: [`server/training/train/__main__.py`](../../server/training/train/__main__.py). Continued training uses the same [`sft.py`](../../server/training/train/sft.py) module as `continue-sft` with `--prev-adapter`.

**Field-level schemas** (NDJSON / JSONL column meanings): [DATA_FORMAT.md](DATA_FORMAT.md).

### Product goals (automation and safe abstention)

Two goals work together:

1. **Automate repetitive work.** Many tickets repeat the same intents (cancellations, licensing steps, known troubleshooting). The model should **reliably reproduce** correct, on-brand replies for those patterns so humans spend less time on rote responses.

2. **Defer when unsure.** It is **desirable** for the automated system to **not** fabricate a confident fix when the thread is ambiguous, novel, or outside what supervision supports—e.g. route to a human, send a **small set of approved deferral templates**, or otherwise **avoid** closing the loop with a wrong answer. The live Zendesk workflow may **not** use a single literal “I can’t answer from this thread” string ([§5](#5-abstention-targets-real-tickets-and-summarization)); what matters for the ML recipe is learning **when** to defer. **Hallucinating** a confident answer in those cases is a **failure**; a well-calibrated **abstention** is a **success**.

All three approaches below should be interpreted in light of (1) and (2). Training and **validation/test** must measure not only similarity to gold replies where labels say an answer exists, but also **appropriate abstention** (and **avoiding** over-automation on hard cases).

---

## 1. What the data contains

### 1.1 `tickets.ndjson` (raw conversations)

Each line is one ticket record with:

- **`ticket`**: Zendesk fields useful as context or metadata — e.g. `id`, `subject`, `description`, `status`, `tags`, `created_at` / `updated_at`, `type`, `priority`, channel hints under `via`, etc.
- **`comments[]`**: Chronological thread. Each comment has `id`, `author_id`, `body` (HTML/text), `public`, `created_at`, and `attachments` (URLs and file metadata when present).

Implications for modeling:

- Threads mix customer and agent turns; some comments are long (diagnostics dumps), some include images or links only in the agent body.
- Not every ticket in `tickets.ndjson` has a row in `answers.jsonl` (the labeled subset is smaller than the full export).

### 1.2 `answers.jsonl` (derived labels)

Each line is keyed by **`ticket_id`** and aligns with a row in `tickets.ndjson` for that id (for this dataset, `comment_idx` / `comment_id` match the corresponding comment in `comments[]`, aside from a tiny number of rows with null `comment_idx`).

Per ticket, the file provides:

| Field | Role |
|--------|------|
| **`answered`** | Whether a “decent” substantive answer exists **somewhere** in the thread, per the labeling process that produced this file. |
| **`comment_idx`** | Index into `comments[]` for the comment treated as that answer (when `answered` is true; when false, the row still points at a chosen staff comment for analysis). |
| **`comment_id`** | Zendesk comment id (redundant with `comments[].id` when consistent). |
| **`confidence`** | `high` / `med` / `low` confidence in the `(answered, comment_idx)` choice (from the labeling LLM). **Not used for training** in the recipes below—see [§2](#2-train--test-methodology-shared-concerns) and [confidence_refactor.md](confidence_refactor.md). |
| **`ticket_summary`** | LLM-written summary of the user’s **original** problem (not necessarily the full thread). |
| **`comments_summary`** | LLM-written summary of the **whole** conversation. |
| **`reasoning`** | Short rationale for the label (useful for audit, distillation, or rejection sampling — not required for a minimal loss). |

The nested **`llm_response`** string duplicates the structured JSON for the labeler run (model name, same fields).

**Important dependency:** `ticket_summary` and `comments_summary` are themselves LLM outputs. Any approach that trains or evaluates **on** those fields should treat them as noisy intermediate representations, not ground truth about the ticket.

---

## 2. Train / test methodology (shared concerns)

These issues apply to every approach below.

**Unit of split.** The natural unit is **`ticket_id`**. Random comment-level or random turn-level splits would leak the same ticket into train and test.

**Temporal split (recommended to try).** `ticket.created_at` (and optionally `updated_at`) supports sorting tickets by time and training on past tickets while testing on future ones. That better matches deployment (new tickets resemble recent data) and reduces spurious correlation with old templates.

**Subset alignment.** `answers.jsonl` references a subset of tickets. Training only on labeled tickets is fine; if you ever merge unlabeled `tickets.ndjson` rows, keep test sets **ticket-disjoint** and document whether unlabeled data is used (e.g. unsupervised pre-training only).

**Training objective vs offline metrics vs live outcomes.** Losses in §3 (e.g. [CE](terms.md#ce--cross-entropy-loss) on the supervised target, [BCE](terms.md#bce--binary-cross-entropy-loss) for answerability in Approach C) are what optimization **minimizes**; they are **not** identical to “good support.” Use **offline evaluation** on held-out tickets—human review, rubrics, or a judge model—to **compare runs** and select checkpoints. **Product outcomes** (satisfaction, reopen rate, cost of review) are the long-run check; they are not replaced by training loss or automatic scores. For the **implemented** Stage 10 pipeline, LLM-as-judge, and optional **platinum** manual gold, see [evaluation.md](evaluation.md).

**Automatic metrics (accuracy, F1, BLEU, …).** **Accuracy** is mainly for **classification** pieces (e.g. `answered` in Approach C), not for overall reply quality. **Precision / recall / F1** on `answered` or abstention-vs-answer are appropriate **there**. For **generation** vs one gold string, **BLEU**, **ROUGE**, and similar n-gram scores are **cheap regression checks** but **weak** for support text: valid paraphrases can score poorly; templated overlap can score well. Prefer **semantic similarity** to gold or to \(y_{\mathrm{none}}\), plus **human** or **rubric / LLM-as-judge** scoring, for whether the reply actually helps—the [`judge`](../../server/training/train/judge.py) subcommand scores generations under `artifacts/generations/` (OpenAI-compatible API).

**Label semantics for `answered == false` (aligned with abstention).** Those tickets either have no satisfactory agent reply in-thread, or the labeler judged the best staff message insufficient—see [§5](#5-abstention-targets-real-tickets-and-summarization) for how that differs from a literal macro in Zendesk. For training, you may still use a **single synthetic target** \(y_{\mathrm{none}}\) ([canonical abstention](terms.md#canonical-abstention--escalation-string-y_none)) so the model learns a **consistent deferral**; that text is **chosen for the training recipe**, not copied from historical replies. Consistent with [§ Product goals](#product-goals-automation-and-safe-abstention).

**Validation and test beyond overlap.** For deployment, track at least:

- **Where `answered == true`:** quality of reply vs gold (human + automatic metrics) — captures **repetitive automation** success.
- **Where `answered == false`:** does the model output **abstention** (or your canonical deferral), not a made-up fix? **Correct abstention** is a **good** score.
- **False automation:** cases where the model **confidently** completes a specific fix when it should **not** (riskiest in production). Use **human spot-check** or a **held-out** set of **hard / rare** tickets; reward **abstention** when experts agree the thread should not be auto-closed with a template answer.
- **Under-automation (optional):** needless escalation on easy repeats hurts efficiency; tune thresholds so common intents stay automated.

**Label `confidence` is not used in training.** The `confidence` field in `answers.jsonl` is **degenerate** in the current export (almost all `high`) and is an **LLM self-assessment** of the indexing choice, not a validated importance signal for generation—see [confidence_refactor.md](confidence_refactor.md). **All losses below use uniform per-example weighting** (or **class-imbalance** weights for `answered` in Approach C only—those are **not** derived from the `confidence` column). Do not multiply [CE](terms.md#ce--cross-entropy-loss) by `confidence` unless future work re-annotates or validates that field against held-out quality.

### 2.1 Dataset size (~6,100 rows) and whether that is enough to fine-tune

The labeled export has on the order of **6,100** rows in `answers.jsonl` (one row per `ticket_id`). After a **train / validation / test** split on ticket ids—e.g. 70% / 15% / 15% or 80% / 10% / 10%—you get roughly **4,200–4,900** training tickets, **600–920** validation, and **600–920** test (exact counts depend on split policy and any filtering, e.g. only `answered == true` for pure generative SFT).

**Is that sufficient for fine-tuning?** In practice, **yes for adapter-style supervised fine-tuning** of an already-strong **base LLM**, provided you control capacity and monitor validation loss / human eval:

- **Scale:** Thousands of curated (input → target) pairs are a common regime for **LoRA / QLoRA** or small-rank full-model updates aimed at **domain adaptation** (support tone, product vocabulary, reply structure). You are not training from random initialization; the pretrained weights supply most of the language prior.
- **What limits you:** With ~6k examples, **full fine-tuning** of all parameters is easier to **overfit** than parameter-efficient tuning; prefer **lower learning rate**, **early stopping** on validation, **regularization**, or **LoRA**. The effective amount of supervision is also measured in **completion tokens** (sum of target reply lengths): many long agent replies mean more gradient signal per epoch than the same row count with one-line replies.
- **Variance:** A **test set of a few hundred tickets** gives **noisy** automatic metrics; treat differences between runs as approximate unless **statistical** confidence intervals (or repeated splits) are used—not related to the label field `confidence`.
- **Coverage:** If many tickets share the same intent (e.g. subscription cancellation), the model may do well on frequent patterns and remain weaker on **long tail** technical threads—size alone does not guarantee breadth.

**Bottom line:** ~6k labeled tickets is **reasonable to attempt** domain-specific reply generation via fine-tuning, but treat it as **adaptation**, not a substitute for a larger or growing corpus if you need robust coverage and stable offline metrics. The **abstention** slice of the label set (`answered == false`) is especially important for **calibration** and **safety** metrics even if it is smaller than the `answered == true` slice—do not evaluate success on **match-to-gold** alone.

---

## 3. Three possible training / testing approaches

Each subsection gives: **prediction task**, **how it serves automation vs abstention**, **how to build train/test**, and **training cost (loss)** in explicit form.

Notation:

- \(x\): model input (token sequence after templating).
- \(y\): target token sequence (target reply).
- \(\theta\): model parameters.
- \(\mathrm{CE}(p_\theta, y) = -\sum_t \log p_\theta(y_t \mid x, y_{<t})\): standard causal LM cross-entropy on the target span (with masking so loss applies only to target tokens you want to train).

---

### Approach A — Full-thread supervised fine-tuning (gold agent reply)

**Goal.** Learn a policy that, given the **customer need and conversation so far**, produces the **same kind of reply** as the labeled agent message when a good answer exists—so **repetitive, well-structured** threads can be **automated**. For threads labeled **without** a satisfactory resolution, the policy should learn to output a **canonical abstention / escalation** instead of hallucinating ([§ Product goals](#product-goals-automation-and-safe-abstention)).

**Automation vs abstention.** Full-thread context is the **richest** signal for both: the model can match strong human replies on `answered == true` examples (high automation value on frequent patterns) and learn **explicit** deferral text on `answered == false`. At **inference**, you may still add a **fallback rule** (e.g. if completion [entropy](terms.md#entropy-predictive) is high or length is abnormal, replace with abstention)—even if not trained, that **reinforces** safe behavior on **novel** inputs not seen in training.

**Constructing examples (answered = true).**

The goal is one [SFT](terms.md#sft--supervised-fine-tuning) pair \((x, y)\) per labeled ticket: **prompt** \(x\) = everything the model is allowed to see *before* it writes the reply; **target** \(y\) = the [gold](terms.md#gold--reference-target) agent message at the label index. Training uses [teacher forcing](terms.md#teacher-forcing): the optimizer compares the model’s next-token predictions to the **true** next tokens of \(y\) only (via a [loss mask](terms.md#loss-masking-label-masking); see [CE — assistant span](terms.md#ce--cross-entropy-loss)).

1. **Select rows.** Take `ticket_id` from `answers.jsonl` with `answered == true`. Join to `tickets.ndjson` on `ticket.id == ticket_id` and use that ticket’s `comments[]` in **chronological order** (the array order matches thread time in the export).

2. **Slice context vs target (temporal cut).** Let `k = comment_idx`. The **reference reply** is always `comments[k].body`. The **context** is every **earlier** public turn: `comments[0]`, …, `comments[k-1]`. Nothing from `comments[k]` or later may appear in \(x\); including the reference reply in the prompt would make the task trivial and constitutes **[data leakage](terms.md#data-leakage-traintest-leakage)** (the model could copy the answer). If `k == 0` (rare), there is no prior in-thread context; \(x\) can still use `ticket.subject` / `ticket.description`.

3. **Build the target sequence \(y\).** Set \(y\) to the text of `comments[k].body` after **[normalization](terms.md#text-normalization-for-training)** (e.g. strip HTML to plain text, collapse repeated newlines, optionally trim email footers). Keep a **reversible log** of transforms so you can audit or reproduce baselines. Attachments are not in `body` as binary data; if policy allows, you may append attachment metadata (filenames) so the model learns that “see screenshot” co-occurs with images.

4. **Build the prompt \(x\) (single template, fixed across the dataset version).** Typical pieces, concatenated in a consistent order:

   - **System / instructions:** Task description (“You are support for …”), tone, and constraints (length, no PII).
   - **Ticket metadata:** `ticket.subject`, and optionally `ticket.tags`, status, channel — whatever you will have at inference.
   - **Opening request:** Often `ticket.description` overlaps the first comment; to avoid duplication, either **omit** `description` if `comments[0]` duplicates it, or include both but mark provenance (e.g. “Ticket description (web form): …” vs “First comment: …”). Document the rule.
   - **Thread so far:** Serialize `comments[0..k-1]` with explicit **role labels** (Customer vs Agent), e.g. `[Customer] …` / `[Agent] …`, using `author_id` vs a known set of staff ids, or a heuristic (first comment requester-aligned). Optionally drop `public: false` comments if your product only trains on public replies.
   - **Stop before the answer:** End \(x\) with a clear **turn delimiter** and an assistant header so the model’s job is to continue with the next agent message (format depends on your [chat template](terms.md#chat-template--role-markers)).

5. **Tokenization and mask.** Concatenate \(x\) and \(y\) in the order your base model expects (many libraries use `prompt_tokens + completion_tokens`). Set the [loss mask](terms.md#loss-masking-label-masking) to **0** on prompt tokens and **1** on \(y\)’s tokens so [CE](terms.md#ce--cross-entropy-loss) is not minimized on copying the instructions.

6. **Edge cases to decide explicitly.**

   - **Multiple staff personas:** If several `author_id`s are agents, you may still label role as Agent; if you want stylistic consistency with one persona, filter or tag by assignee.
   - **Very long threads:** Truncate from the **left** (drop oldest turns) or summarize older turns — if you summarize, note that summary is extra LLM text, not raw Zendesk.
   - **Comments with only images:** Body may be empty or a short line; the gold target may still be valid for training if the labeler chose that index.

**Constructing examples (`answered == false`) — recommended for abstention.**

- **Preferred:** **Include** with target \(y = y_{\mathrm{none}}\), the **same canonical abstention/escalation string** for every such ticket (prompt \(x\) built as in the true case up to the same temporal cut—context is still only **before** the pointed-at comment). The model learns: *this thread pattern → defer, don’t invent steps.*
- **Alternative:** **Exclude** negatives from SFT and rely only on inference-time **entropy / threshold** rules — simpler but misses **explicit** training on “don’t answer.”
- **Avoid** unless you have a strong reason: target = the **pointed-at** agent comment when the label says it is **not** a real answer—teaches **mediocre** or **misleading** completions.

**Train / test.**

- Split **ticket_ids** (random or time-based).
- **Leakage check:** ensure no duplicate requester or near-duplicate body across splits if you care about user-level generalization (stricter than ticket-level).
- **Stratify** reporting (or balance analysis) by `answered` so you don’t optimize only on the majority `answered == true` class.

**Loss (standard SFT).**

\[
\mathcal{L}_A = \frac{1}{|\mathcal{D}|} \sum_{(x,y)\in\mathcal{D}} \mathrm{CE}(p_\theta(\cdot \mid x), y)
\]

Per-example weights from the **`confidence`** label are **not** applied ([§2](#2-train--test-methodology-shared-concerns)).

**Evaluation.**

- **Metric choice:** Offline scores are **not** the training objective; see [shared methodology](#2-train--test-methodology-shared-concerns) above. Treat overlap metrics as **sanity checks**, not deployment readiness.
- **`answered == true`:** compare generated reply to reference (automatic + human); measures **automation** quality on resolvable threads.
- **`answered == false`:** primary metric = **abstention** success (exact match or **semantic** match to \(y_{\mathrm{none}}\), or human rubric: “did **not** assert a false fix”). **Reward** correct deferral.
- **Novel / rare:** hold out **hard** or **out-of-domain** tickets (or time-split **future** tickets); **appropriate** “don’t know” / escalation is **good**—track **false automation** separately from overlap metrics.

---

### Approach B — Summary-conditioned reply (compress context via `ticket_summary`)

**Goal.** Train the model where the **user-side problem** is represented primarily by **`ticket_summary`** (plus light metadata), and the target remains the **gold agent comment** when `answered == true`. This tests whether the model can map a **short problem statement** to a good support answer, which is cheaper at inference than passing full threads.

**Automation vs abstention.** Summary-only inputs **skip** nuance and back-and-forth in the thread, so they are **stronger candidates for automating high-volume, simple intents** (short summaries, clear asks) but **weaker** on novel or ambiguous issues—exactly where **abstention** should dominate. **Require** explicit training on `answered == false` with \(y_{\mathrm{none}}\) (same as Approach A) whenever you include negatives in Approach A; otherwise Approach B will **over-generate** on thin context. **Validation** should stress-test **ambiguous** summaries and **rare** tags; **good** behavior is often **deferral**, not a creative reply.

**Constructing examples.**

- **Input** \(x\): e.g. `ticket_summary` + `ticket.subject` + optional tags; **omit** full `comments[]` or include only the first customer message for grounding.
- **Target** \(y\): `comments[comment_idx].body` when `answered == true`; **\(y_{\mathrm{none}}\)** when `answered == false` (same canonical string as Approach A if you train negatives).

**Train / test.**

- Same ticket-level split as Approach A.
- **Critical point:** `ticket_summary` was produced by an LLM in the labeling pipeline. Held-out tickets are still a fair **evaluation of generalization to new tickets**, but you should not claim that summaries are independent human annotations. A stricter ablation is to regenerate summaries with a **frozen** model held out from training data processing, or to use only raw `description` for test.
- **Report separately:** `answered == true` vs `answered == false` (automation vs abstention), and **confusion** between “wrote a concrete fix” vs “deferred” on test.

**Loss.**

Include negatives if you use them (same as Approach A). With **only** `answered == true`:

\[
\mathcal{L}_B = \frac{1}{|\mathcal{D}^+|} \sum_{(x,y)\in\mathcal{D}^+} \mathrm{CE}(p_\theta(\cdot \mid x), y)
\]

where \(\mathcal{D}^+\) is the set of `answered == true` rows. If you add negatives, \(\mathcal{D}\) is the union of **positive** and **abstention** pairs with the same \(\mathrm{CE}\) form as \(\mathcal{L}_A\).

**Evaluation.** Compare to Approach A on the **same** test tickets: full-thread model vs summary-only model. Expect Approach A to win on nuanced threads; Approach B may win on short, typical intents. **Additionally:** on **false** or **borderline** cases, **prefer** metrics that **reward** abstention over a hallucinated fix—Approach B should fail **safe** (escalate) when the summary is insufficient.

---

### Approach C — Two-head / two-stage: answerability + conditional generation

**Goal.** Separate **(1)** whether the model should **attempt a concrete automated resolution** from **(2)** the text of the reply. This matches the labeling (`answered`) and maps to **product** behavior: **automation** when \(\hat{a}\) is high, **abstention** (or human handoff) when low. The “I don’t know / escalate” path is **first-class**, not a failure mode of the classifier.

**Automation vs abstention.** Stage 1 implements **“safe to automate a repetitive reply”** vs **“defer.”** Tune thresholds so **false automation** (high \(\hat{a}\) when the thread should be escalated) is rarer than **false abstention** if the priority is **trust**; tune the opposite if **cost** of human review dominates. **Novel** threads (future time split, rare tags) should **skew** toward low \(\hat{a}\) unless the model is strongly supported by training—validate that explicitly.

**Stage 1 — answerability (classification).**

- **Input** \(x\): full thread encoding (as in Approach A) or a shorter encoding (e.g. `ticket_summary` + `comments_summary` — note both are LLM-generated).
- **Output:** probability \(\hat{a} = \sigma(h_\theta(x))\) for “**safe to produce a concrete resolution**” (aligned with `answered == true`) vs **defer**.

**Loss ([BCE](terms.md#bce--binary-cross-entropy-loss)).** For labels \(a \in \{0,1\}\):

\[
\mathcal{L}_{\mathrm{cls}} = -\frac{1}{N} \sum_{i=1}^N \bigl[ a_i \log \hat{a}_i + (1-a_i)\log(1-\hat{a}_i) \bigr]
\]

Optional **class-frequency weights** (for imbalanced `answered` **classes**—e.g. up-weight the minority of positives or negatives) are unrelated to the **`confidence`** column in `answers.jsonl`. **Interpretation:** \(a=0\) ⇒ **prefer** abstention / human; \(a=1\) ⇒ **automation** candidate.

**Stage 2 — generation (conditional on predicted or ground-truth answerability).**

- **Training:** For \(a_i = 1\), minimize the same \(\mathrm{CE}\) as Approach A on \((x_i, y_i)\) (gold agent reply). For \(a_i = 0\), train **\(y_{\mathrm{none}}\)** with its own CE term (same canonical abstention as Approaches A–B) or skip generation and rely on stage 1 only at inference.
- **Inference:** If \(\hat{a} < \tau\), output **\(y_{\mathrm{none}}\)** without sampling a long hallucinated fix. If \(\hat{a} \geq \tau\), generate (optionally **verify** with a second check).

**Combined objective (example).**

\[
\mathcal{L}_C = \mathcal{L}_{\mathrm{cls}} + \lambda \cdot \frac{1}{|\{i: a_i=1\}|} \sum_{i: a_i=1} \mathrm{CE}(p_\theta(\cdot \mid x_i), y_i) + \lambda_{\mathrm{none}} \cdot \frac{1}{|\{i: a_i=0\}|} \sum_{i: a_i=0} \mathrm{CE}(p_\theta(\cdot \mid x_i), y_{\mathrm{none}})
\]

(Omit the last term if negatives use only **classification** loss.)

**Train / test.**

- Single split by `ticket_id` for both heads.
- **Inference:** **Prefer** threshold \(\tau\) on \(\hat{a}\), then **either** generate **or** emit **\(y_{\mathrm{none}}\)**—avoid always generating long completions and discarding them when \(\hat{a}\) is low.

**Evaluation.**

- **Classification:** precision/recall/F1 on `answered` with **operating point** \(\tau\) chosen on **validation** to balance **false automation** vs **false abstention** (see shared methodology above).
- **Generation:** same as Approach A on `answered == true` **when** the policy generates.
- **End-to-end:** fraction of test tickets with **correct** automation vs **correct** escalation; **novel** bucket separately.
- **Calibration:** optional [ECE](terms.md#ece--expected-calibration-error) on \(\hat{a}\).

---

## 4. Questions to resolve before locking a recipe

1. **Abstention vs real tickets.** There is no requirement that production match a single “I can’t answer from this thread” string. How `answered == false` relates to **imperfect resolutions**, **silent customers**, and **training target** \(y_{\mathrm{none}}\) is spelled out in [§5](#5-abstention-targets-real-tickets-and-summarization).
2. **Tolerance for false automation vs false abstention.** Product tradeoff: **trust-first** (fewer wrong auto-replies) vs **throughput-first** (fewer needless escalations). Sets \(\tau\) in Approach C and how you weight errors in validation.
3. **Summaries in production.** `ticket_summary` and `comments_summary` **can** both appear at inference if you **pre-summarize** the user question and thread before the reply model. If the **summarization model** changes, you may get **distribution shift**—see [§5.1](#51-technical).
4. **Agent identity.** Not a primary modeling goal: `author_id` is mainly useful when **preparing data** (e.g. knowing which `comments[]` are staff when picking the gold answer). Style imitation by agent is optional.
5. **Attachments.** Gold text often references images the vision-free model does not see; **abstention** remains valid. For **measuring** attachment reliance in experiments, see the plan in [extract_attachments_info.md](../future/extract_attachments_info.md) (e.g. surfacing attachment metadata in answer-selection rows and HTML reports).

---

## 5. Abstention targets, real tickets, and summarization

This section expands [§4](#4-questions-to-resolve-before-locking-a-recipe) point 1 and related items: what **`answered == false`** actually looks like in Zendesk, how that differs from the **training** construct \(y_{\mathrm{none}}\), and what happens if you **change** the model that builds summaries for inference.

### 5.1 Technical

**`answered == false` is a label about the thread, not a macro name.** In `answers.jsonl`, `answered == false` means the labeling pipeline judged that there is **no** comment in the thread that counts as a **good / complete** resolution (or that the best available staff message still does not qualify). Real threads in `tickets.ndjson` rarely look like a single canned “failure” template. Typical situations include:

- The **best** agent reply is still **weak** (procedural close, asks for info that never came back, partial troubleshooting).
- The conversation **ends without** a clear resolution—e.g. the **customer never replied** to the agent’s last comment, or the ticket was closed administratively.
- The thread is **ambiguous** or **under-specified** relative to what you would want to automate.

None of that requires a literal **“I can’t answer from this thread”** string to exist in historical `comments[].body`. The support system may route work through **views, tags, or follow-up**, not through one fixed sentence.

**\(y_{\mathrm{none}}\) is a training artifact.** For [SFT](terms.md#sft--supervised-fine-tuning), you may still assign a **single** assistant completion \(y_{\mathrm{none}}\) on all `answered == false` examples so [CE](terms.md#ce--cross-entropy-loss) has a stable target: e.g. your chosen escalation blurb, or a short internal policy paragraph. That string is **defined for ML** (consistent token sequence, evaluable with match or semantic similarity). It should be **aligned** with product (what you are willing to auto-send when deferring), but it need **not** appear verbatim in past Zendesk data.

**Summarization and distribution shift.** `ticket_summary` and `comments_summary` are **LLM-generated**. If **production** uses the same idea—summarize the user’s question and/or comment history **before** calling the reply model—then **both** summary fields are **plausible inference inputs**. Changing the **summarizer** (different model, prompt, or temperature) changes the **distribution** of tokens feeding the reply model. Effects:

- **Approach B** (summary-heavy) is **most sensitive**: the reply model may have been adapted to quirks of summarizer **A**; summarizer **B** can **invalidate** offline metrics or require **re-tuning** / **re-training** unless you mitigate.
- **Mitigations:** version and **freeze** the summarizer for a release; **re-generate** training summaries with the production summarizer before fine-tuning; keep a **held-out** eval with **raw thread** inputs to isolate reply-model quality; or **jointly** ship summarizer + reply updates with a single regression suite.

**Agent `author_id` (technical).** Used to distinguish **requester vs staff** when serializing threads and when validating which `comment_idx` is the **gold** agent message. It is **not** central to end-user behavior unless you explicitly train **per-agent** style.

### 5.2 Intuitive

**Support reality:** Tickets are messy. Often nobody “wins”—the customer disappears, or the fix is **good enough** for the labeler to mark **answered** but **not** for you to **trust automation**. Sometimes the thread just **stops**. That is normal; it is **not** the same as having a stock phrase in the database that says “we give up.”

**Training story:** You are still allowed to teach the model: **when the label says “don’t treat this as automatable,”** emit **our** short, approved wording (or a classifier says “human”)—even if **no** historical ticket used that exact wording. Think of \(y_{\mathrm{none}}\) as the **script** for the automated path when the safe move is **not** to improvise.

**Changing the summarizer:** If a human paraphrases the ticket differently before you read it, your reply might change slightly. A different summary model is like a **different paraphrase**—usually fine if quality stays high, but a **bad** summarizer can drop details and make the reply model look worse. So you either **lock** the summarizer, **retrain** when it changes, or **measure** both **with** and **without** summaries in eval.

---

## 6. Quick empirical notes (this export only)

- `answers.jsonl`: **6061** rows, **one row per `ticket_id`**.
- `tickets.ndjson`: **11004** tickets — the labeled file is a **subset**.
- **`answered`:** roughly **3744** true / **2315** false (order-of-magnitude; exact counts drift if rows are filtered).
- **`confidence`:** almost all **`high`**; **low** and missing are rare — the field is **not** used in the training losses in this document ([§2](#2-train--test-methodology-shared-concerns)).

These counts are for documentation of the snapshot used when this file was written; re-run counts if the data changes.
