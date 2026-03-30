# Phase 2 — Config/approach, gold selection, LLM steps, quality metric, ShareGPT output, platinum stores

**Depends on:** Phase 1 normalizer producing filtered/normalized comments.

**Goal:** Introduce `configuration.yaml` with the `approach` enum (spec lines 56–64), wire `approach` into all LLM branching, produce **ShareGPT JSONL** directly from ingest (spec lines 33–54, 72), split platinum into two approach-keyed stores (spec lines 66–70), and retire `answer_selection.yaml` / `answers.jsonl`.

---

## 2.1 `configuration.yaml` and approach enum

- **Migrate** all existing `answer_selection.yaml` fields into `configuration.yaml`; **delete** `answer_selection.yaml` after migration (no long-term backward compatibility).
- Required field: **`approach`**: `multi-turn` | `summarize` (spec lines 58–64).
- Semantics: "this dataset produces artifacts for consumption using the specified approach."
- Update loaders: rename/replace `load_answer_selection_config` (in [`data_preparation_layout.py`](../../server/training/data/data_preparation_layout.py)) to `load_dataset_config` or equivalent; grep for `answer_selection` across [`server/training/`](../../server/training/) and scripts and update every reference.

## 2.2 Gold comment selection

- Input to the select-answer LLM: **filtered/normalized** comments only (spec line 35).
- Gold = comment that marks the ticket answered (agent or user) — preserve JSON schema direction in [`server/training/data/select_answer_schema.py`](../../server/training/data/select_answer_schema.py); simplify prompts in [`server/config/prompts/select_answer_system.txt`](../../server/config/prompts/select_answer_system.txt) per spec:
  - Remove unused **product identification** (spec line 53).
  - Align with refactor goals (spec line 36); old prompt behavior is not authoritative.

## 2.3 LLM summarization (approach = `summarize` only)

- **Question summarization** (user voice, subject + `comment[0]`) — only when `approach=summarize` (spec lines 37–45).
- **Answer summarization** (agent tone, solution + steps) — only when `approach=summarize` (spec lines 46–49).
- **Multi-turn** (`multi-turn`): **no** question/answer summarization LLM calls for training row content (use normalized thread as appropriate for ShareGPT — detailed layout in implementation).

## 2.4 Question quality grading (all approaches)

- Always run LLM grading on **normalized** `comment[0]` (spec lines 50–52).
- Output field: **`question_quality`** — `high` | `med` | `low`; plus `question_quality_confidence`: `high` | `low` (for down-weighting uncertain highs).
- Both fields must appear as **top-level keys** in every `sharegpt.jsonl` row (Phase 3 filters on `question_quality`).
- Define a **JSON schema** (new module next to `select_answer_schema.py`) and **tests with mocked LLM outputs** (see Testing section below).

## 2.5 ShareGPT-only pipeline

- Emit **`sharegpt.jsonl`** (or equivalent single artifact name) directly from the ingest stage (spec line 72).
- Migrate any logic that currently lives in [`export_sft.py`](../../server/training/data/export_sft.py) / `select_answers` that **formats** or **massages** text into ShareGPT — that formatting belongs **here** or in shared helpers callable from inference (spec line 79).
- Remove or bypass the **answers.jsonl**-centric flow once ShareGPT rows are authoritative (delete dead code paths in Phase 4 if not sooner).

## 2.6 Options

- **Drop gold comment < 50 characters** — config flag, **default on** (spec line 54).

## 2.7 Two platinum stores

- **One store per approach** (spec lines 66–68).
- Editor shows **one** store at a time; active store follows **`approach`** from the dataset `configuration.yaml` (spec lines 69–70).
- Audit [`server/training/platinum_store.py`](../../server/training/platinum_store.py), [`server/training/eval/platinum_ui.py`](../../server/training/eval/platinum_ui.py), and tests [`test_platinum_store.py`](../../server/training/tests/test_platinum_store.py).

---

## Tests (required for each major component)

| Component | What to test | Notes |
|-----------|----------------|------|
| **`load_dataset_config` (or successor)** | Loads `configuration.yaml` fixtures: valid `approach`, required keys; **invalid** YAML / missing `approach` → clear error. | Fixtures in `tests/assets/config/`. |
| **Migration from `answer_selection.yaml`** | One test that old shape → new shape mapping (if a migrator exists) OR snapshot of **only** new shape if old loader is deleted in same phase. | No silent partial migration. |
| **Approach enum** | Invalid string rejected at load time; both `multi-turn` and `summarize` accepted. | Parametrized. |
| **Select-answer on normalized input** | Mock provider returns JSON; parser accepts; gold index points at normalized comment list. | Extend [`test_select_answers.py`](../../server/training/tests/test_select_answers.py) or add parallel suite for new entrypoint. |
| **Prompt / schema** | `select_answer_system.txt` changes: valid minimal/typical responses still parse; product-id field **absent** or ignored per spec. | Golden JSON files under `tests/assets/`. |
| **Question + answer summarization** | Only when `approach=summarize`: mock returns fixed summaries; assert **no** summarize calls scheduled when `approach=multi-turn`. | Spy/mock the provider call count and payloads. |
| **Quality grading schema** | Parse + validate `question_quality` (`high\|med\|low`) and `question_quality_confidence` (`high\|low`); reject malformed; default error handling. | New `test_question_quality_schema.py` (or similar). |
| **Quality always runs** | Same ticket with `multi-turn` and `summarize`: quality call **both** times; summarize calls differ per table above. | Parameterized tests. |
| **Short gold filter** | Gold text 49 chars with flag on → row dropped; flag off → kept; boundary at exactly 50 chars. | Unit tests on pure function applied after gold resolution. |
| **ShareGPT builder** | Given normalized thread + gold + optional summaries → one JSON object per row; top-level `answered` (bool) and `question_quality` / `question_quality_confidence` present; keys stable for training. | Compare to fixture `expected_sharegpt.json` (small). |
| **Dual platinum store resolution** | Given `approach`, correct file path or store id is chosen; wrong approach does not read the other store. | Use temp directories with two minimal JSONL files. |
| **`platinum_store.py` helpers** | `load_platinum`, exclusions, overrides — extend [`test_platinum_store.py`](../../server/training/tests/test_platinum_store.py) for two-store keys and collision rules. | |
| **Platinum editor / UI** | If `platinum_ui.py` gains routes or args: **smoke test** that loads with `--help` or a minimal Flask/CLI test client; or unit-test pure functions extracted from the UI layer. | Prefer testing **logic** without a browser; optional Playwright only if already in repo. |
| **End-to-end (mocked LLM)** | One pipeline test: normalized ticket dict → final ShareGPT line (all LLM calls stubbed). | Lives in `tests/test_ingest_sharegpt_pipeline.py` or equivalent. |

**Regressions:**
- When retiring `answers.jsonl` as primary artifact, add a test that **fails** if code paths still require `answers.jsonl` for the new flow.
- Test or CI check that no module imports the old default filename **`answer_selection.yaml`** except in migration tests. Prevents partial reverts.

---

## Acceptance criteria

- [ ] CLI and training read `configuration.yaml` only; `answer_selection.yaml` fully removed.
- [ ] `approach=summarize` runs summarize LLM steps; `approach=multi-turn` does not.
- [ ] Quality grading runs for both approaches.
- [ ] End-to-end test: normalized ticket → gold index + `question_quality` + `answered` (bool) + ShareGPT record (provider mocked).
- [ ] Prompt files updated; product identification removed.
- [ ] Two platinum files or namespaces on disk; documented paths (e.g. under `server/data/platinum/`).
- [ ] Editor UX documented briefly in server README or `docs/training/`.
- [ ] **All rows in the Testing table above** have corresponding automated tests before the phase is considered complete.

---

## Likely touchpoints

- [`server/training/data/select_answers.py`](../../server/training/data/select_answers.py)
- [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py)
- [`server/training/data/data_preparation_layout.py`](../../server/training/data/data_preparation_layout.py)
- [`server/training/platinum_store.py`](../../server/training/platinum_store.py)
- [`server/training/eval/platinum_ui.py`](../../server/training/eval/platinum_ui.py)
- New prompts for quality + summarize (under `server/config/prompts/`)

## Risks

- Existing `platinum.jsonl` migration: one-time split or regenerate; spec allows delete/retrain.
