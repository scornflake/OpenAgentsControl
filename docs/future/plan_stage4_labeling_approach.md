# Future plan: answer-selection labeling approach

## Goal

Decide whether **LLM-assisted answer selection** (`select-answers`) remains the right tradeoff vs cheaper heuristics (e.g. last agent comment, first allowlisted agent reply) for your product and data distribution.

## Current state

`select-answers` ([`server/training/data/select_answers.py`](../../server/training/data/select_answers.py)) is the **only** answer-selection path. It reads per-dataset settings from **`server/data/datasets/<dataset_id>/configuration.yaml`** (Phase 2 snapshot; older docs referred to a standalone `answer_selection.yaml`). It uses an LLM to append rows to **`stage_2_audit.jsonl`** with `comment_idx`, `answered`, `ticket_summary`, `comments_summary`, `confidence`, and `reasoning` (see [DATA_FORMAT.md §2](../training/DATA_FORMAT.md#2-stage_2_auditjsonl-per-experiment)). It also writes **`chatml.jsonl`**. No heuristic alternative exists in the codebase.

> **Stage numbering note:** [README.md](../../README.md) and [DATA_FORMAT.md](../training/DATA_FORMAT.md) may number `select-answers` differently. Prefer the command name **`select-answers`** over a single global stage id.

[summarize / historical Approach B](../training/historical-approach-b-summary.md) (summary-conditioned SFT) depends on `ticket_summary` from audit rows; [multi-turn / historical Approach A](../training/historical-approach-a-full-thread.md) (full thread) still relies on LLM-chosen `comment_idx` for the gold target.

## Questions to answer empirically

None of these have been investigated yet.

1. What fraction of tickets have **exactly one** allowlisted agent comment? (Heuristics may suffice.)
2. Does LLM-chosen `comment_idx` beat a simple policy on a **human spot-check** sample?
3. Cost/latency of running `select-answers` at full corpus scale vs incremental.

## Possible outcomes

- **Keep LLM labeling** — invest in provider reliability, schema validation, and reporting (`visualize-experiment`).
- **Hybrid** — heuristics for easy cases, LLM only when `roles.count("Agent") > 1` or low-confidence heuristics.
- **Drop LLM labeling** — only if product accepts noisier gold targets and Approach B is deprioritized or summaries come from elsewhere.

## Scope

This is a **product/ML methodology** decision, not a code cleanup task; track experiments and document outcomes in `docs/training/`.
