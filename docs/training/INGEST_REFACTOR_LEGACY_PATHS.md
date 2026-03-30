# Ingest refactor — remaining tooling debt (post–strict Phase 2 docs)

**Canonical pipeline (documented):** Stage 3 **`select-answers`** uses **`configuration.yaml`** (`schema_version: 2`), writes **`sharegpt.jsonl`** + **`stage_2_audit.jsonl`**, and resets with **`select-answers --clean`**. Stage 5 **`export-sft`** reads **`sharegpt.jsonl`** → **`sft/`**. See [DATA_FORMAT.md](DATA_FORMAT.md), [README.md](../../README.md), and [docs/plans/ingest_refactor_documentation_alignment.md](../plans/ingest_refactor_documentation_alignment.md) (step 1 complete).

This file lists **code and tooling** that still assume **`answers.jsonl`**, generic-row stage 5, or old join semantics — for [post–Phase 2 tools cleanup](../plans/ingest_refactor_post_phase2_tools_and_cleanup.md). It is a **tracker**, not a specification.

| Area | Path / entrypoint | Notes |
|------|-------------------|--------|
| CLI help & utilities | `training/data/cli.py` — `visualize-experiment`, `export-unsloth-data`, `filter-oversized-processed`, `strip-dropped-answers`, `compare-processed` | Help text / behavior may still mention **`answers.jsonl`**. |
| Unsloth export | `training/data/export_unsloth_data.py` | Reads audit JSONL via resolver (writes legacy filename only if that was the resolved path). |
| Oversized / strip helpers | `training/data/filter_oversized_processed.py`, `training/data/strip_dropped_answers.py` | Same resolver; rewrites the file that was opened. |
| HTML visualize | `training/data/visualize_experiment.py` | Uses **`resolve_audit_jsonl_path`** (stage 2 audit first, legacy **`answers.jsonl`** fallback). Further UX/report updates optional. |
| Compare-processed (metrics) | `training/data/compare_processed.py` | Same resolver for answer-diff; token side unchanged (**`sharegpt.jsonl`**). |
| Zendesk helper comment | `training/zendesk/body_strip.py` | Comment may reference old export-sft wording. |
| Eval / chat | `training/train/chat_local.py`, `training/prompts/ticket_user_prompt.py` | Generic-row and approach **A–D** paths for legacy UX. |

**Removed from this list (addressed in doc alignment):** top-level README / dataset README / `sft_data_flow_and_prompt_contracts.md` / `DATA_FORMAT.md` now describe Phase 2 filenames first; frozen **`answer_selection.yaml`** is not documented as supported for new work.

When a row is fixed, delete it here or update the note in the same PR. Goal: **empty table** after [`ingest_refactor_post_phase2_tools_and_cleanup.md`](../plans/ingest_refactor_post_phase2_tools_and_cleanup.md) lands.
