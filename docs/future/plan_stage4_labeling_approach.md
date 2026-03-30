# Future plan: answer-selection labeling approach

## Goal

Decide whether **LLM-assisted answer selection** (`select-answers`) remains the right tradeoff vs cheaper heuristics (e.g. last agent comment, first allowlisted agent reply) for your product and data distribution.

## Current state

`select-answers` (`server/training/data/select_answers.py`, configured via `config/answer_selection.yaml`) is the **only** answer-selection path. It uses an LLM to produce `answers.jsonl` with `comment_idx`, `answered`, `ticket_summary`, `comments_summary`, `confidence`, and `reasoning`. No heuristic alternative exists in the codebase.

> **Stage numbering note:** `answer_selection.yaml` and `DATA_FORMAT.md` call this "stage 4"; the root `README.md` calls it stage 3. Prefer the command name `select-answers` over a stage number.

[summarize / historical Approach B](../training/historical-approach-b-summary.md) (summary-conditioned SFT) depends on `ticket_summary` from `answers.jsonl`; [multi-turn / historical Approach A](../training/historical-approach-a-full-thread.md) (full thread) still relies on LLM-chosen `comment_idx` for the gold target.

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
