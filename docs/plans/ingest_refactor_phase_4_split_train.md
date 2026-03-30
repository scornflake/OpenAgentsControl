# Phase 3 — Thin split / export stage and training integration

**Depends on:** ShareGPT JSONL emitted from ingest (Phase 2), `configuration.yaml` + two platinum stores (Phase 2).

**Goal:** Implement [`../archive/rework_data_flow.md`](../archive/rework_data_flow.md) lines 74-79: downstream stage only **splits** (and filters by policy); no heavy formatting moved here — anything that changes text belongs in the ingest module (Phases 1-2).

## ShareGPT row field contract (from Phase 2)

Filters in this stage rely on the following top-level fields being present in every `sharegpt.jsonl` row:

- `answered` — boolean; `true` when a gold comment was selected.
- `question_quality` — string; one of `high` | `med` | `low`.

## 3.1 Responsibilities of the "stage 5" successor

- Select tickets allowed by **platinum** (exclusions, overrides).
- Preserve **`--answered-only`** (spec line 76).
- Add **quality filter**: train on `med` and above by default; CLI flag to set minimum tier (`high` / `med` / `low`) (spec lines 77-78). Field to filter on: `question_quality`.
- Apply **platinum** overrides for gold where present (spec line 78).
- **No** formatting/massaging of answers->SFT here — if found, move up to ingest (spec line 79).

## 3.2 Split ratios

Preserve the existing defaults from [`cli.py`](../../server/training/data/cli.py) and [`split_ndjson.py`](../../server/training/data/split_ndjson.py):

- `train` = 0.85, `val` = 0.10, `test` = 0.05

Ratios remain configurable via CLI flags (`--train-ratio`, `--val-ratio`, `--test-ratio`) as they are today.

## 3.3 Code cleanup

- Remove dead paths: old approach A/B, text-blob training inputs, redundant `answers.jsonl` dependencies.
- Update shell scripts in [`server/`](../../server/) (`5-export-sft.zsh`, `6-train-sft.zsh`, etc.) and docs that reference stage numbers or filenames.
- Align [`server/training/train/sft.py`](../../server/training/train/sft.py) / experiment YAML expectations with ShareGPT-only inputs.

## Tests (required for each major component)

| Component | What to test | Notes |
|-----------|----------------|------|
| **Split / export CLI** | argparse: default quality floor **medium**; `--min-quality` (or equivalent) maps `high` / `med` / `low` to filter predicate; invalid value errors. | Mirror patterns in [`cli.py`](../../server/training/data/cli.py) tests if present. |
| **Quality tier filter** | Rows with `question_quality=low` excluded when floor is `med`; included when floor is `low`; `high` only when floor is `high`. | Pure function tests on list of dicts (no I/O). |
| **`--answered-only`** | Unanswered tickets (`answered: false`) excluded when flag set; included when unset. | Fixture JSONL lines with top-level `answered` boolean. |
| **Platinum exclusion + override** | Ticket excluded when in platinum exclude list; assistant content overridden when platinum provides gold; order of precedence documented in test name. | Extend [`test_export_sft.py`](../../server/training/tests/test_export_sft.py) / [`test_generate_batch_platinum.py`](../../server/training/tests/test_generate_batch_platinum.py) as appropriate. |
| **No formatting in this stage** | Assert split code does **not** call normalizer or HTML strip (import guard or mock: normalizer not invoked). | Prevents regression of spec line 79. |
| **ShareGPT input validation** | Input file missing required fields (`answered`, `question_quality`) → fail fast with message; one happy path produces `train`/`val`/`test` shards of expected length at default 0.85/0.10/0.05 ratios. | Small temp dir. |
| **Training config** | Experiment YAML with `dataset_dir` pointing at fixture output still passes preflight / dry-run if the project has [`test_experiment_config.py`](../../server/training/tests/test_experiment_config.py). | Update fixtures when schema changes. |

**Docs:** Add a short "How to run tests for this phase" bullet under server README or `docs/training/` (can be one paragraph).

## Acceptance criteria

- [ ] Export/split command operates on ShareGPT JSONL + metadata from ingest.
- [ ] Default quality floor = **medium** (`question_quality`); documented CLI flag.
- [ ] Integration test: small fixture dataset through split with platinum + quality gates.
- [ ] Documentation index updated (`docs/training/DATA_FORMAT.md`, main README) to describe the new flow.
- [ ] **All rows in the Testing table above** have automated coverage before closing the phase.

## Verification (non-automated, optional)

- Run training smoke test on a tiny split after full pipeline (recommended once before closing the epic; **does not replace** automated tests above).
