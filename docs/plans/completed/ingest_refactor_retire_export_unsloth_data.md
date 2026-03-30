# Retire `export-unsloth-data` (3-export-unsloth-data)

**Status:** **Complete** — `export-unsloth-data` CLI, module, shell wrapper, and tests removed; README, zendesk, `DATA_FORMAT.md`, and related notes updated.

**Relationship:** Complements [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md). That doc listed `export-unsloth-data` as “evaluate”; **post–Phase 4** the decision is clearer: **stage 3 output is sufficient** for Unsloth-style training data **without** a separate join export. This file captures **what to remove**, **what to document instead**, and **other cleanup** worth doing in the same pass.

**Principle:** No long-term backward compatibility — delete scripts and code paths that only existed to bridge `answers.jsonl` + tickets into an ad-hoc JSONL file.

---

## Why `export-unsloth-data` is redundant

1. **Stage 3 (`select-answers`)** already writes **`sharegpt.jsonl`**: ShareGPT-shaped rows (`conversations` with `system` / `human` / `gpt`, plus `ticket_id`, `comment_idx`, `answered`, `question_quality`, …). That matched what the removed **`export_unsloth_data`** module did in **`--conversations`** mode — but ingest does it **once**, with normalized text, quality fields, and auditability upstream.

2. **Flat mode** (`unsloth-data.jsonl` without `--conversations`) reconstructed **`ticket_desc`** / targets from **`answers.jsonl` + tickets**, overlapping generic `export-sft` / old prompting. That path is obsolete if you train from **ShareGPT → `export-sft` → HF `messages`** (or from `sharegpt.jsonl` directly in tools that accept ShareGPT).

3. **Unsloth SFT** in this repo already loads **JSONL with `messages`** from **`export-sft`** ([`sft.py`](../../../server/training/train/sft.py) uses prebuilt `messages` when present). You do **not** need a second dataset file named `unsloth-data.jsonl` for the default training path.

**Net:** The only reasons to keep `export-unsloth-data` would be an **external** workflow that still expects the **exact** legacy filename/schema, or A/B-style flat rows — both are out of scope for the new pipeline.

---

## Recommended execution steps

### 1. Remove the CLI subcommand and implementation

| Item | Action |
|------|--------|
| [`server/training/data/cli.py`](../../../server/training/data/cli.py) | **Done:** removed `export-unsloth-data` parser branch, `_run_export_unsloth_data`, and imports. |
| `server/training/data/export_unsloth_data.py` | **Done:** deleted. |
| `server/3-export-unsloth-data.zsh` | **Done:** deleted. |

### 2. Update references and docs

| Location | Action |
|----------|--------|
| [`README.md`](../../../README.md) | **Done:** dropped `export-unsloth-data` from entrypoints and shell table; data locations note `sharegpt.jsonl` + `export-sft` / `6-train-sft`. |
| [`docs/features/zendesk.md`](../../../docs/features/zendesk.md) | **Done:** removed optional Unsloth helper row. |
| [`docs/training/INGEST_REFACTOR_LEGACY_PATHS.md`](../../../docs/training/INGEST_REFACTOR_LEGACY_PATHS.md) | N/A (no dedicated `export-unsloth` row). |
| [`docs/future/plan_sharegpt_multiturn_sft.md`](../../../docs/future/plan_sharegpt_multiturn_sft.md), [`docs/future/extract_attachments_info.md`](../../../docs/future/extract_attachments_info.md) | **Done:** historical / retired wording. |
| [`server/training/data/strip_dropped_answers.py`](../../../server/training/data/strip_dropped_answers.py) | **Done:** docstring cites `export-sft` / `data_preparation_layout`. |

### 3. Tests

| File | Action |
|------|--------|
| `server/training/tests/test_export_unsloth_data.py` | **Done:** deleted. |

---

## What users should do instead (document in README or DATA_FORMAT)

| Goal | Command / artifact |
|------|-------------------|
| ShareGPT JSONL from ingest | `<dataset-dir>/sharegpt.jsonl` (stage 3) |
| Train/val/test splits + filters + HF `messages` | `python -m training.data export-sft --dataset-dir …` or `./5-export-sft.zsh …` |
| LoRA SFT | `./6-train-sft.zsh <experiment-dir>` (reads `dataset_dir/sft/train.jsonl`) |

If someone truly needs a **single** combined JSONL for an **external** notebook, they can **`cat` or `jq` `sharegpt.jsonl`**, or add a trivial one-liner script — it should not live as a second pipeline stage in `training.data`.

---

## Broader cleanup to consider (main refactor done — what’s left?)

These are **optional follow-ups**, ordered roughly by leverage. Pick based on whether you still need legacy UX (chat with generic rows, old evals) or can delete aggressively.

### A. Align with [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) (still largely valid)

1. **Delete frozen `answer_selection.yaml` copies** under `data/datasets/*` and **`server/config/answer_selection.yaml`**; remove fallback in [`data_preparation_layout.py`](../../../server/training/data/data_preparation_layout.py) (§1 of that plan).

2. **`answers.jsonl`-centric utilities** — each needs adapt-or-delete: **`visualize-experiment`**, **`filter-oversized-processed`**, **`strip-dropped-answers`**, and **compare-processed answer-diff** (token side already uses `sharegpt.jsonl`). See also [`INGEST_REFACTOR_LEGACY_PATHS.md`](../../../docs/training/INGEST_REFACTOR_LEGACY_PATHS.md).

3. **Approach `A|B|C|D`** in [`experiment_config.py`](../../../server/training/train/experiment_config.py), [`ticket_user_prompt.py`](../../../server/training/prompts/ticket_user_prompt.py), chat/eval — **if** all training reads prebuilt `messages`, narrow to **`multi-turn` / `summarize`** (or a single “ingest” mode) for anything that still materializes prompts; otherwise keep A–D only where inference still needs them (§2 of legacy cleanup).

4. **Rename plan** [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) — if you still want `stage_2_audit.jsonl` naming for non-ShareGPT audit rows, reconcile with whatever `select-answers` actually writes today.

### B. Docs and plans that are now stale

- **`ingest_refactor_legacy_cleanup.md` §3** — rows for `export-sft` / `export-unsloth-data` should be updated to **done** / **removed** once this plan is executed, so the file stays a checklist rather than a duplicate source of truth.
- **`docs/training/sft_data_flow_and_prompt_contracts.md`** — still describes generic rows / `_build_generic_row`; schedule a pass to describe **ShareGPT → export-sft → messages** only, with a short “historical” subsection if needed.

### C. Shell script numbering hygiene

After deleting `3-export-unsloth-data.zsh`, you may leave a gap in “3-*” numbering or renumber scripts — **cosmetic**; only worth it if it reduces confusion for operators.

### D. Test suite debt unrelated to Unsloth

Full `training/tests` may still have **pre-existing** failures (preflight, experiment_config paths, template tests). Track separately from this retirement; don’t block deleting `export-unsloth-data` on fixing those unless imports break.

---

## Acceptance criteria (this plan)

- [x] `python -m training.data` has no `export-unsloth-data` subcommand; `-h` lists remaining commands only.
- [x] No `export_unsloth_data` module in the default package layout (or repo grep is clean).
- [x] `3-export-unsloth-data.zsh` removed; README / zendesk docs updated.
- [x] `test_export_unsloth_data.py` removed.
- [x] Replacement path documented (table above and [`DATA_FORMAT.md`](../../../docs/training/DATA_FORMAT.md) §5).

---

## Out of scope (explicit)

- Changing **ingest** output shape (already ShareGPT).
- Replacing **Unsloth** as the trainer — only removing the **redundant exporter**.
- **OpenAI API fine-tune** tooling — it already consumes `messages`; no dependency on `unsloth-data.jsonl`.
