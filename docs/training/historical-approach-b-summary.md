# Approach B — Summary-conditioned user prompt *(historical)*

> **Status:** This document describes the **legacy** generic-row SFT shape (single **user** turn from **subject** + **`ticket_summary`**). The implementation **`format_approach_b`** / **`build_messages_from_generic_row(..., approach="B")`** was **removed** from the codebase in [master plan step 6](../plans/ingest_refactor_master_plan.md). Current ingest uses **`approach: summarize`** when the dataset uses summary-conditioned ShareGPT rows; Stage 6 uses **`summarize`** / **`D`** for generic materialization — not **B**.

**Conceptual mapping:** The old “Approach B” *idea* (problem summary instead of full thread in the user turn) maps to **summarize** in Phase 2; see [DATA_FORMAT.md §4](DATA_FORMAT.md#4-ingest-approach-multi-turn--summarize).

---

## What “Approach B” referred to (archival)

Training targeted the **next agent reply** given **subject**, a fixed tags line, and a **problem summary** (**`ticket_summary`** from labeling), **without** embedding the full prior thread in the user prompt.

Audit rows lived alongside **`tickets.ndjson`** (audit file on disk is now **`stage_2_audit.jsonl`**; rename legacy **`answers.jsonl`**).

**Do not** set **`approach: B`** in **`training_config.yaml`** today — it is rejected. Use **`summarize`** and Phase 2 artifacts.

---

## Related

- [historical-approach-a-full-thread.md](historical-approach-a-full-thread.md) *(historical)*  
- [multi-turn-generic-row.md](multi-turn-generic-row.md), [summarize-generic-row.md](summarize-generic-row.md)  
- [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md)  
