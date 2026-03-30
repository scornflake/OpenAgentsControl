# Ingest refactor — remaining tooling debt (post–strict Phase 2 docs)

**Canonical pipeline (documented):** Stage 3 **`select-answers`** uses **`configuration.yaml`** (`schema_version: 2`), writes **`sharegpt.jsonl`** + **`stage_2_audit.jsonl`**, and resets with **`select-answers --clean`**. Stage 5 **`export-sft`** reads **`sharegpt.jsonl`** → **`sft/`**. Audit tools require **`stage_2_audit.jsonl`** on disk (rename legacy **`answers.jsonl`** if needed). See [DATA_FORMAT.md](DATA_FORMAT.md), [README.md](../../README.md), and [docs/plans/ingest_refactor_master_plan.md](../plans/ingest_refactor_master_plan.md) step **6**.

This file lists **optional follow-ups** (mostly prose/docs). It is a **tracker**, not a specification.

| Area | Path / entrypoint | Notes |
|------|-------------------|--------|
| Zendesk helper comment | `training/zendesk/body_strip.py` | Comment may reference old export-sft wording. |

When a row is fixed, delete it here or update the note in the same PR. Goal: **empty table** or delete this file when the remaining rows are cleared.
