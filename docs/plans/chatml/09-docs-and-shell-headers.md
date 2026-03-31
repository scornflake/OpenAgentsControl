# 09 — Docs, shell headers, and config comments

**Naming:** [README.md — Naming convention](README.md#naming-convention) — docs and examples must use the same tokens as code (e.g. `test_chatml_builders.py`, not legacy unittest paths).

**Scope:** All markdown docs outside `docs/future/` (unless you opt in), shell script headers under `server/*.zsh`, comments in `server/config/*.yaml`, experiment `training_config.yaml` comment blocks, and any `README.md` under `server/data/` or experiments.  
**Depends on:** plans **01–08** and **10** (documentation must match final code: ingest through eval/chat).  
**Blocked by this:** nothing (last pass before merge).

---

## Goal

No document describes the training pipeline using ShareGPT terminology. Every doc downstream of stage 2 uses **ChatML**, `chatml.jsonl`, and `messages` / `role` / `content`. Shell headers and config comments match the **canonical names** in [README.md — Naming convention](README.md#naming-convention). Do not introduce synonyms such as `chatml_dataset_row.py`, `validate_chat_row`, or `test_chatml_dataset_row.py`.

---

## 1. Root `README.md`

### Stage table (stages 3–5)

| Stage | Old text | New text |
|-------|----------|----------|
| 3 | "writes `sharegpt.jsonl`" | "writes `chatml.jsonl`" |
| 5 | "`<dataset>/sharegpt.jsonl` → `sft/{train,val,test}.jsonl`" | "`<dataset>/chatml.jsonl` → `sft/{train,val,test}.jsonl`" |

### Data locations section

- `sharegpt.jsonl` (primary for SFT) → `chatml.jsonl` (primary for SFT)
- `filter-oversized-processed` and `strip-dropped-answers` align `chatml.jsonl` with `tickets.ndjson`
- "rename `answers.jsonl` → `stage_2_audit.jsonl`" note — keep (still valid)

### Docs pointer

- "NDJSON, **`sharegpt.jsonl`**, `stage_2_audit.jsonl`, SFT JSONL" → "NDJSON, **`chatml.jsonl`**, `stage_2_audit.jsonl`, SFT JSONL"

### Pipeline / onboarding bullets

Any bullet that lists stages, artifacts, or unittest commands must use `chatml.jsonl` and the **test module names** from the naming convention (e.g. `test_chatml_builders.py`, not `test_ingest_sharegpt.py`).

---

## 2. `docs/training/DATA_FORMAT.md`

Primary field reference for the repo. Full rewrite of every section that mentions ShareGPT, `sharegpt.jsonl`, `conversations`, `from`, `value`, or `gpt` turns (where meaning “assistant”).

### `chatml.jsonl` section (replaces `sharegpt.jsonl` section)

Use the table and structure already drafted in the previous version of this plan; ensure:

- Location: `data/datasets/{dataset_id}/chatml.jsonl`
- Field table includes `messages` and metadata keys unchanged from migration
- Platinum behavior: last **`assistant`** turn (not “gpt”)

### `sft/export_manifest.json`

- `export_row_format: "chatml_messages"`
- `schema_version: 7`
- Keys `chatml_jsonl`, `chatml_sha256` (not `sharegpt_*`)

### Unittest / copy-paste commands

Every example command that runs a test module must use the **renamed** modules (`test_chatml_builders.py`, `test_chatml_sft_export.py`, `test_ingest_chatml_pipeline.py`, `test_sft_chatml_audit.py`, etc.).

---

## 3. `docs/features/zendesk.md`

| Location | Change |
|----------|--------|
| Stage 3 output | `sharegpt.jsonl` → `chatml.jsonl` |
| Stage 5 | `sharegpt.jsonl` → `chatml.jsonl` for `5-export-sft.zsh` |
| Any artifact table | Same |

---

## 4. `docs/training/sft_data_flow_and_prompt_contracts.md`

- Stage 3 / 5 narrative: `chatml.jsonl` only
- Index tables: "ChatML + SFT export" (or equivalent)
- `from`/`value` → `role`/`content` wherever it described on-disk shape

---

## 5. `server/data/datasets/README.md`

- All `sharegpt.jsonl` bullets → `chatml.jsonl`
- `select-answers --clean` deletes `chatml.jsonl`
- `sft/*.jsonl` derived from `chatml.jsonl`

---

## 6. `server/config/sft_export.yaml`

Comments only (values updated in plan 03):

```yaml
# Ingest embeds the system turn in chatml.jsonl; training rows come from chatml.jsonl
# (ingest defines the assistant turn).
```

---

## 7. Secondary training docs — explicit file list

Run `rg -n "sharegpt|ShareGPT|sharegpt\.jsonl" <file>` on each; update or add a one-line historical note.

| File | Notes |
|------|--------|
| `docs/training/terms.md` | Terminology |
| `docs/training/evaluation.md` | Stage 10 / eval must reference `messages` and ChatML |
| `docs/training/qwen_models.md` | Any dataset path examples |
| `docs/training/multi-turn-generic-row.md` | Clarify generic row vs exported `chatml.jsonl` rows (see plan 10) |
| `docs/training/summarize-generic-row.md` | Same |
| `docs/training/INGEST_REFACTOR_LEGACY_PATHS.md` | Archive-style; update or header if it names old filenames |
| `docs/training/data_stripping.md` | Stage 2 only — optional single cross-link to ChatML ingest output (no full duplicate of format spec) |

---

## 8. Experiment and dataset READMEs

```bash
find server/data/experiments server/data/datasets -name 'README.md' -o -name '*.md' | head
```

Any mention of `sharegpt.jsonl`, ShareGPT, or old unittest names → update to ChatML / `chatml.jsonl` / current test modules.

---

## 9. Stage 9 (chat) and stage 10 (eval) — documentation only

Plan **10** changes Python (`chat_local.py`, `evaluate.py`, etc.). This plan updates **user-facing docs** so they stay aligned:

- **Eval** reads `sft/{val,test}.jsonl` with **`messages`** (ChatML). Mention that generic-row fallback builders exist for edge cases (see plan 10) if user-facing docs need a footnote.
- **Chat** (`9-chat.zsh`, `training.train chat`) uses `sft/export_manifest.json` — document that manifest v7 uses `chatml_*` keys where relevant.

---

## 10. `4-visualize.zsh` and experiment visualization

- **Shell:** Update header comments if they name `sharegpt.jsonl` or ShareGPT (same pattern as `4-compare-processed.zsh`).
- **Python:** If a visualize helper reads dataset JSONL, it must read `chatml.jsonl` (unlikely to be a separate module in plan 05 — verify with `rg visualize server/`). If the script only consumes audit HTML or metrics, **no** Python change beyond grep confirmation; still update headers here.

---

## 11. Shell script headers — full numbered list

Use this checklist (every script under `server/` that is part of the training pipeline):

| Script | What to fix |
|--------|-------------|
| `3-grade-experiment-answers.zsh` | Outputs `chatml.jsonl` |
| `4-compare-processed.zsh` | References `chatml.jsonl` |
| `4-visualize.zsh` | See §10 |
| `5-export-sft.zsh` | Reads `chatml.jsonl`, writes manifest v7 |
| `6-train-sft.zsh` | `chatml-audit-*.jsonl`, `write_chatml_audit` in YAML |
| `7-export-gguf.zsh`, `8-export-merged.zsh` | Grep; fix any ShareGPT strings |
| `9-chat.zsh` | Manifest / dataset wording; align with plan 10 |
| `10-evaluate.zsh` | Eval reads ChatML `messages`; align with plan 10 |

Quick grep:

```bash
rg -n "sharegpt|ShareGPT" server/[0-9]*.zsh server/[0-9][0-9]-*.zsh 2>/dev/null || true
```

(Adjust glob to match actual script names in the repo.)

---

## 12. `server/AGENTS.md`

Update any artifact names, stage descriptions, or test file names to match the migration.

---

## 13. `docs/plans/completed/` and other archived plans

Not runtime spec, but readers grep these files.

- Prefer **updating** stale `sharegpt.jsonl` phrases **or** adding a one-line header: *Superseded: primary dataset artifact is `chatml.jsonl` (ChatML); see `docs/plans/chatml/`.*

---

## 14. `docs/future/`

Per workspace rules, **not** a specification. Optional grep-clean or rename; **not** a blocker for the migration PR unless you explicitly want zero hits.

---

## 15. Final grep — required scope

Must return **no** matches for ShareGPT / `sharegpt.jsonl` in:

- `README.md` (repo root)
- `docs/**/*.md` except `docs/future/**` (unless you opt in)
- `server/**/*.md`
- `server/**/*.zsh`
- `server/config/**/*.yaml` (comments and values)

Suggested command (tune globs to match repo layout):

```bash
rg "sharegpt|ShareGPT" \
    README.md docs/ server/ \
    --glob '!docs/future/**' \
    --glob '!**/archive/**'
```

If you intentionally keep historical plans with old names, exclude `docs/plans/completed/**` from the **zero-results** requirement **or** apply §13.

---

## How to verify

- Manual spot-check: README pipeline table, DATA_FORMAT, zendesk, sft_data_flow, datasets README.
- `rg` as in §15 returns zero (with agreed exclusions).
- Every `python -m unittest` / `pytest` example in docs uses renamed test modules.
