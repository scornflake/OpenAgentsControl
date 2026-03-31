# 02 — ChatML SFT export helpers

**Naming:** [README.md — Naming convention](README.md#naming-convention) (`chatml_sft_export.py`, `test_chatml_sft_export.py`).

**Scope:** `server/training/data/sharegpt_sft_export.py` and its direct test file.  
**Depends on:** plan 01 (imports `validate_chatml_row` from `ingest/chatml.py`).  
**Blocked by this:** plans 04, 05.

---

## Goal

Rename the helper module and replace all ShareGPT-specific helpers with ChatML-native ones. After this plan, nothing in `training/data/` converts from `conversations`/`from`/`value` — the conversion step that `sharegpt_conversations_to_hf_messages` performed no longer exists.

---

## File changes

### Rename

`training/data/sharegpt_sft_export.py` → `training/data/chatml_sft_export.py`

### Remove

| Symbol | Reason |
|--------|--------|
| `sharegpt_conversations_to_hf_messages` | Conversion no longer needed — ingest produces `messages` |
| `apply_platinum_to_conversations` | Operated on `from`/`value` turns; replaced below |

### Rename

| Old | New |
|-----|-----|
| `validate_export_sharegpt_row` | `validate_export_chatml_row` |
| `dedupe_sharegpt_by_ticket_id` | `dedupe_chatml_by_ticket_id` |
| `load_sharegpt_rows` | `load_chatml_rows` |

### Change: `validate_export_chatml_row`

```python
# Old — delegated to validate_sharegpt_row which checks conversations
from training.ingest.sharegpt import validate_sharegpt_row

# New — delegate to validate_chatml_row which checks messages
from training.ingest.chatml import validate_chatml_row
```

Additional check: `ticket_id` must be `int` (unchanged).

### Add: `apply_platinum_to_messages`

Replaces `apply_platinum_to_conversations`. Operates directly on the `messages` list:

```python
def apply_platinum_to_messages(messages: list[dict[str, Any]], ideal: str) -> bool:
    """Set the last assistant turn's content to *ideal*.

    Returns True if a turn was found and updated, False otherwise.
    """
    for turn in reversed(messages):
        if turn.get("role") == "assistant":
            turn["content"] = ideal.strip()
            return True
    return False
```

### Keep unchanged (no signature or behaviour change)

| Symbol | Notes |
|--------|-------|
| `MinQuality` | Type alias — no change |
| `quality_meets_floor` | Already works without ShareGPT format |
| `last_assistant_content` | Already reads `role`/`content` |
| `last_user_content` | Already reads `role`/`content` |
| `sft_supervision_content` | Already reads `messages` / `role` |

---

## Caller updates (same PR)

```python
# export_sft.py
from training.data.chatml_sft_export import (
    validate_export_chatml_row,
    dedupe_chatml_by_ticket_id,
    load_chatml_rows,
    apply_platinum_to_messages,
)

# compare_processed.py
from training.data.chatml_sft_export import (
    load_chatml_rows,
    apply_platinum_to_messages,
)
```

---

## Test changes

### Rename

`training/tests/test_sharegpt_sft_export.py` → `training/tests/test_chatml_sft_export.py`

### Update imports

```python
from training.data.chatml_sft_export import (
    quality_meets_floor,
    sft_supervision_content,
    validate_export_chatml_row,
    apply_platinum_to_messages,
)
```

### Update fixture rows

Validation tests change from:
```python
{"conversations": [{"from": "system", "value": "..."}, ...], "ticket_id": 101, ...}
```
to:
```python
{"messages": [{"role": "system", "content": "..."}, ...], "ticket_id": 101, ...}
```

### Add: test for `apply_platinum_to_messages`

```python
def test_apply_platinum_to_messages_replaces_last_assistant():
    msgs = [
        {"role": "system",    "content": "sys"},
        {"role": "user",      "content": "q"},
        {"role": "assistant", "content": "original answer"},
    ]
    result = apply_platinum_to_messages(msgs, "  platinum answer  ")
    assert result is True
    assert msgs[-1]["content"] == "platinum answer"

def test_apply_platinum_to_messages_no_assistant_returns_false():
    msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "q"}]
    assert apply_platinum_to_messages(msgs, "x") is False
```

### Remove: test for `sharegpt_conversations_to_hf_messages`

No replacement — this function is deleted.

---

## How to verify

```bash
cd server
pytest training/tests/test_chatml_sft_export.py -v
```
