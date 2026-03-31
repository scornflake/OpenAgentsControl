# 01 — Core ChatML builders

**Naming:** Follow [README.md — Naming convention](README.md#naming-convention): module `ingest/chatml.py`, validator `validate_chatml_row`, test `test_chatml_builders.py` (do not use alternate names like `chatml_dataset_row.py` or `validate_chat_row`).

**Scope:** `server/training/ingest/sharegpt.py` and its direct test file.  
**Depends on:** nothing.  
**Blocked by this:** plans 02, 03.

---

## Goal

Replace the ShareGPT `conversations` / `from` / `value` row shape produced by the ingest builders with the ChatML `messages` / `role` / `content` shape. After this plan the only format that leaves `training/ingest/` is:

```json
{
  "messages": [
    {"role": "system",    "content": "..."},
    {"role": "user",      "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "ticket_id": 1001,
  "comment_idx": 2,
  "answered": true,
  "suppressed": false,
  "gold_from_role": "agent",
  "question_quality": "high",
  "question_quality_confidence": "high"
}
```

---

## File changes

### Rename

`training/ingest/sharegpt.py` → `training/ingest/chatml.py`

### Remove

| Symbol | Reason |
|--------|--------|
| `ConversationTurn = dict[str, str]` | `from`/`value` type; no longer used |
| `_make_turn(from_, value)` | Internal builder for old turn shape |
| `_assemble_row(*, turns, ...)` | Called by both builders to finalise conversations |

### Rename

| Old | New |
|-----|-----|
| `ShareGPTRow` | `ChatMLRow` |
| `validate_sharegpt_row` | `validate_chatml_row` |

### Change: `build_multi_turn_row`

Current output (simplified):
```python
{"conversations": [{"from": "system", "value": "..."}, {"from": "human", "value": "..."}, ...], ...}
```

New output:
```python
{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, ...], ...}
```

Role mapping:
- `system` → `"role": "system"`
- human comment → `"role": "user"`
- agent/gold comment → `"role": "assistant"`

### Change: `build_summarize_row`

Same role mapping. Three-turn shape becomes:
```python
{"messages": [
  {"role": "system",    "content": "<training_system_prompt>"},
  {"role": "user",      "content": "<question_summary>"},
  {"role": "assistant", "content": "<answer_summary>"}
], ...}
```

### Change: `validate_chatml_row`

Validate the new shape:
- `messages` key present and a non-empty list.
- Each element has `role` ∈ `{"system", "user", "assistant"}` and `content` as a non-empty string.
- First message `role == "system"`.
- At least one `"user"` and one `"assistant"` turn.
- All scalar metadata fields still required (`ticket_id`, `comment_idx`, `answered`, `suppressed`, `gold_from_role`, `question_quality`, `question_quality_confidence`).

### Keep unchanged

`GoldFromRole`, `VALID_QUALITY_VALUES`, `VALID_CONFIDENCE_VALUES`, `VALID_GOLD_FROM_ROLE` — no rename required.

---

## Caller update (in same PR)

`training/data/select_answers.py`:
```python
# Old
from training.ingest.sharegpt import GoldFromRole, build_multi_turn_row, build_summarize_row

# New
from training.ingest.chatml import GoldFromRole, build_multi_turn_row, build_summarize_row
```

Function signatures of `build_multi_turn_row` and `build_summarize_row` do **not** change — only return shape changes.

---

## Test changes

### Rename

`training/tests/test_ingest_sharegpt.py` → `training/tests/test_chatml_builders.py`

### Update imports

```python
from training.ingest.chatml import (
    build_multi_turn_row,
    build_summarize_row,
    validate_chatml_row,
)
```

### Update fixture assertions

Every place that asserts `row["conversations"]`, `turn["from"]`, `turn["value"]` must become:

```python
# OLD
assert row["conversations"][0]["from"] == "system"
assert row["conversations"][0]["value"] == expected_prompt

# NEW
assert row["messages"][0]["role"] == "system"
assert row["messages"][0]["content"] == expected_prompt
```

Role assertions:
- Old: `[t["from"] for t in row["conversations"]]` → `["system", "human", "gpt"]`
- New: `[m["role"] for m in row["messages"]]` → `["system", "user", "assistant"]`

### Update `ValidateShareGPTRowTests` → `ValidateChatMLRowTests`

- Helper `_valid_row()` builds a row with a `messages` list.
- Test cases for missing `messages`, non-list, empty list, bad `role`, missing `content`, wrong first role, etc.

---

## How to verify

```bash
cd server
pytest training/tests/test_chatml_builders.py -v
```

All pre-existing test cases must pass under the new names and shapes. No new test scenarios required by this plan beyond what already exist (just reshaping the assertions).
