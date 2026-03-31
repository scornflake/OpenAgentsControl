# Future plan: config consolidation (deferred refactor §5)

## Goal

Reduce the number of overlapping YAML files and path indirections between Zendesk ingest, answer selection, SFT export, and body stripping.

## Current state (sketch)

- **Per processed dataset:** `server/data/datasets/<dataset_id>/configuration.yaml` — Phase 2 ingest + answer-selection settings (replaces older standalone `answer_selection.yaml` per dataset).
- **Repo defaults / shared:** [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) (export-sft), [`server/config/configuration.yaml`](../../server/config/configuration.yaml) (training defaults), [`server/config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml), [`server/config/zendesk_author_ids.yaml`](../../server/config/zendesk_author_ids.yaml), [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) — ingest / projection / body strip.
- **Per training experiment:** `server/data/experiments/<exp>/training_config.yaml` (and artifacts under that tree).

Body-strip rules are referenced from both ingest / `to-ndjson` and `export-sft`, which can drift if paths diverge. See [DATA_FORMAT.md](../training/DATA_FORMAT.md) and [docs/features/zendesk.md](../features/zendesk.md) for how stages relate.

## Proposed directions

1. **Single `server/config/zendesk.yaml` (or similar)** with sections: `fields`, `authors`, `body_strip`, optional `date_window` defaults (today split across [`server/config/zendesk_export_fields.yaml`](../../server/config/zendesk_export_fields.yaml) and related files).
2. **Merge overlapping keys** between per-dataset **`configuration.yaml`** and [`server/config/sft_export.yaml`](../../server/config/sft_export.yaml) (system prompt paths, date window, body strip path) into one “experiment defaults” story or explicit imports/includes (if YAML anchors are acceptable).
3. **Document** which file is authoritative for each command in [`docs/features/zendesk.md`](../features/zendesk.md) and [`DATA_FORMAT.md`](../training/DATA_FORMAT.md).

## Out of scope for the main training refactor

No code changes in the primary refactor batch; this document is a placeholder for a follow-up PR.
