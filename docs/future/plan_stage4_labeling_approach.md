# Future plan: stage 4 labeling approach (deferred refactor §9)

## Goal

Decide whether **LLM-assisted answer selection** (`select-answers`) remains the right tradeoff vs cheaper heuristics (e.g. last agent comment, first allowlisted agent reply) for your product and data distribution.

## Context

Stage 4 produces `answers.jsonl` with `comment_idx`, `answered`, `ticket_summary`, `comments_summary`, etc. Approach **B** (summary-conditioned SFT) depends on LLM-generated summaries; Approach **A** (full thread) may still benefit from LLM picking among multiple agent replies.

## Questions to answer empirically

1. What fraction of tickets have **exactly one** allowlisted agent comment? (Heuristics may suffice.)
2. Does LLM-chosen `comment_idx` beat a simple policy on a **human spot-check** sample?
3. Cost/latency of running stage 4 at full corpus scale vs incremental.

## Possible outcomes

- **Keep LLM stage 4** — invest in provider reliability, schema validation, and reporting (`visualize-experiment`).
- **Hybrid** — heuristics for easy cases, LLM only when `roles.count("Agent") > 1` or low-confidence heuristics.
- **Drop LLM labeling** — only if product accepts noiser gold targets and Approach B is deprioritized or summaries come from elsewhere.

## Out of scope for the main training refactor

This is a **product/ML methodology** decision, not a code cleanup task; track experiments and document outcomes in `docs/training/`.
