# Ingest refactor — master plan (ordering)

**Purpose:** Single ordering for **post–strict Phase 2** work. Plans in `docs/plans/` sometimes overlap; use this sequence to avoid contradicting migrations.

**Assumption:** **Strict Phase 2** is done or merged: `configuration.yaml` + schema v2 only, `sharegpt.jsonl` / `stage_2_audit.jsonl`, `select-answers --clean`, no v1 `answers.jsonl` writes, [`3-strip-dropped-answers.zsh`](../../server/3-strip-dropped-answers.zsh) removed per align plan.

**Principle:** **[Documentation first](ingest_refactor_documentation_alignment.md)** — update the mental model and filenames in docs before (or in lockstep with) broad code churn, so PRs and reviews share one vocabulary.

---

## Master checklist (complete in order)

Check items off as each slice merges. Details live in the linked plan per step.

### Step 1 — Documentation alignment

- [x] **1.1** Top-level [`README.md`](../../README.md): pipeline table + stage blurbs match `configuration.yaml`, `sharegpt.jsonl` / `stage_2_audit.jsonl`, `select-answers --clean`, stage 5 / `sft/`.
- [x] **1.2** [`docs/features/zendesk.md`](../features/zendesk.md): same story as README for stages 3–5.
- [x] **1.3** [`docs/training/DATA_FORMAT.md`](../training/DATA_FORMAT.md): canonical dataset-folder filenames and approach terms (`multi-turn` / `summarize`).
- [x] **1.4** [`server/data/datasets/README.md`](../../server/data/datasets/README.md): artifact names and stages.
- [x] **1.5** [`docs/training/sft_data_flow_and_prompt_contracts.md`](../training/sft_data_flow_and_prompt_contracts.md) (if still in use): aligned or marked superseded.
- [x] **1.6** Shell script headers in `server/*.zsh` (as needed): no stale `answer_selection.yaml` / `answers.jsonl` as the primary path.
- [x] **1.7** [`docs/training/INGEST_REFACTOR_LEGACY_PATHS.md`](../training/INGEST_REFACTOR_LEGACY_PATHS.md): rewrite intro; drop or shrink rows already fixed by strict Phase 2 + this doc sweep.
- [x] **1.8** Close [documentation alignment](ingest_refactor_documentation_alignment.md) acceptance criteria (§6 there).

### Step 2 — Rename `answers.jsonl` (code + fixtures)

- [x] **2.1** Execute [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md): readers, tests, on-disk policy, `export_sft` behavior per that plan.
- [x] **2.2** Reconcile any overlap with step 3 before merging risky refactors (rename plan + legacy cleanup header still applies).

**Done:** [`resolve_audit_jsonl_path`](../../server/training/data/data_preparation_layout.py) prefers `stage_2_audit.jsonl`, falls back to legacy `answers.jsonl` with stderr warning. Wired into visualize, compare-processed, filter-oversized, strip-dropped, export-unsloth; CLI/help + tests updated. `export_sft` already read `sharegpt.jsonl` only — no change.

### Step 3 — Post–Phase 2 tools + repo cleanup

- [ ] **3.1** [`ingest_refactor_post_phase2_tools_and_cleanup.md`](ingest_refactor_post_phase2_tools_and_cleanup.md) §1: visualize → filter → compare (or dependency order), CLI help.
- [ ] **3.2** Same plan: strip-dropped **delete vs repoint** decision + CLI registration.
- [ ] **3.3** Same plan §2: frozen `answer_selection.yaml` under `data/datasets/`, `server/config/` copy, coordinated with step 4 if needed.
- [ ] **3.4** [`docs/training/INGEST_REFACTOR_LEGACY_PATHS.md`](../training/INGEST_REFACTOR_LEGACY_PATHS.md): second pass — table near-empty or file retired when acceptance criteria met.
- [ ] **3.5** Same plan §4–§5: tests green, README / zendesk index rows match surviving commands.

### Step 4 — Legacy code cleanup (training + enums)

- [ ] **4.1** Re-read [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) + [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) together (tightly coupled).
- [ ] **4.2** [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) §1: delete frozen legacy YAMLs + remove any remaining discovery shims (if not done in 3.3).
- [ ] **4.3** Same plan §2: `experiment_config.py`, prompts, platinum UI, shell comments — **A/B/C/D** → **multi-turn/summarize** where applicable.
- [ ] **4.4** Same plan §3–§5: remaining tools/tests per that file.

### Step 5 — Optional

- [ ] **5.1** [`ingest_refactor_retire_export_unsloth_data.md`](ingest_refactor_retire_export_unsloth_data.md): execute or explicitly cancel if obsolete.

---

## Order of execution

| Step | Plan | What it does |
|------|------|----------------|
| **1** | **[`ingest_refactor_documentation_alignment.md`](ingest_refactor_documentation_alignment.md)** | README, pipeline tables, `DATA_FORMAT.md`, dataset README, Zendesk doc, approach naming in prose, **refresh** [`docs/training/INGEST_REFACTOR_LEGACY_PATHS.md`](../training/INGEST_REFACTOR_LEGACY_PATHS.md) to match reality and shrink to remaining debt. |
| **2** | **[`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md)** | Code + fixtures: retire **`answers.jsonl`** as a reader name where still referenced; on-disk rename policy; reconcile with `export_sft` / tools. |
| **3** | **[`ingest_refactor_post_phase2_tools_and_cleanup.md`](ingest_refactor_post_phase2_tools_and_cleanup.md)** | visualize, filter, compare, strip-dropped decision, CLI help, `server/data/datasets/README.md` tool-oriented updates, frozen YAML deletion coordination — **update `INGEST_REFACTOR_LEGACY_PATHS.md` again** when acceptance criteria here are met (see that plan §5). |
| **4** | **[`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md)** | Approach **A/B/C/D** → **multi-turn/summarize** in training (`experiment_config.py`, prompts, chat, platinum UI), delete frozen **`answer_selection.yaml`** copies, remaining tool decisions overlapping §3 of this file. **Reconcile** with rename plan before starting.** |
| **5** (optional / parallel) | **[`ingest_refactor_retire_export_unsloth_data.md`](ingest_refactor_retire_export_unsloth_data.md)** | If still relevant: retire or replace Unsloth export after §2–3 clarify `sharegpt.jsonl` story. |

Smaller follow-ups (substring markers, etc.) stay in their own plan files; slot them **after** step 1 if they touch user-visible behavior, or as agreed.

---

## When to update `INGEST_REFACTOR_LEGACY_PATHS.md`

| When | Action |
|------|--------|
| **After step 1 (docs alignment)** | Rewrite intro; remove or mark done any row fixed by strict Phase 2 + doc sweep; keep rows that still describe **code** not yet migrated. |
| **After step 3 (post–Phase 2 tools)** | Target **empty or near-empty** debt table; point readers to repo state or delete the file if nothing remains. |
| **Ongoing** | If a single tool PR closes a row, update the table in that PR to avoid stale checklists. |

The file is **not** a gate for coding; it is a **progress tracker**. Executing “the legacy paths doc” means **editing that markdown** to reflect reality, not a separate code milestone.

---

## Related index

| Document | Role |
|----------|------|
| [`ingest_refactor_README.md`](ingest_refactor_README.md) | Original phased implementation (Phases 1–3); historical. |
| [`../archive/rework_data_flow.md`](../archive/rework_data_flow.md) | Original spec (archive). |
| [`ingest_refactor_documentation_alignment.md`](ingest_refactor_documentation_alignment.md) | **Docs-first** alignment (this master plan step 1). |

---

## Notes

- **`ingest_refactor_legacy_cleanup.md`** §“Recommended execution order” predates strict Phase 2; prefer **this** master plan when they conflict.
- **`ingest_refactor_rename_answers_jsonl.md`** and **`ingest_refactor_legacy_cleanup.md`** remain **tightly coupled** — review both before executing either (as stated in legacy cleanup’s header).
