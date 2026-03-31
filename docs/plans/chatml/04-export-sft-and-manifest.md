# 04 — export-sft and manifest v7

**Naming:** [README.md — Naming convention](README.md#naming-convention) (manifest keys `chatml_jsonl`, `chatml_sha256`; test helper `_chatml_line`).

**Scope:** `server/training/data/export_sft.py`.  
**Depends on:** plan 01 (builders), plan 02 (chatml_sft_export helpers).  
**Blocked by this:** plan 08 (committed-data re-export).

---

## Goal

`export-sft` reads `chatml.jsonl` (not `sharegpt.jsonl`), passes `messages` through without format conversion, and writes a v7 manifest with `chatml_*` keys. After this plan, `sharegpt_conversations_to_hf_messages` is never called.

---

## Changes: `export_sft.py`

### Bump schema version

```python
# Old
EXPORT_MANIFEST_SCHEMA_VERSION = 6

# New
EXPORT_MANIFEST_SCHEMA_VERSION = 7
```

### Import changes

```python
# Old
from training.data.sharegpt_sft_export import (
    validate_export_sharegpt_row,
    dedupe_sharegpt_by_ticket_id,
    load_sharegpt_rows,
    sharegpt_conversations_to_hf_messages,
    apply_platinum_to_conversations,
    ...
)

# New
from training.data.chatml_sft_export import (
    validate_export_chatml_row,
    dedupe_chatml_by_ticket_id,
    load_chatml_rows,
    apply_platinum_to_messages,
    ...
)
```

### Input path variable

```python
# Old
sharegpt_path = ds_dir / "sharegpt.jsonl"

# New
chatml_path = ds_dir / "chatml.jsonl"
```

### `_build_training_record`

Old signature: `_build_training_record(*, row, conversations_work)`

```python
# Old — converted conversations to HF messages
def _build_training_record(*, row, conversations_work):
    messages = sharegpt_conversations_to_hf_messages(conversations_work)
    ex = {k: row[k] for k in METADATA_KEYS}
    ex["messages"] = messages
    return ex

# New — messages are already in the right format
def _build_training_record(*, row, messages_work):
    ex = {k: row[k] for k in METADATA_KEYS}
    ex["messages"] = messages_work
    return ex
```

### `_apply_platinum_assistant_target`

```python
# Old
def _apply_platinum_assistant_target(ex, platinum, *, conversations):
    applied = apply_platinum_to_conversations(conversations, ideal)
    ex["messages"] = sharegpt_conversations_to_hf_messages(conversations)
    ex["__platinum_applied__"] = True
    return applied

# New
def _apply_platinum_assistant_target(ex, platinum, *, messages):
    applied = apply_platinum_to_messages(messages, ideal)
    ex["messages"] = messages   # already mutated in-place by apply_platinum_to_messages
    ex["__platinum_applied__"] = True
    return applied
```

### `run_export_sft` — main loop

```python
# Old
raw_rows = load_sharegpt_rows(sharegpt_path)
sharegpt_rows = dedupe_sharegpt_by_ticket_id(raw_rows)
...
conversations_work = copy.deepcopy(row["conversations"])
record = _build_training_record(row=row, conversations_work=conversations_work)

# New
raw_rows = load_chatml_rows(chatml_path)
chatml_rows = dedupe_chatml_by_ticket_id(raw_rows)
...
messages_work = copy.deepcopy(row["messages"])
record = _build_training_record(row=row, messages_work=messages_work)
```

### Error / validation messages

```python
# Old
f"export-sft: {p} line {line_no}: invalid sharegpt row ticket_id={tid}: ..."

# New
f"export-sft: {p} line {line_no}: invalid chatml row ticket_id={tid}: ..."
```

Also update the "not found" error:
```python
# Old
f"export-sft: sharegpt.jsonl not found: {sharegpt_path}"

# New
f"export-sft: chatml.jsonl not found: {chatml_path}"
```

### Manifest dictionary — key renames

| Old key | New key | Notes |
|---------|---------|-------|
| `export_row_format: "sharegpt_jsonl_to_hf_messages"` | `export_row_format: "chatml_messages"` | Value change |
| `sharegpt_jsonl` | `chatml_jsonl` | Key rename |
| `sharegpt_sha256` | `chatml_sha256` | Key rename |

All other manifest keys (`schema_version`, `min_quality`, `dataset_dir`, `experiment_name`, `tickets_ndjson`, `sft_config`, `system_prompt_file`, `trainable_only`, `split_mode`, `seed`, `*_ratio`, `as_of_utc`, `date_window`, `counts`, `skipped`, `platinum`) remain unchanged.

### Console output

```python
# Old
print(f"  {n_train} train / {n_val} val / {n_test} test  (HF messages, from sharegpt.jsonl)\n")

# New
print(f"  {n_train} train / {n_val} val / {n_test} test  (ChatML messages)\n")
```

---

## Test changes

### `test_export_sft.py`

#### Rename helper

```python
# Old
def _sharegpt_line(ticket_id, ...):
    return {"conversations": [{"from": "system", "value": "..."}, ...], "ticket_id": ..., ...}

# New
def _chatml_line(ticket_id, ...):
    return {"messages": [{"role": "system", "content": "..."}, ...], "ticket_id": ..., ...}
```

#### Fixture file

```python
# Old
(ds / "sharegpt.jsonl").write_text(...)

# New
(ds / "chatml.jsonl").write_text(...)
```

#### Manifest assertions

```python
# Old
assert manifest["export_row_format"] == "sharegpt_jsonl_to_hf_messages"
assert manifest["schema_version"] == 6
assert "sharegpt_jsonl" in manifest
assert "sharegpt_sha256" in manifest

# New
assert manifest["export_row_format"] == "chatml_messages"
assert manifest["schema_version"] == 7
assert "chatml_jsonl" in manifest
assert "chatml_sha256" in manifest
```

### `test_export_sft_integration.py`

All inline `sharegpt.jsonl` fixture-write blocks:
```python
# Old
(ds / "sharegpt.jsonl").write_text(json.dumps(row) + "\n")

# New
(ds / "chatml.jsonl").write_text(json.dumps(row) + "\n")
```

All inline row dicts change from `conversations`/`from`/`value` to `messages`/`role`/`content`.

### `test_export_sft_answered_only.py`

`_minimal_dataset(root, sharegpt_row)` → `_minimal_dataset(root, chatml_row)`:
- Parameter rename.
- Write to `ds / "chatml.jsonl"`.
- Row dict uses `messages` shape.

---

## How to verify

```bash
cd server
pytest training/tests/test_export_sft.py \
       training/tests/test_export_sft_integration.py \
       training/tests/test_export_sft_answered_only.py -v
```

Also run a manual export against a local dataset that has `chatml.jsonl` (produced by plan 03) and confirm `sft/export_manifest.json` has `schema_version: 7` and `chatml_jsonl` key.
