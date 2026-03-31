# Offline evaluation (Stage 10)

This document describes how evaluation works: Stage 10 (`evaluate`), what counts as **gold**, the optional **platinum** override store, and related commands. **Training methodology** (temporal splits, abstention, loss choices) is in [ticket_answering_methodology.md](ticket_answering_methodology.md). **Field-level schemas** are in [DATA_FORMAT.md](DATA_FORMAT.md).

---

## 1. Purpose

Stage 10 evaluates a trained model against the **held-out validation set** (the same `val.jsonl` produced by Stage 5). For each example:

1. The model is given the prompt (system + user turns; the gold assistant turn is withheld).
2. The model generates a reply.
3. That reply is compared against the **gold answer** (`assistant_target` from `val.jsonl`) using:
   - **LLM-as-judge** — a separate model scores gold (A) vs generated (B), returning winner + four 0–10 dimensions + rationale.
   - **ROUGE** (ROUGE-1/2/L F1) — deterministic lexical overlap.
   - **BERTScore** (precision/recall/F1) — deterministic semantic similarity using a transformer model.

This does not replace live product metrics; it supports **comparing experiments and checkpoints** on a consistent, held-out benchmark.

---

## 2. Stage 10 overview

**Command:** `python -m training.train evaluate --experiment <exp> --judge <name>` or [`server/10-evaluate.zsh`](../../server/10-evaluate.zsh). The `--judge` argument is a **named OpenAI-compatible endpoint** in `config/openai_endpoints.yaml` used only for **LLM-as-judge** (not for generation).

**Inputs:**

- Experiment directory under `server/data/experiments/<name>/` with `training_config.yaml` pointing at `dataset_dir`, and a **merged HuggingFace export** at `server/data/experiments/<name>/artifacts/merged-hf/` (from **stage 8** — [`8-export-merged.zsh`](../../server/8-export-merged.zsh)). Stage 10 loads this checkpoint for local generation.
- `dataset_dir/sft/val.jsonl` (required). `dataset_dir/sft/test.jsonl` (optional, via `--include-test`). These splits are produced by **export-sft** from **`chatml.jsonl`**; each line has HF chat **`messages`** (`role` / `content`). Rows without prebuilt **`messages`** fall back to generic materialization (see `build_messages_from_generic_row` — rare for normal exports).

**What is evaluated:**

| Flag | Split evaluated |
|------|-----------------|
| (default) | `val.jsonl` only |
| `--include-test` | `val.jsonl` + `test.jsonl` |

**Outputs** (under `server/data/evaluations/<experiment_slug>-<n>/`):

| Path | Contents |
|------|----------|
| `datasets/<split>.jsonl` | Eval rows in messages format (prompt only, no assistant turn). |
| `generations/<split>/<model>.json` | Generated replies with gold + prompt recorded. |
| `judgments/<split>.jsonl` | One judgment JSON line per example. |
| `metrics.json` | ROUGE, BERTScore, and judge counts per split. |
| `evaluation_manifest.json` | Run metadata (experiment, `merged_hf_dir`, `generation_model`, `judge` endpoint, config hash, etc.). |
| `evaluation.html` | Human-readable HTML report. |

**Preflight:** Prints a short summary (row counts, platinum overlap) and asks `Continue? [y/N]` unless `--yes` is passed.

**Generation temperature:** Default is **0.2** (mostly deterministic; avoids some greedy-decoding pathologies). Pass **`--temperature 0`** for fully greedy, repeatable decoding. The judge uses its own temperature (`--judge-temperature`, default `0.0`).

**Generation parallelism:** Local merged-HF generation uses a thread pool of at most **2** workers by default (`--generation-parallel`, max **2**). GPU `generate` calls are serialized with a lock so overlapping inference does not corrupt CUDA; extra threads mainly help overlap cache I/O and preparation.

---

## 3. Gold for judging and metrics

The reference answer (**gold**) is always the **`assistant_target`** from the SFT row — the actual human-written support reply that was chosen as correct when the dataset was built (Stage 5). This is the last assistant turn in the `messages` array, extracted by `gold_text()` in `generate_batch.py`.

### Platinum override

If `server/data/platinum/platinum.jsonl` contains a row for a `ticket_id`, that row's `ideal_response` replaces SFT gold for both generation output and judging. Platinum-excluded tickets are skipped entirely.

See [§ Platinum store](#5-platinum-store) and [DATA_FORMAT.md § Platinum](DATA_FORMAT.md#6-platinum-ground-truth-platinumjsonl).

---

## 4. Metrics

### LLM-as-judge

The judge prompt and strict JSON schema live in [`server/training/train/judge.py`](../../server/training/train/judge.py). The judge is given the ticket, gold reply (A), and model reply (B), and returns:

- `winner`: `"A"` (gold wins), `"B"` (model wins), or `"TIE"`
- `scores`: four 0–10 dimensions: `relevance_correctness`, `empathy_tone`, `conciseness_clarity`, `resolution_effectiveness`
- `rationale`: short explanation

A disk cache keyed on (judge model, gold, generated, prompt template) avoids re-calling the judge API for identical inputs. Disable with `--no-judge-cache`.

### ROUGE

ROUGE-1, ROUGE-2, and ROUGE-L F1 are computed using the `rouge-score` package (pure Python, no model download). Mean F1 is reported per split.

### BERTScore

BERTScore precision/recall/F1 are computed using the `bert-score` package. The default model is `roberta-large` (~500 MB download on first use). Override with `--bertscore-model`:

```zsh
./10-evaluate.zsh data/experiments/MyExp --judge openai-4o-mini --bertscore-model distilbert-base-uncased
```

BERTScore uses GPU automatically if available.

### Why multiple metrics?

LLM-as-judge is non-deterministic and can vary between runs. ROUGE and BERTScore are fully deterministic, making them reliable for tracking regressions across runs and comparing experiments programmatically.

---

## 5. Platinum store

| Item | Location |
|------|----------|
| File | `server/data/platinum/platinum.jsonl` |
| Semantics | One JSON object per line; last row per `ticket_id` wins (append-only convention). |

**Per-row fields:** `ticket_id`, `ideal_response`, `rubric_points` (reserved, always `[]`), `updated_at`, optional `source`.

**Editing:** Use the Platinum UI (`python -m training.eval.platinum_ui`) or edit the JSONL directly.

---

## 6. Future: `rubric_points`

The schema reserves `rubric_points` (list of strings) for ticket-specific checklist items to inject into the judge prompt. Not wired yet; rows should keep `"rubric_points": []`.

---

## 7. Related commands

| Command | Role |
|---------|------|
| `python -m training.train compare-evals --left … --right …` | Compare two Stage 10 runs head-to-head. |
| `python -m training.train generate-batch --test …` | Manual batch generation only. |
| `python -m training.train judge …` | Manual judging over a generations directory. |

---

## 8. Links

- [DATA_FORMAT.md](DATA_FORMAT.md) — `platinum.jsonl` field reference.
- [`evaluate.py`](../../server/training/train/evaluate.py), [`generate_batch.py`](../../server/training/train/generate_batch.py), [`judge.py`](../../server/training/train/judge.py), [`metrics.py`](../../server/training/train/metrics.py) — implementation.
