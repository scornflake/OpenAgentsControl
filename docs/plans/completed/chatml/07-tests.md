# 07 — Test file renames and cross-cutting test changes

**Naming:** [README.md — Naming convention](README.md#naming-convention).

**Scope:** All test files under `server/training/tests/`.  
**Depends on:** plans 01–06 and **10** where tests cover eval, chat, or `build_messages_from_generic_row` (see plan 10). Otherwise 01–06 suffice for ingest/export/sft audit tests.  
**Blocked by this:** nothing.

---

## Goal

Rename every test file that contains "sharegpt" in its name and ensure no test fixture, import, or assertion refers to `sharegpt`, `conversations`, `from`/`value` turns, or the old flag names. Every test should pass against the new code without any compatibility shims.

---

## File renames

| Old filename | New filename | Owning plan |
|---|---|---|
| `test_ingest_sharegpt.py` | `test_chatml_builders.py` | 01 |
| `test_ingest_sharegpt_pipeline.py` | `test_ingest_chatml_pipeline.py` | 03 |
| `test_sharegpt_sft_export.py` | `test_chatml_sft_export.py` | 02 |
| `test_sft_sharegpt_audit.py` | `test_sft_chatml_audit.py` | 06 |

Use `git mv` for all renames so history is preserved.

---

## Per-file change summary

Each item below is the **net state** required after the owning plan is applied. This section serves as a checklist — verify each file before declaring the migration done.

### `test_chatml_builders.py` (was `test_ingest_sharegpt.py`)

- [ ] Imports `build_multi_turn_row`, `build_summarize_row`, `validate_chatml_row` from `training.ingest.chatml`
- [ ] Row shape assertions use `messages` / `role` / `content` (no `conversations`, `from`, `value`)
- [ ] `BuildMultiTurnTests._build(...)` and `BuildSummarizeTests._build(...)` assert `row["messages"]`
- [ ] `ValidateChatMLRowTests._valid_row()` builds a row with `messages` list
- [ ] All invalid-row tests check for bad `role` values, not bad `from` values

### `test_ingest_chatml_pipeline.py` (was `test_ingest_sharegpt_pipeline.py`)

- [ ] Unpacking: `answers_rec, dataset_row, outcome, _, _`
- [ ] `"messages" in dataset_row` (not `"conversations"`)
- [ ] `[m["role"] for m in dataset_row["messages"]]` — contains `"system"`, `"user"`, `"assistant"`
- [ ] `dataset_row["messages"][0]["content"]` for system prompt value
- [ ] No `sharegpt_row` variable name

### `test_chatml_sft_export.py` (was `test_sharegpt_sft_export.py`)

- [ ] Imports from `training.data.chatml_sft_export`
- [ ] Fixture rows use `messages` / `role` / `content`
- [ ] Tests `validate_export_chatml_row` (not `validate_export_sharegpt_row`)
- [ ] Tests `apply_platinum_to_messages` (new — see plan 02 for required test cases)
- [ ] No test for `sharegpt_conversations_to_hf_messages` (function deleted)

### `test_sft_chatml_audit.py` (was `test_sft_sharegpt_audit.py`)

- [ ] Imports `_resolve_write_chatml_audit`, `_write_chatml_audit_jsonl`
- [ ] `_resolve_write_chatml_audit(approach=..., write_chatml_audit=..., no_write_chatml_audit=...)`
- [ ] Output path is `"chatml-audit-train.jsonl"` (not `"sharegpt-train.jsonl"`)
- [ ] Existing assertions on row content (`messages`, `ticket_id`, etc.) are unchanged

### `test_export_sft.py` (no rename)

- [ ] Helper is `_chatml_line(...)` returning `{"messages": [...], ...}` (not `_sharegpt_line`)
- [ ] Fixture writes to `dataset/chatml.jsonl`
- [ ] `manifest["export_row_format"] == "chatml_messages"`
- [ ] `manifest["schema_version"] == 7`
- [ ] `manifest["chatml_jsonl"]` and `manifest["chatml_sha256"]` present
- [ ] No assertions on `"sharegpt_jsonl"` or `"sharegpt_sha256"` keys

### `test_export_sft_integration.py` (no rename)

- [ ] All inline row dicts use `messages` / `role` / `content`
- [ ] Fixtures write `dataset/chatml.jsonl`
- [ ] No reference to `conversations`, `from`, `value`

### `test_export_sft_answered_only.py` (no rename)

- [ ] `_minimal_dataset(root, chatml_row)` — parameter renamed
- [ ] Writes to `ds / "chatml.jsonl"`
- [ ] Inline `chatml_row` dicts use `messages` shape

### `test_compare_processed.py` (no rename)

- [ ] `_write_dataset(name)` writes `chatml.jsonl` with `messages`
- [ ] Row dict uses `role`/`content` not `from`/`value`
- [ ] No reference to `sharegpt_path`

### `test_select_answers.py` (no rename)

- [ ] `RunCleanDatasetOutputsTests.test_deletes_artifacts_with_yes`: creates `chatml.jsonl`, asserts it is deleted
- [ ] No reference to `sharegpt.jsonl`

### `test_strip_dropped_answers.py` (no rename)

- [ ] All fixture writes use `chatml.jsonl` path
- [ ] Row dicts use `{"ticket_id": ..., "messages": []}` (empty list is acceptable as a stub)
- [ ] Assertions check `chatml.jsonl` exists or not (not `sharegpt.jsonl`)

---

## Global grep check (run before declaring done)

```bash
cd server
rg -l "sharegpt|conversations.*from.*value" training/tests/
```

Must return zero results. Any remaining hits are regressions.

---

## How to verify

Run the full test suite:

```bash
cd server
pytest training/tests/ -v
```

All tests must pass. Zero `sharegpt` / `conversations` references should remain in test files.
