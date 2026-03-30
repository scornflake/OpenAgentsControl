# Documentation alignment (post–strict Phase 2)

**Status:** **Step 1 (documentation alignment) complete** — README, Zendesk, `DATA_FORMAT.md`, dataset README, `sft_data_flow` callout, shell headers, and `INGEST_REFACTOR_LEGACY_PATHS.md` updated for Phase 2 filenames (`configuration.yaml`, `sharegpt.jsonl`, `stage_2_audit.jsonl`, `select-answers --clean`, `multi-turn` / `summarize`). Execute **strict Phase 2** code work before or in parallel as already merged in-repo.

**Goal:** One consistent story across READMEs, training docs, pipeline tables, and inline code comments for the ingest refactor: **config name**, **stage 3 artifacts**, **approach enum**, and **stage 5 / SFT paths**.

**Principle:** Documentation leads implementation for naming and mental model; adjust this plan if a later code plan contradicts it (reconcile in the master plan, not ad hoc).

---

## 1. Config and schema

| Topic | Align |
|--------|--------|
| Dataset / experiment config | **`configuration.yaml`** with **`schema_version: 2`** — no `answer_selection.yaml` as a supported or “legacy accepted” path in user-facing docs. |
| Source template | Prefer **`server/config/configuration.yaml`** (or documented path) over any `answer_selection.yaml` mention in top-level README / pipeline docs. |

**Files to review/update (non-exhaustive):** [`README.md`](../../README.md), [`docs/features/zendesk.md`](../features/zendesk.md), [`server/data/datasets/README.md`](../../server/data/datasets/README.md), [`docs/training/DATA_FORMAT.md`](../training/DATA_FORMAT.md), [`docs/training/sft_data_flow_and_prompt_contracts.md`](../training/sft_data_flow_and_prompt_contracts.md) (if still current), shell script headers under `server/*.zsh`.

---

## 2. Stage 3 outputs (ingest / selection)

| Artifact | Role in docs |
|----------|----------------|
| **`sharegpt.jsonl`** | Primary training-oriented JSONL produced by stage 3. |
| **`stage_2_audit.jsonl`** | Audit / gold-selection record; not the old `answers.jsonl` pipeline. |
| **`parse_failures.jsonl`**, **`experiment_summary.md`** | Mention where relevant to operators. |
| **`select-answers --clean`** | Single documented reset path; shell wrappers delegate here. |

Explicitly **retire** user-facing language that implies **`answers.jsonl`** is the current stage 3 output (except historical/migration notes if kept in one place).

---

## 3. Approach names (`multi-turn` / `summarize`)

| Old (remove from “current” docs) | New (standard terms) |
|-----------------------------------|----------------------|
| Opaque **`A` / `B` / `C` / `D`** in narrative docs | **`multi-turn`** and **`summarize`** where describing the Phase 2 ingest pipeline. |

Training / experiment docs that still describe **`training_config.yaml`** with `approach: C|D` should either (a) say “maps to multi-turn/summarize” in a short compatibility note, or (b) defer to [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md) §2 if that migration is not done yet — **pick one** and match [`ingest_refactor_master_plan.md`](ingest_refactor_master_plan.md).

---

## 4. Stage 5 and SFT layout

| Topic | Align |
|--------|--------|
| **`export-sft`** inputs | **`sharegpt.jsonl`** → splits under **`sft/`** (and manifest); document as implemented. |
| On-disk names | Match [`docs/training/DATA_FORMAT.md`](../training/DATA_FORMAT.md) after edit; fix any drift in README pipeline table. |

---

## 5. Tracking file: [`docs/training/INGEST_REFACTOR_LEGACY_PATHS.md`](../training/INGEST_REFACTOR_LEGACY_PATHS.md)

This file is a **debt ledger**, not a spec.

- **After this documentation pass:** Rewrite the introduction so it matches the strict Phase 2 story; remove or shorten rows that are fully addressed; keep only **remaining** code/doc debt with pointers to the relevant execution plan.
- **Do not** treat it as a blocker for coding work — but **do** refresh it whenever a listed area is fixed (or fold updates into the tail of [`ingest_refactor_post_phase2_tools_and_cleanup.md`](ingest_refactor_post_phase2_tools_and_cleanup.md) per the master plan).

---

## 6. Acceptance criteria

- [x] Top-level [`README.md`](../../README.md) pipeline table and stage descriptions match §§1–4 above.
- [x] Zendesk pipeline doc and dataset README agree on artifact names and stages.
- [x] `DATA_FORMAT.md` (and related training docs) list the canonical filenames for a Phase 2 dataset folder.
- [x] `INGEST_REFACTOR_LEGACY_PATHS.md` reflects what is **still** outstanding after the doc sweep (tooling debt table retained; doc-only debt removed).
- [x] No doc claims frozen **`answer_selection.yaml`** is accepted for new work.

---

## 7. Out of scope (covered elsewhere)

- Implementing tool migrations — [`ingest_refactor_post_phase2_tools_and_cleanup.md`](ingest_refactor_post_phase2_tools_and_cleanup.md).
- Deleting frozen YAML on disk — [`ingest_refactor_legacy_cleanup.md`](ingest_refactor_legacy_cleanup.md).
- File rename policy for old `answers.jsonl` on disk — [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md).
