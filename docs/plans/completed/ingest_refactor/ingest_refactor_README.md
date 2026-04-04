# Ingest refactor — implementation plans

**Spec:** [`../archive/rework_data_flow.md`](../archive/rework_data_flow.md)

**Branch:** `ingest-refactor` (create before starting Phase 1).

**Principle:** No long-term backward compatibility with the old pipeline; delete/retrain as needed after each phase lands, per the spec.

Execute in order. Each phase should merge as a **tested, working** slice.

## Testing policy

Every phase must add or extend **automated tests** for each **major change or new component** introduced in that phase. Concretely:

- **New module / public API** — unit tests in `server/training/tests/` (or colocated `tests/` next to the package), covering happy path + representative edge cases.
- **CLI / config / loaders** — tests that parse fixtures and assert behavior (argparse or thin wrappers where needed).
- **LLM-facing code** — tests use **fixed strings or mocks** for provider responses; assert schema validation and branching (`approach`, quality tiers, etc.).
- **Regressions** — when deleting old paths, keep or replace tests so coverage does not drop silently.

Do not merge a phase with only manual verification unless explicitly agreed; optional smoke steps (e.g. full training run) stay **additional** to automated tests.

| Phase | Document | Focus |
|------|------------|--------|
| 1 | [`ingest_refactor_phase_1_normalize.md`](ingest_refactor_phase_1_normalize.md) | Per-comment pipeline: Talon → body strip → PII → normalization; reusable module boundaries |
| 2 | [`ingest_refactor_phase_2_llm_sharegpt.md`](ingest_refactor_phase_2_llm_sharegpt.md) | `configuration.yaml` + `approach` enum; gold selection; LLM summarize (summarize only) + quality (always); ShareGPT output; two platinum stores; drop `answer_selection.yaml` / `answers.jsonl` |
| 3 | [`ingest_refactor_phase_4_split_train.md`](ingest_refactor_phase_4_split_train.md) | Thin split/export stage; `--answered-only`; quality floor (default medium); platinum overrides |

After Phase 3, remove or rewrite obsolete scripts/docs that still reference `answer_selection.yaml` / approach A/B / text-blob training paths.

**Post-refactor ordering (docs, renames, tools, legacy cleanup):** see [`ingest_refactor_master_plan.md`](ingest_refactor_master_plan.md). **Documentation alignment** (filenames, approaches, pipeline copy) is [**step 1**](ingest_refactor_documentation_alignment.md) before large code migrations.
