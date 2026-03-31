# Rethinking “confidence” for ticket labels

This note asks whether **confidence** (as recorded on gold-selection audit rows in **`stage_2_audit.jsonl`**) is worth using in training, why the current **categorical** signal is weak in practice, and **three directions** for measuring confidence more usefully. It pairs with [terms.md](terms.md) for [CE](terms.md#ce--cross-entropy-loss), [BCE](terms.md#bce--binary-cross-entropy-loss), and related notation.

On-disk legacy name **`answers.jsonl`** was renamed to **`stage_2_audit.jsonl`**; see [DATA_FORMAT.md](../../training/DATA_FORMAT.md#on-disk-filename-answersjsonl--stage_2_auditjsonl).

---

## 1. What we have today

Each labeled ticket carries **`confidence`** ∈ {`high`, `med`, `low`} (plus rare nulls), intended to reflect trust in the joint choice of **`answered`** and **`comment_idx`**.

In the current export, the distribution is effectively **degenerate**: almost every row is `high`, with only a trivial number of `low` or missing values. Weighting [CE](terms.md#ce--cross-entropy-loss) by these buckets would therefore be **nearly uniform** and is **not used** in [ticket_answering_methodology.md](ticket_answering_methodology.md) (see **§2** there).

So the problem is not only “how to weight CE” but whether **this field** carries enough **information** to be worth the complexity.

---

## 2. Is confidence useful for training? (Check the assumption)

**Confidence is useful for training only if** it is (a) **statistically associated** with something you care about (label correctness, downstream quality, or difficulty), and (b) **available at training time** in a form you trust. If it is constant or random, it adds noise or pointless hyperparameters.

### 2.1 When weighting helps

- **Label noise:** If some examples are known to be unreliable, **down-weighting** them in the [CE](terms.md#ce--cross-entropy-loss) reduces the damage from memorizing bad targets ([weighted fine-tuning](terms.md#wft--ambiguous-acronym)).
- **Curriculum / emphasis:** Up-weighting hard or rare cases can balance gradients (related ideas: focal loss, hard-example mining—see [terms.md](terms.md)).
- **Auxiliary supervision:** A [BCE](terms.md#bce--binary-cross-entropy-loss) head trained to predict “human confidence bucket” can act as a **regularizer** or provide an inference-time abstention signal—*if* those buckets correlate with behavior you validate on a **held-out** set.

### 2.2 When weighting does not help (or misleads)

- **Collapse to one bucket:** If everything is `high`, weights are uniform; the assumption “confidence informs training” is **vacuously false** until labels vary.
- **LLM self-assessment:** If `confidence` is produced by the **same class of model** that produced `reasoning`, it may track **verbosity or tone** more than **ground truth**. Without external validation, using it as a gold “importance” signal risks **overfitting to the labeler’s quirks**.
- **Mismatched objective:** Training may target “match the agent reply,” while `confidence` judges “did we pick the right comment index?” A high-confidence wrong **generative** target still hurts; confidence on the **indexing** task does not automatically fix **generation** quality.

### 2.3 Verdict for this project

Treat **“confidence is useful”** as an **empirical hypothesis**, not a given:

1. **Audit** a stratified sample (including `answered` true/false) with humans or a second independent process.
2. On a **held-out** ticket set, check whether bucketed confidence correlates with **agreement** between your trained model and the reference reply, or with human ratings.
3. Only then consider **weighted [CE](terms.md#ce--cross-entropy-loss)** or auxiliary objectives driven by a **validated** signal—not the raw `confidence` column as it exists today.

**Decision (training recipes):** [ticket_answering_methodology.md](ticket_answering_methodology.md) **does not** use the `confidence` field in any loss. Training uses **uniform** per-example weighting on [CE](terms.md#ce--cross-entropy-loss), and (in Approach C only) optional **class-frequency** weights for imbalanced `answered` classes—which are **not** the same as label `confidence`. Until better **measurement** exists (§3), prefer **better labels and uniform CE** over reweighting a nearly constant field.

---

## 3. Three directions for better confidence (in depth)

Each option below improves **what** is measured, not only how it enters the loss.

---

### Option A — Distributional and model-based uncertainty (no extra humans)

**Idea:** Treat confidence as **uncertainty about the label or the target text**, estimated from **multiple stochastic judgments** or from a **single model’s** predictive distribution.

**Mechanisms**

1. **Ensemble / repeated sampling.** Run the **labeling LLM** \(N\) times at non-zero temperature (or use two different models). For **comment index**, compute the empirical distribution over `comment_idx` (or over `answered`). **Entropy** of that distribution (see [terms.md — entropy](terms.md#entropy-predictive)) is a continuous **ambiguity score**: low entropy ⇒ stable choice; high entropy ⇒ unstable.  
   - *Pros:* No new UI; captures **inherent ambiguity** of the thread.  
   - *Cons:* Cost scales with \(N\); LLM stochasticity is not the same as **epistemic** uncertainty about the real world.

2. **Self-consistency-style vote.** Use majority vote for `comment_idx`; set **confidence** = vote fraction or a calibrated function of it. Disagreement across samples ⇒ lower confidence.

3. **Predictive entropy of a *trained* ticket model.** After you have a model \(p_\theta\) that assigns probability to the reference reply, **per-example NLL** or **length-normalized NLL** can flag “this target is surprising under the model.” That is **not** the same as human label confidence, but it identifies **hard** examples for [weighted CE](terms.md#wft--ambiguous-acronym) or for review.

**Training use**

- **Sample weights:** \(w_i = f(\mathrm{entropy}_i)\) with \(f\) decreasing (down-weight chaotic threads).  
- **Separate head:** Predict **entropy bucket** or continuous uncertainty from `(thread features)` with [BCE](terms.md#bce--binary-cross-entropy-loss) or regression; use at inference for **abstention** or routing to humans.

**What it fixes vs current `confidence`**

- Produces **graded** signal even when a single LLM call would say “high” every time.  
- Does not require believing one-shot self-rated `high`/`med`/`low`.

**Failure modes**

- Model **mode collapse** (always the same wrong index) can look “confident.” Mitigate with **diversity** in ensemble (different prompts, models, or temperatures).

---

### Option B — Human-calibrated scores and process design

**Idea:** Confidence should reflect **agreement with reality** or **agreement between judges**, not a single model’s self-report.

**Mechanisms**

1. **Double annotation.** Two annotators (or annotator + adjudicator) independently pick `comment_idx` / `answered`. **Confidence** = agreement type: exact match ⇒ high; same `answered` but different idx ⇒ med; disagree on `answered` ⇒ low until resolved.

2. **Rubric-based ordinal score.** Instead of three vague buckets, score **dimensionally**, e.g.:  
   - clarity of user intent (1–5);  
   - whether multiple agent replies could reasonably count as “the” answer (1–5);  
   - whether thread context is incomplete (e.g. missing attachment) (yes/no).  
   Combine into a **scalar** or keep as a vector for **multi-task** losses.

3. **Active learning.** Send **only** low-agreement or low-dimensional-score examples for review; over time, the training set gains **non-degenerate** confidence.

**Training use**

- **Weights:** Map scalar score \(s_i \in [0,1]\) to \(w_i = s_i^\gamma\) (tune \(\gamma\)).  
- **Multi-task:** Predict **score dimensions** as auxiliary targets (regression or ordinal loss) alongside reply [CE](terms.md#ce--cross-entropy-loss)—only if those dimensions are stable and cheap to collect.

**What it fixes**

- Aligns “confidence” with **operational** notions: inter-rater reliability, not LLM politeness.  
- Naturally yields **spread** in weights if the pipeline is run long enough.

**Costs**

- Latency and money for humans; need **guidelines** so “med” means the same thing across annotators ([calibration](terms.md#calibration-of-probabilities) in the human sense).

---

### Option C — Empirical confidence from outcomes (post-hoc and semi-supervised)

**Idea:** Estimate **“was this label a good training target?”** from **behavioral** signals after the fact, instead of asking the labeler to self-rate.

**Mechanisms**

1. **Human spot-check subset.** Randomly sample labeled examples; experts rate “reference reply quality” or “correct index.” Train a **small model** (or linear head on embeddings) to predict **P(approved | features)** from thread text, summaries, and metadata. Use that probability as **confidence** for **reweighting** or filtering the large corpus.

2. **Proxy outcomes from Zendesk.** If available later: reopen rate, CSAT, time-to-close, or “customer said thanks” — noisy but **grounded**. Attach **weak labels**: e.g. low CSAT ⇒ down-weight that ticket’s SFT example.

3. **Student–teacher or disagreement.** Train model A; on each example, measure **loss** or **edit distance** between A’s greedy output and reference. High disagreement on **held-out** validation can flag bad references; use **cross-validation** to avoid circularity (do not train and score on the same fold without care).

4. **Conformal / set-valued prediction (advanced).** Instead of one weight, build **sets** of plausible comment indices with valid coverage; **size of set** acts as a confidence proxy.

**Training use**

- **Filtered SFT:** Drop or down-weight examples where \( \hat{p}(\text{approve}) < \tau \).  
- **Joint training:** Add a [BCE](terms.md#bce--binary-cross-entropy-loss) term predicting approval from frozen encoder features; **stop-gradient** into the main LM if the head is too noisy early on.

**What it fixes**

- Separates **“labeler felt confident”** from **“this example actually helps the product metric.”**  
- Works even when per-example human rating is sparse, by **extrapolating** from a few thousand judgments.

**Failure modes**

- Proxies (CSAT, reopen) are **lagged** and **confounded**; use with caution and ablations.

---

## 4. Recommendation summary

| Goal | Prefer |
|------|--------|
| Quick fix for degenerate buckets | **Option A** (multi-sample entropy or vote fraction) to get **graded** uncertainty cheaply. |
| Trustworthy semantics for “high/med/low” | **Option B** (human process + adjudication). |
| Align training weights with business outcomes | **Option C** (empirical approval / proxies + a small predictor). |

**Current stance:** The support-trainer fine-tuning write-up already commits to **uniform** [CE](terms.md#ce--cross-entropy-loss) (no label-`confidence` weights). Confidence is **worth** baking into training **only after** you show a signal **varies** and **correlates** with something measurable on held-out data—whether that is a **new** score from §3 or a **revised** label column—not the degenerate `high`/`med`/`low` field alone.

---

## 5. See also

- [terms.md](terms.md) — [CE](terms.md#ce--cross-entropy-loss), [BCE](terms.md#bce--binary-cross-entropy-loss), [NLL](terms.md#nll--negative-log-likelihood), [SFT](terms.md#sft--supervised-fine-tuning), [WFT / weighted training](terms.md#wft--ambiguous-acronym), [calibration](terms.md#calibration-of-probabilities).
