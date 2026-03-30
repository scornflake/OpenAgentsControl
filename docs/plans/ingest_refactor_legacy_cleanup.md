# Legacy code cleanup after ingest refactor

**Ordering:** Prefer [`ingest_refactor_master_plan.md`](ingest_refactor_master_plan.md) over the §“Recommended execution order” at the bottom of this file when they conflict (master plan assumes **strict Phase 2** + **docs-first** alignment).

**Prerequisite:** Phase 2 and Phase 3 ingest refactor complete and merged.

**Relationship:** This plan and [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) are tightly coupled — many items here touch the same files as the `answers.jsonl` rename. Review and reconcile both plans together before executing either. The rename plan is a prerequisite subtask of this one.

**Principle (from [ingest_refactor_README.md](ingest_refactor_README.md)):** No long-term backward compatibility with the old pipeline; delete/retrain as needed.

---

## 1. Delete superseded `answer_selection.yaml` files

These were migrated to `configuration.yaml` during Phase 2 but never deleted.

| File | Action |
|---|---|
| [`server/data/datasets/openai-54mini/answer_selection.yaml`](../../server/data/datasets/openai-54mini/answer_selection.yaml) | Delete |
| [`server/data/datasets/qwen3.5/answer_selection.yaml`](../../server/data/datasets/qwen3.5/answer_selection.yaml) | Delete |
| [`server/data/datasets/openai-54mini-hashed/answer_selection.yaml`](../../server/data/datasets/openai-54mini-hashed/answer_selection.yaml) | Delete |
| [`server/config/answer_selection.yaml`](../../server/config/answer_selection.yaml) | Delete (old base template; superseded by `config/configuration.yaml`) |

After deletion, remove the backward-compat fallback in [`data_preparation_layout.py`](../../server/training/data/data_preparation_layout.py) that falls back to searching for `answer_selection.yaml` when `configuration.yaml` is not found. Remove the corresponding test in [`test_dataset_config.py`](../../server/training/tests/test_dataset_config.py) that asserts the old shape.

---

## 2. Retire Approach A/B/C/D — replace with `multi-turn` / `summarize`

The old pipeline used an opaque `approach: A|B|C|D` enum. Phase 2 introduced `multi-turn` and `summarize`. These are functionally equivalent to C and D respectively; A and B are text-blob approaches with no Phase 2 counterpart and may be deleted.

### 2a. `experiment_config.py`

[`server/training/train/experiment_config.py`](../../server/training/train/experiment_config.py) defines `Approach = Literal["A", "B", "C", "D"]` and validates it on load. Replace with `multi-turn` | `summarize` (mapping from `training_config.yaml` in each experiment directory). Update all callers (`sft.py`, `evaluate.py`, `chat_local.py`).

### 2b. `ticket_user_prompt.py`

[`server/training/prompts/ticket_user_prompt.py`](../../server/training/prompts/ticket_user_prompt.py) has `format_approach_a` through `format_approach_d`. Approaches A and B (text-blob) can be deleted once no active experiments use them. Approaches C and D map to `multi-turn` and `summarize` respectively — rename or replace with format functions that accept the new approach names, or delete entirely if training now reads `sharegpt.jsonl` directly (see §3 below).

### 2c. `platinum_ui.py`

[`server/training/eval/platinum_ui.py`](../../server/training/eval/platinum_ui.py) currently aliases `multi-turn` → `C` and `summarize` → `D` when calling `build_messages_from_generic_row`. Once `experiment_config.py` is updated, this alias can be removed and the UI can pass `multi-turn`/`summarize` directly.

### 2d. Shell scripts

[`server/6-train-sft.zsh`](../../server/6-train-sft.zsh) and [`server/9-chat.zsh`](../../server/9-chat.zsh) reference approach values — update comments and any hard-coded `A|B|C|D` values.

---

## 3. Data pipeline tools reading `answers.jsonl` / `stage_2_audit.jsonl`

These tools were built when `answers.jsonl` was the authoritative output. Now `sharegpt.jsonl` is the primary artifact. Each tool needs a decision: **adapt**, **delete**, or **defer**.

| Tool | File | Decision |
|---|---|---|
| `export-sft` | [`export_sft.py`](../../server/training/data/export_sft.py) | **Evaluate** — reads `answers.jsonl` + tickets to produce SFT JSONL. In Phase 2+ the SFT JSONL is `sharegpt.jsonl` directly; this tool may be redundant. If kept, update to read `sharegpt.jsonl` (or `stage_2_audit.jsonl` for the audit fields it uses). |
| `export-unsloth-data` | [`export_unsloth_data.py`](../../server/training/data/export_unsloth_data.py) | **Evaluate** — likely redundant if training reads `sharegpt.jsonl` directly. |
| `compare-processed` | [`compare_processed.py`](../../server/training/data/compare_processed.py) | **Adapt** — compare `sharegpt.jsonl` between datasets. Update to accept `sharegpt.jsonl` (primary) or `stage_2_audit.jsonl` (for gold-selection audit fields). |
| `visualize-experiment` | [`visualize_experiment.py`](../../server/training/data/visualize_experiment.py) | **Adapt** — HTML report from `stage_2_audit.jsonl` + `sharegpt.jsonl`. |
| `filter-oversized-processed` | [`filter_oversized_processed.py`](../../server/training/data/filter_oversized_processed.py) | **Adapt** — update to filter `sharegpt.jsonl` and `stage_2_audit.jsonl`. |
| `strip-dropped-answers` | [`strip_dropped_answers.py`](../../server/training/data/strip_dropped_answers.py) | **Adapt** — update to strip from `sharegpt.jsonl` and `stage_2_audit.jsonl`. |

### Shell script updates (follow from tool decisions above)

| Script | Status |
|---|---|
| [`5-export-sft.zsh`](../../server/5-export-sft.zsh) | Update or delete when `export_sft.py` is decided |
| [`3-export-unsloth-data.zsh`](../../server/3-export-unsloth-data.zsh) | Update or delete |
| [`3-strip-dropped-answers.zsh`](../../server/3-strip-dropped-answers.zsh) | Update for new filenames |
| [`4-visualize.zsh`](../../server/4-visualize.zsh) | Update for new filenames |
| [`4-compare-processed.zsh`](../../server/4-compare-processed.zsh) | Update for new filenames |
| [`3-grade-experiment-answers.zsh`](../../server/3-grade-experiment-answers.zsh) | Update to use `configuration.yaml` instead of `answer_selection.yaml` |

---

## 4. `answer_selection.yaml` references remaining in Python code

After deleting the YAML files (§1), grep for residual references:

- [`select_answers.py`](../../server/training/data/select_answers.py) — still has a legacy path that loads `answer_selection.yaml` (schema v1); delete this branch once all datasets are on `configuration.yaml`
- [`data_preparation_layout.py`](../../server/training/data/data_preparation_layout.py) — has comment showing legacy layout with `answer_selection.yaml`; remove after §1 above
- [`cli.py`](../../server/training/data/cli.py) — help strings still mention `answer_selection.yaml`; update
- [`filter_oversized_processed.py`](../../server/training/data/filter_oversized_processed.py), [`compare_processed.py`](../../server/training/data/compare_processed.py) — references in help text

---

## 5. Tests to update or delete

Once tools above are changed:

| Test file | Action |
|---|---|
| [`test_export_sft.py`](../../server/training/tests/test_export_sft.py) | Update or delete with `export_sft.py` |
| [`test_export_unsloth_data.py`](../../server/training/tests/test_export_unsloth_data.py) | Update or delete |
| [`test_compare_processed.py`](../../server/training/tests/test_compare_processed.py) | Update for new filenames |
| [`test_strip_dropped_answers.py`](../../server/training/tests/test_strip_dropped_answers.py) | Update for new filenames |
| [`test_filter_oversized_processed.py`](../../server/training/tests/test_filter_oversized_processed.py) | Update for new filenames |
| [`test_no_tags_policy.py`](../../server/training/tests/test_no_tags_policy.py) | Review; uses `answers.jsonl` fixture |
| [`test_experiment_config.py`](../../server/training/tests/test_experiment_config.py) | Update when Approach A/B/C/D is replaced |
| [`test_generic_sft_prompting.py`](../../server/training/tests/test_generic_sft_prompting.py) | Review approach-based prompting tests |

---

## Recommended execution order

1. Complete `ingest_refactor_rename_answers_jsonl.md` first (renames `answers.jsonl` → `stage_2_audit.jsonl` in legacy tools).
2. Delete `answer_selection.yaml` files (§1) and remove backward-compat code.
3. Decide fate of `export_sft.py` and `export_unsloth_data.py` (§3) — this may depend on whether the training pipeline reads `sharegpt.jsonl` directly.
4. Update approach enum (§2) after training pipeline direction is confirmed.
5. Update remaining tools and shell scripts (§3–§4).
6. Update tests last (§5).
