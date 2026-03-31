# ChatML Migration — Plan Index

Migrate every "ShareGPT" artifact to the **OpenAI chat / ChatML** format: `messages` array of `{"role", "content"}` turns, written to `chatml.jsonl`.

## Naming convention

Use **one** set of names everywhere (code, tests, docs, plans). Do not use alternate spellings from older drafts.

| Kind | Canonical name |
|------|----------------|
| Ingest module | `server/training/ingest/chatml.py` |
| Row type alias | `ChatMLRow` |
| Validator | `validate_chatml_row` |
| SFT export helpers module | `server/training/data/chatml_sft_export.py` |
| Primary dataset JSONL | `chatml.jsonl` |
| System prompt file (global) | `config/prompts/chatml_system_prompt.txt` |
| Export manifest keys | `chatml_jsonl`, `chatml_sha256`; `export_row_format: "chatml_messages"` |
| Stage 6 audit JSONL | `chatml-audit-train.jsonl`, `chatml-audit-eval.jsonl` |
| `training_run.json` key | `write_chatml_audit` |
| Test: ingest builders | `test_chatml_builders.py` (not `test_chatml_dataset_row.py`) |
| Test: SFT export helpers | `test_chatml_sft_export.py` |
| Test: phase2 pipeline | `test_ingest_chatml_pipeline.py` |
| Test: SFT audit | `test_sft_chatml_audit.py` |
| Export test helper | `_chatml_line(...)` (not `_sharegpt_line`) |

## Terminology reminder

- **ChatML** — the format name used in prose, docs, CLI help.
- **`chatml`** — the token used in identifiers and filenames (no spaces).
- **`messages`** — the JSON array key: `[{"role": "system"|"user"|"assistant", "content": "..."}]`.
- **No `sharegpt`** — anywhere in code, filenames, or docs after migration.

## Dependency order

```
01-core-chatml-builders
        │
        ├──► 02-chatml-sft-export-helpers
        │           │
        │           ├──► 04-export-sft-and-manifest
        │           │           │
        │           │           └──► 10-stage-eval-platinum-and-chat  (manifest + eval/chat codepaths)
        │           │
        │           └──► 05-dataset-utilities-and-cli
        │
        └──► 03-select-answers-and-prompt-file
                    │
                    └──► 08-committed-data (needs 03 + 04 first)

06-training-audit-sft  ← independent of 01–05
07-tests               ← after owning code plans 01–06
09-docs-and-shell-headers ← after 01–08 and 10 (final doc pass)
```

Plan **10** depends on **04** (exported `sft/*.jsonl` with `messages`). It can proceed in parallel with **05–08** once **04** is done.

## Plans

| # | File | What changes | Can test independently? |
|---|------|--------------|------------------------|
| 01 | [01-core-chatml-builders.md](01-core-chatml-builders.md) | `ingest/sharegpt.py` → `ingest/chatml.py`; builders produce `messages` | Yes — unit tests |
| 02 | [02-chatml-sft-export-helpers.md](02-chatml-sft-export-helpers.md) | `sharegpt_sft_export.py` → `chatml_sft_export.py`; platinum on `messages` | Yes — unit tests |
| 03 | [03-select-answers-and-prompt-file.md](03-select-answers-and-prompt-file.md) | `select_answers.py` writes `chatml.jsonl`; prompt files renamed | Yes — clean + pipeline tests |
| 04 | [04-export-sft-and-manifest.md](04-export-sft-and-manifest.md) | `export_sft.py` reads `chatml.jsonl`; manifest v7 | Yes — integration tests |
| 05 | [05-dataset-utilities-and-cli.md](05-dataset-utilities-and-cli.md) | `compare_processed`, strip/filter, `cli.py`, layout | Yes — utility tests |
| 06 | [06-training-audit-sft.md](06-training-audit-sft.md) | `sft.py` flags + output filenames; `6-train-sft.zsh` | Yes — audit tests |
| 07 | [07-tests.md](07-tests.md) | Rename test files; cross-cutting test edits | After 01–06 |
| 08 | [08-committed-data.md](08-committed-data.md) | Convert on-disk datasets; re-export `sft/` | Needs 01–04 |
| 09 | [09-docs-and-shell-headers.md](09-docs-and-shell-headers.md) | Docs, shell headers, config comments | After 01–08 and **10** |
| 10 | [10-stage-eval-platinum-and-chat.md](10-stage-eval-platinum-and-chat.md) | Eval/chat/platinum codepaths; manifest key reads | After 04 |
