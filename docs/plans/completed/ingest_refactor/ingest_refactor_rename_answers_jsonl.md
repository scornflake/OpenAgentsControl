# Rename `answers.jsonl` → `stage_2_audit.jsonl` across the codebase

**Prerequisite:** Phase 2 and Phase 3 ingest refactor complete and merged.

**Goal:** After the Phase 2 refactor, `answers.jsonl` in new Phase 2 datasets is already written as `stage_2_audit.jsonl`. This plan completes the rename for every other reference in the codebase so the legacy name is fully retired.

**Status (2026):** [Ingest refactor master plan](ingest_refactor_master_plan.md) step **6** removed the **`answers.jsonl` read fallback** in export tooling; on-disk renames remain the operator’s responsibility. The migration notes below describe the earlier transition; treat “fallback” as historical unless the codebase still implements it.

---

## Scope

All files that read, write, or document `answers.jsonl` by that name:

- [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py) — reads `stage_2_audit.jsonl` for audit-sidecar metadata (SFT rows come from `sharegpt.jsonl`)
- [`server/training/data/compare_processed.py`](../../server/training/data/compare_processed.py)
- [`server/training/data/strip_dropped_answers.py`](../../server/training/data/strip_dropped_answers.py)
- [`server/training/data/filter_oversized_processed.py`](../../server/training/data/filter_oversized_processed.py)
- [`server/training/data/visualize_experiment.py`](../../server/training/data/visualize_experiment.py)
- [`server/training/data/date_window.py`](../../server/training/data/date_window.py)
- [`server/training/data/cli.py`](../../server/training/data/cli.py) — help strings
- [`server/training/data/data_preparation_layout.py`](../../server/training/data/data_preparation_layout.py) — layout comments
- [`server/training/data/select_answers.py`](../../server/training/data/select_answers.py) — legacy path (line 1334) still writes `answers.jsonl`
- Shell scripts: `server/3-strip-dropped-answers.zsh`, `server/3-grade-experiment-answers.zsh`, `server/4-visualize.zsh`, `server/4-compare-processed.zsh`, `server/5-export-sft.zsh`
- [`server/config/answer_selection.yaml`](../../server/config/answer_selection.yaml) — comment
- [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) — comment
- Tests: `test_export_sft.py`, `test_compare_processed.py`, `test_strip_dropped_answers.py`, `test_filter_oversized_processed.py`, `test_no_tags_policy.py`

## Migration notes

- Existing on-disk `answers.jsonl` files in older dataset folders need a one-time rename to **`stage_2_audit.jsonl`** where tooling expects the audit sidecar.
- **Historical:** a read fallback from `answers.jsonl` was considered during transition; [master plan](ingest_refactor_master_plan.md) **step 6** instead requires **`stage_2_audit.jsonl`** only and prints a rename hint if only the legacy name exists.

## Tests

- Update all test fixtures that create or reference `answers.jsonl` to use `stage_2_audit.jsonl`.
- Regression: audit resolution fails clearly when **`stage_2_audit.jsonl`** is missing (see `resolve_audit_jsonl_path` tests).
