# 05 — Dataset utilities and CLI

**Naming:** [README.md — Naming convention](README.md#naming-convention).

**Scope:** `compare_processed.py`, `strip_dropped_answers.py`, `filter_oversized_processed.py`, `data_preparation_layout.py`, `cli.py`.  
**Depends on:** plan 02 (`chatml_sft_export` for `compare_processed`).  
**Blocked by this:** nothing (these are leaf tools).

---

## Goal

All four dataset utility modules read `chatml.jsonl`, operate on `messages`/`role`/`content`, and have ChatML terminology in help text. No reference to `sharegpt` remains in any of these files.

---

## `compare_processed.py`

### Import

```python
# Old
from training.data.sharegpt_sft_export import (
    load_sharegpt_rows, apply_platinum_to_conversations,
    sharegpt_conversations_to_hf_messages, ...
)

# New
from training.data.chatml_sft_export import (
    load_chatml_rows, apply_platinum_to_messages, ...
)
```

### Path variable

```python
# Old
sharegpt_path = dataset_dir / "sharegpt.jsonl"

# New
chatml_path = dataset_dir / "chatml.jsonl"
```

### Rename internal function

```python
# Old
def _final_messages_for_sharegpt_row(row, platinum):
    conv = copy.deepcopy(row["conversations"])
    if platinum:
        applied = apply_platinum_to_conversations(conv, ideal)
        if not applied: return None
    return sharegpt_conversations_to_hf_messages(conv)

# New
def _final_messages_for_chatml_row(row, platinum):
    msgs = copy.deepcopy(row["messages"])
    if platinum:
        applied = apply_platinum_to_messages(msgs, ideal)
        if not applied: return None
    return msgs
```

### HTML output

Any hardcoded string `"sharegpt.jsonl"` in the generated HTML report body → `"chatml.jsonl"`.

### Local variable names

`sharegpt_rows` → `chatml_rows` everywhere in the function.

---

## `strip_dropped_answers.py`

### Docstring

```
# Old: ... strips rows from sharegpt.jsonl ...
# New: ... strips rows from chatml.jsonl ...
```

### Path variable

```python
# Old
sg_path = ds / "sharegpt.jsonl"

# New
chatml_path = ds / "chatml.jsonl"
```

### Rename internal function

```python
# Old
def _filter_sharegpt_jsonl_by_valid_ids(sharegpt_path, *, valid_ids):
    ...

# New
def _filter_chatml_jsonl_by_valid_ids(chatml_path, *, valid_ids):
    ...
```

Backup file name:
```python
# Old
sharegpt_path.rename(sharegpt_path.with_suffix(".jsonl.bak"))

# New (if backups are kept)
chatml_path.rename(chatml_path.with_suffix(".jsonl.bak"))
```

---

## `filter_oversized_processed.py`

### Docstring

```
# Old: ... audit JSONL and sharegpt.jsonl ...
# New: ... audit JSONL and chatml.jsonl ...
```

### Path variable

```python
# Old
sg_path = ds / "sharegpt.jsonl"

# New
chatml_path = ds / "chatml.jsonl"
```

### Rename internal function

```python
# Old
def _filter_sharegpt_jsonl_lines(sharegpt_path, *, dropped_ids):
    ...

# New
def _filter_chatml_jsonl_lines(chatml_path, *, dropped_ids):
    ...
```

---

## `data_preparation_layout.py`

### Module docstring — frozen config layout comment

```
# Old
data/datasets/<name>/sharegpt.jsonl     ← primary SFT output

# New
data/datasets/<name>/chatml.jsonl       ← primary SFT output
```

No code changes — this is a comment/docstring only.

---

## `cli.py`

### Top-level CLI description

```python
# Old
description = "Support trainer data tools  (sharegpt.jsonl → splits)"

# New
description = "Support trainer data tools  (chatml.jsonl → splits)"
```

### `select-answers --clean` help

```
# Old
"Deletes derived outputs: sharegpt.jsonl, stage_2_audit.jsonl, ..."

# New
"Deletes derived outputs: chatml.jsonl, stage_2_audit.jsonl, ..."
```

### `export-sft` subparser help string

```
# Old
"After ingest: read sharegpt.jsonl + tickets → sft/{train,val,test}.jsonl"

# New
"After ingest: read chatml.jsonl + tickets → sft/{train,val,test}.jsonl"
```

### `export-sft --dataset-dir` help

```
# Old
"Dataset directory containing sharegpt.jsonl and configuration.yaml"

# New
"Dataset directory containing chatml.jsonl and configuration.yaml"
```

### `filter-oversized-processed` help

```
# Old
"... audit JSONL and sharegpt.jsonl when present ..."

# New
"... audit JSONL and chatml.jsonl when present ..."
```

### `strip-dropped-answers` help

```
# Old
"Drop audit JSONL and sharegpt.jsonl rows whose ticket_id ..."

# New
"Drop audit JSONL and chatml.jsonl rows whose ticket_id ..."
```

### `compare-processed` help

```
# Old
"... (audit JSONL + sharegpt metrics) ..."

# New
"... (audit JSONL + ChatML metrics) ..."
```

---

## Test changes

### `test_compare_processed.py`

In `_write_dataset(name)`:
```python
# Old
sg = {"conversations": [...], "ticket_id": 4242, ...}
(d / "sharegpt.jsonl").write_text(json.dumps(sg, ...) + "\n")

# New
cm = {"messages": [{"role": "system", "content": "..."}, ...], "ticket_id": 4242, ...}
(d / "chatml.jsonl").write_text(json.dumps(cm, ...) + "\n")
```

### `test_strip_dropped_answers.py`

Fixtures:
```python
# Old
(ds / "sharegpt.jsonl").write_text(
    json.dumps({"ticket_id": 10, "conversations": []}) + "\n" + ...
)

# New
(ds / "chatml.jsonl").write_text(
    json.dumps({"ticket_id": 10, "messages": []}) + "\n" + ...
)
```

All `assert not (ds / "sharegpt.jsonl").exists()` → `assert not (ds / "chatml.jsonl").exists()` (and vice versa for existence checks).

### `test_filter_oversized_processed.py` (if it exists)

Same pattern — fixtures write `chatml.jsonl`.

---

## `4-visualize.zsh` (not a Python module in this plan)

Experiment visualization may only read audit HTML or metrics. **Confirm** with `rg sharegpt server/` on any Python entrypoint `visualize` invokes. If nothing reads `sharegpt.jsonl`, there is no dataset-path change here — **header comments** still go through plan **09** (`4-visualize.zsh`).

---

## How to verify

```bash
cd server
pytest training/tests/test_compare_processed.py \
       training/tests/test_strip_dropped_answers.py \
       training/tests/test_filter_oversized_processed.py -v
```

Also confirm:
```bash
python -m training.data.cli --help          # shows "chatml.jsonl"
python -m training.data.cli export-sft --help
python -m training.data.cli strip-dropped-answers --help
```
