# Future plan: config consolidation (deferred refactor §5)

## Goal

Reduce the number of overlapping YAML files and path indirections between Zendesk ingest, answer selection, SFT export, and body stripping.

## Current state (sketch)

- `config/answer_selection.yaml` — stage 4
- `config/sft_export.yaml` — stage 5 export
- `config/zendesk_export_fields.yaml`, `config/zendesk_author_ids.yaml`, `config/zendesk_body_strip.yaml` — stage 2 / shared
- Per-experiment `data/experiments/<exp>/config.yaml` (snapshots)

Body-strip rules are referenced from both `to-ndjson` and `export-sft`, which can drift if paths diverge.

## Proposed directions

1. **Single `config/zendesk.yaml` (or similar)** with sections: `fields`, `authors`, `body_strip`, optional `date_window` defaults.
2. **Merge overlapping keys** between `answer_selection.yaml` and `sft_export.yaml` (system prompt paths, date window, body strip path) into one “experiment defaults” file or explicit imports/includes (if YAML anchors are acceptable).
3. **Document** which file is authoritative for each stage in `docs/features/zendesk.md` and `DATA_FORMAT.md`.

## Out of scope for the main training refactor

No code changes in the primary refactor batch; this document is a placeholder for a follow-up PR.
