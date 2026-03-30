# Ingest refactor — remaining legacy / `answers.jsonl` debt (follow-up)

**Stage 3 (`select-answers`)** is **Phase 2 only**: `configuration.yaml` with `schema_version: 2`, outputs **`sharegpt.jsonl`** + **`stage_2_audit.jsonl`**. Resets use **`select-answers --clean`** (no v1 pipeline, no new `answers.jsonl` writes). The shell helper **`3-strip-dropped-answers.zsh`** is removed; see [`docs/plans/ingest_refactor_post_phase2_tools_and_cleanup.md`](../plans/ingest_refactor_post_phase2_tools_and_cleanup.md) for **visualize**, **filter-oversized**, **compare**, **strip-dropped** Python CLI, and frozen-YAML cleanup.

The following areas still reference **`answers.jsonl`**, generic Stage-5 rows, or older join semantics — they may need refactors or docs-only updates in a later pass:

| Area | Path / entrypoint | Notes |
|------|-------------------|--------|
| CLI help & utilities | `training/data/cli.py` — `visualize-experiment`, `export-unsloth-data`, `filter-oversized-processed`, `strip-dropped-answers`, `compare-processed` (title text) | Some subcommands still assume `answers.jsonl` for joins or cleanup. |
| Unsloth export | `training/data/export_unsloth_data.py` | Joins `answers.jsonl` + tickets. |
| Oversized / strip helpers | `training/data/filter_oversized_processed.py`, `training/data/strip_dropped_answers.py` | Operate on `answers.jsonl` alongside `tickets.ndjson`. |
| HTML visualize | `training/data/visualize_experiment.py` | Report from `answers.jsonl` + tickets. |
| Compare-processed (metrics) | `training/data/compare_processed.py` | **Token breakdown** uses `sharegpt.jsonl`; **answer-diff metrics** may still load `answers.jsonl` for left/right comparison. |
| Docs | `docs/training/sft_data_flow_and_prompt_contracts.md` | Describes older flows; revise when that doc is next edited. |
| Dataset README | `server/data/datasets/README.md` | May mention stage 5 + `answers.jsonl` in places. |
| Zendesk helper comment | `training/zendesk/body_strip.py` | Comment references export-sft (stale). |
| Eval / chat | `training/train/chat_local.py`, `training/prompts/ticket_user_prompt.py` | Generic-row and approach A–D paths remain for inference UX and legacy JSONL. |

This file is **not** a specification; it tracks cleanup debt after Phase 4 tooling alignment.
