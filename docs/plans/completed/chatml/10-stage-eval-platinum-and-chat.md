# 10 — Stage 10 eval, platinum UI, and chat (manifest)

**Naming:** [README.md — Naming convention](README.md#naming-convention). User-facing strings must not say `sharegpt`.

**Scope:** `server/training/train/evaluate.py`, `server/training/eval/platinum_ui.py`, `server/training/train/sft.py` (generic-row path if touched), `server/training/prompts/ticket_user_prompt.py` (`build_messages_from_generic_row`), `server/training/train/chat_local.py`, tests that cover these paths.  
**Depends on:** plan 04 (`export-sft` produces `sft/{train,val,test}.jsonl` with embedded `messages` rows — the inputs stage 10 consumes).  
**Blocked by this:** plan 09 (documentation should describe the final eval + chat behavior after this plan).

---

## Goal

1. **No ShareGPT-shaped data path** in evaluation, platinum UI, or interactive chat: no `conversations` / `from` / `value`, no filenames or user-visible strings that say `sharegpt`.
2. **`export_manifest.json` v7** — any code that reads manifest fields for dataset provenance or hashing must use `chatml_jsonl` / `chatml_sha256` (not `sharegpt_*`). Grep after plan 04 lands.
3. **`build_messages_from_generic_row`** — this is **not** ShareGPT conversion. It builds `messages` from **generic** ticket-shaped rows (approaches C/D, multi-turn without pre-embedded messages). **Do not delete** solely because of the ChatML migration; it remains the fallback when a row has no non-empty `messages` list (see `evaluate._build_eval_dataset`). After migration, normal SFT rows from `export-sft` should always hit the `messages` branch; the fallback is for legacy or synthetic rows.

---

## `evaluate.py` — `_build_eval_dataset`

Current logic (simplified):

```python
pre = r.get("messages")
if isinstance(pre, list) and len(pre) > 0:
    msgs = pre
else:
    msgs = build_messages_from_generic_row(r, approach=approach)
```

**Actions:**

- [ ] Confirm `sft/val.jsonl` and `sft/test.jsonl` fixtures in tests use `messages` (post–plan 04).
- [ ] Grep for `sharegpt`, `conversations`, `from`/`value` in `evaluate.py` and related strings — must be zero after migration.
- [ ] Update module/docstrings if they still say “ShareGPT” or “generic row” in a misleading way; prefer “ChatML / `messages`” for exported rows and “generic row” only for the fallback path.

---

## `platinum_ui.py`

- [ ] Imports `build_messages_from_generic_row` — ensure call sites and comments do not reference ShareGPT.
- [ ] Any file paths or UI copy: `chatml.jsonl` where the primary dataset artifact is meant.

---

## `train/sft.py` (optional touch)

- [ ] If `build_messages_from_generic_row` is only used for non–`messages` rows, behavior matches evaluate; grep for `sharegpt` in help strings (already addressed in plan 06 for `--data`).

---

## `prompts/ticket_user_prompt.py` — `build_messages_from_generic_row`

- [ ] Docstring and comments: describe **generic** ticket rows, not ShareGPT.
- [ ] No `conversations`/`from`/`value` in implementation unless a legacy test still requires it (prefer tests that use `messages`).

---

## `train/chat_local.py` — stage 9 interactive chat

- [ ] Grep for manifest keys: if anything reads `sharegpt_jsonl` / `sharegpt_sha256`, switch to `chatml_jsonl` / `chatml_sha256` (may be **no code change** if chat only uses `sft_config`, `system_prompt_file`, counts — verify after plan 04).
- [ ] User-facing errors (`missing export_manifest.json`, etc.): must not mention ShareGPT.
- [ ] Header comment in `server/9-chat.zsh` (plan 09) cross-references this file.

---

## Tests

| File | Action |
|------|--------|
| `training/tests/test_generic_sft_prompting.py` | Rename tests only if they refer to ShareGPT; assertions should use `messages` where they represent exported SFT rows. |

Add or adjust tests if manifest key renames surface in chat or eval helpers.

---

## How to verify

```bash
cd server
rg "sharegpt|ShareGPT|conversations|\"from\"" training/train/evaluate.py training/train/chat_local.py training/eval/platinum_ui.py training/prompts/ticket_user_prompt.py
pytest training/tests/test_generic_sft_prompting.py -v
```

---

## Relation to other plans

- **Plan 05** covers `compare_processed` (stage 4). **Plan 10** covers stage **10** evaluate and stage **9** chat **codepaths**, not shell numbering collision.
- **Plan 09** updates **docs and shell headers** for stages 9–10; this plan updates **Python** so those docs are truthful.
