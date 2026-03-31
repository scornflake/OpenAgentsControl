# Approach A — Full-thread user prompt *(historical)*

> **Status:** This document describes the **legacy** generic-row SFT shape (single **user** blob built from **`ticket.description`** + **`prior_comments`**). The implementation **`format_approach_a`** / **`build_messages_from_generic_row(..., approach="A")`** was **removed** from the codebase in [master plan step 6](../plans/ingest_refactor_master_plan.md). Current ingest uses **`approach: multi-turn`** in **`configuration.yaml`** and writes **ChatML** rows (`messages` in **`chatml.jsonl`**); Stage 6 uses **`multi-turn`** / **`C`** if generic materialization is ever needed — not **A**.

**Conceptual mapping:** The old “Approach A” *idea* (full thread before the gold reply) corresponds to **multi-turn** / thread-style training in Phase 2; see [DATA_FORMAT.md §4](DATA_FORMAT.md#4-ingest-approach-multi-turn--summarize) and [ticket_answering_methodology.md](ticket_answering_methodology.md).

---

## What “Approach A” referred to (archival)

Training targeted the **next public agent reply** given:

- Ticket metadata (**subject**, **opening message** in `ticket.description`), and  
- A **serialized thread** of prior comments in **`prior_comments`** (temporal cut so the gold at **`comment_idx`** appeared only in the **assistant** target, not the user prompt).

Labels were joined from **`tickets.ndjson`** + an audit JSONL file (historically often named **`answers.jsonl`** on disk). Stage 5 generic export was described as **approach-neutral**; Stage 6 was supposed to pass **`--approach A`** when materializing **user** text for that blob shape.

**Do not** set **`approach: A`** in **`training_config.yaml`** today — it is rejected. Use **`multi-turn`** and Phase 2 artifacts (**`chatml.jsonl`**, **`stage_2_audit.jsonl`**).

---

## Related

- [historical-approach-b-summary.md](historical-approach-b-summary.md) *(historical)*  
- [multi-turn-generic-row.md](multi-turn-generic-row.md), [summarize-generic-row.md](summarize-generic-row.md) — multi-turn / summarize generic aliases  
- [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md) — current pipeline  
