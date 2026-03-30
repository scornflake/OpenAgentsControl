# Post–Phase 2: tools off `answers.jsonl` + dataset/repo cleanup

**Placement:** Companion to [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) (rename and reader updates) and [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) (frozen YAML deletion overlap).

**Depends on:** Strict Phase 2 / `select-answers` work complete: `configuration.yaml` only, v1 path removed, `select-answers --clean`, and removal of [`server/3-strip-dropped-answers.zsh`](../../server/3-strip-dropped-answers.zsh) per the strict Phase 2 plan (`.cursor/plans/align_grade-experiment_script_781f3e5a.plan.md`).

**Goal:** Finish migrating utilities that still assume **`answers.jsonl`**, align docs and tests with **`sharegpt.jsonl`** / **`stage_2_audit.jsonl`**, and complete optional repo hygiene (frozen legacy configs).

---

## 1. Tooling: read paths and behavior

| Tool | Code | Action |
|------|------|--------|
| Visualize | [`server/training/data/visualize_experiment.py`](../../server/training/data/visualize_experiment.py) | Read **`stage_2_audit.jsonl`** and/or **`sharegpt.jsonl`**; map rows to the same HTML report fields as today. |
| Filter oversized | [`server/training/data/filter_oversized_processed.py`](../../server/training/data/filter_oversized_processed.py) | Apply token limits to **`sharegpt.jsonl`** (and tickets NDJSON) in line with ingest. |
| Compare processed | [`server/training/data/compare_processed.py`](../../server/training/data/compare_processed.py) | Load metrics from **`stage_2_audit.jsonl`** (or equivalent) instead of **`answers.jsonl`** for left/right diff. Token breakdown already uses ShareGPT — keep consistent. |
| CLI | [`server/training/data/cli.py`](../../server/training/data/cli.py) | Update **`visualize-experiment`**, **`filter-oversized-processed`**, **`compare-processed`** help strings. |
| Strip dropped rows | [`server/training/data/strip_dropped_answers.py`](../../server/training/data/strip_dropped_answers.py) | **Decide:** delete module + CLI subcommand if redundant with **`select-answers --clean`** + ticket regeneration, **or** repoint to stripping **`sharegpt.jsonl`** / **`stage_2_audit.jsonl`** by `ticket_id`. The shell wrapper **`3-strip-dropped-answers.zsh`** is already removed in Phase A. |

| Docs | Path | Action |
|------|------|--------|
| Dataset README | [`server/data/datasets/README.md`](../../server/data/datasets/README.md) | Document **`sharegpt.jsonl`** / audit as stage 3 outputs; retire **`answers.jsonl`** as a current artifact name. |
| Date window / misc | [`server/training/data/date_window.py`](../../server/training/data/date_window.py) etc. | Update strings that reference **`answers.jsonl`** where they affect UX or errors. |

**Cross-link:** File renames and `export_sft` reader behavior belong in [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) — reconcile so one plan does not contradict the other (prefer **`stage_2_audit.jsonl`** as the audit filename; **`export_sft`** today reads **`sharegpt.jsonl`** only).

---

## 2. Repo cleanup (frozen configs)

Aligned with [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) §1:

- Delete frozen **`answer_selection.yaml`** copies under **`data/datasets/*`** once every dataset uses **`configuration.yaml`**.
- Remove **[`server/config/answer_selection.yaml`](../../server/config/answer_selection.yaml)** if superseded by **[`server/config/configuration.yaml`](../../server/config/configuration.yaml)**.

---

## 3. Tests

- Update fixtures per tool: prefer **`stage_2_audit.jsonl`** / **`sharegpt.jsonl`** naming ([`test_compare_processed.py`](../../server/training/tests/test_compare_processed.py), [`test_filter_oversized_processed.py`](../../server/training/tests/test_filter_oversized_processed.py), [`test_strip_dropped_answers.py`](../../server/training/tests/test_strip_dropped_answers.py), [`test_no_tags_policy.py`](../../server/training/tests/test_no_tags_policy.py), etc.).
- If **`strip-dropped-answers`** is removed, delete its tests and CLI registration.

---

## 4. Shell / README index

- After subcommands change, update **[`README.md`](../../README.md)** pipeline table (remove strip-dropped row if command is gone).
- **[`docs/features/zendesk.md`](../../docs/features/zendesk.md)** — stage 3 helpers row should match surviving scripts only.

---

## 5. Suggested order

**See [`ingest_refactor_master_plan.md`](ingest_refactor_master_plan.md)** for the full sequence (documentation alignment runs **before** rename + this tooling pass).

1. Execute or merge [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) where it still applies (reader paths, on-disk rename policy).
2. Migrate **visualize** → **compare** → **filter** (highest user visibility first) or in dependency order.
3. Resolve **strip-dropped** (delete vs rewrite).
4. Frozen YAML deletion + config file removal.
5. Docs sweep + tests green.

---

## Acceptance criteria

- [ ] No production code path **requires** **`answers.jsonl`** for Phase 2 datasets (except explicit migration/shim documented in the rename plan until retired).
- [ ] `python -m training.data --help` matches implemented subcommands.
- [ ] `docs/training/INGEST_REFACTOR_LEGACY_PATHS.md` updated when this phase completes.
