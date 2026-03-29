# Offline evaluation (Stage 10)

This document describes **how evaluation works in this repository**: Stage 10 (`evaluate`), what counts as **gold** for the LLM-as-judge, the optional **platinum** override store, and related commands. **Training methodology** (temporal splits, abstention, loss choices) remains in [ticket_answering_methodology.md](ticket_answering_methodology.md). **Field-level schemas** for NDJSON / JSONL are in [DATA_FORMAT.md](DATA_FORMAT.md).

---

## 1. Purpose

Offline evaluation compares a **model-generated** reply to a **reference** reply on held-out tickets using:

1. **Batch generation** — OpenAI-compatible Chat Completions on prompts built like training (user context only; gold assistant turn dropped).
2. **LLM-as-judge** — A separate model scores reference (A) vs generated (B) with fixed JSON output (winner + four 0–10 dimensions + rationale).

This does not replace live product metrics; it supports **comparing experiments** and checkpoints on a consistent benchmark.

---

## 2. Stage 10 overview

**Command:** `python -m training.train evaluate --experiment <exp> --endpoint <name> [--judge-endpoint <name>]` or [`server/10-evaluate.zsh`](../server/10-evaluate.zsh).

**Inputs:**

- Experiment directory under `server/data/experiments/<name>/` with `training_config.yaml` pointing at `dataset_dir` (a prepared dataset under `server/data/processed/<dataset_id>/`).
- SFT JSONL under `dataset_dir/sft/` (`train.jsonl`, `val.jsonl`, `test.jsonl` as present) and `sft/export_manifest.json`.

**Eval datasets** (three JSONL files written under the run’s `datasets/` folder):

| Name | Description |
|------|-------------|
| `temporal_val_recent` | Validation window from the temporal split. |
| `temporal_test_recent` | Test window from the temporal split. |
| `hash_benchmark` | Frozen hash-stratified benchmark (see `data/evaluations/hash_benchmarks/<answers_sha256>.json`). |

**Outputs** (under `server/data/evaluations/<experiment_slug>-<n>/`):

- `datasets/*.jsonl` — rows with `messages`, `ticket_id`, `ticket_prompt`, etc.
- `generations/<dataset_name>/<model>.json` — generation artifacts for judging.
- `judgments/<dataset_name>.jsonl` — one judgment JSON line per example.
- `evaluation.html`, `metrics.json`, `evaluation_manifest.json`.

**Preflight:** Before generation, the runner prints a short summary (paths, row counts, platinum overlap when a platinum file exists) and asks `Continue? [y/N]` unless **`--yes`** is passed (for scripts/CI).

---

## 3. Gold for judging

The reference side of the judge (**Reply A / gold**) is normally the **last assistant turn** in the SFT `messages` array for that row — the same target the model was trained to predict. This is computed by `gold_text()` in [`server/training/train/generate_batch.py`](../server/training/train/generate_batch.py).

### Platinum override

If `server/data/platinum/platinum.jsonl` contains a row for a **`ticket_id`**, that row’s **`ideal_response`** replaces SFT gold for **Stage 5 export** (`assistant_target` in train/val/test JSONL), for **generation output and judging** in Stage 10, and wherever else the pipeline loads platinum. The file may be empty or missing; then all examples use SFT gold only.

*(Previously the default path was `server/data/evaluations/platinum/platinum.jsonl`; update any local scripts or bookmarks.)*

See [§ Platinum store](#5-platinum-store) below and [DATA_FORMAT.md § Platinum](DATA_FORMAT.md#6-platinum-ground-truth-platinumjsonl).

---

## 4. Judge and cache

The judge prompt and strict JSON schema live in [`server/training/train/judge.py`](../server/training/train/judge.py). Disk cache keys include the **gold** text and other parameters so that changing platinum (or SFT gold) **invalidates** cached judge results for affected examples.

---

## 5. Platinum store

| Item | Location |
|------|----------|
| File | `server/data/platinum/platinum.jsonl` |
| Semantics | One JSON object per line; **last row per `ticket_id` wins** (append-only convention, same idea as `answers.jsonl`). |

**Per-row fields** (see DATA_FORMAT): `ticket_id`, `ideal_response`, `rubric_points` (reserved, always `[]` until a future update), `updated_at`, optional `source`.

**Editing:** Use the **Platinum UI** (`python -m training.eval.platinum_ui`, see module docstring) or edit the JSONL carefully. **Remove** a ticket’s platinum row by deleting it from the file (or via the UI); the pipeline then falls back to SFT gold for that `ticket_id`.

---

## 6. Future: `rubric_points`

The schema reserves **`rubric_points`** (list of strings) for ticket-specific checklist items to inject into the judge prompt. It is **not wired** yet; rows should keep `"rubric_points": []`. When implemented, judge prompt version and cache keys will be updated accordingly.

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
- [`evaluate.py`](../server/training/train/evaluate.py), [`generate_batch.py`](../server/training/train/generate_batch.py), [`judge.py`](../server/training/train/judge.py) — implementation.
