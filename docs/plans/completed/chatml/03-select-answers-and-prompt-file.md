# 03 — select_answers + prompt file rename

**Naming:** [README.md — Naming convention](README.md#naming-convention) (`chatml.jsonl`, `test_ingest_chatml_pipeline.py`).

**Scope:** `server/training/data/select_answers.py`, prompt files, all `configuration.yaml` files that reference the prompt.  
**Depends on:** plan 01 (`ingest/chatml.py` must exist).  
**Blocked by this:** plan 08 (committed-data conversion needs `chatml.jsonl` to exist).

---

## Goal

Stage 3 (`select-answers`) writes `chatml.jsonl` instead of `sharegpt.jsonl`. The system prompt file is renamed everywhere. After this plan, `sharegpt.jsonl` is never created by the pipeline.

---

## Changes: `select_answers.py`

### Import

```python
# Old
from training.ingest.sharegpt import GoldFromRole, build_multi_turn_row, build_summarize_row

# New
from training.ingest.chatml import GoldFromRole, build_multi_turn_row, build_summarize_row
```

### `DEFAULT_TRAINING_SYSTEM_PROMPT`

```python
# Old
DEFAULT_TRAINING_SYSTEM_PROMPT = "config/prompts/sharegpt_system_prompt.txt"

# New
DEFAULT_TRAINING_SYSTEM_PROMPT = "config/prompts/chatml_system_prompt.txt"
```

### `_CLEAN_FILENAMES`

```python
# Old
_CLEAN_FILENAMES = ("sharegpt.jsonl", "stage_2_audit.jsonl", "parse_failures.jsonl",
                    "experiment_summary.md", "answers.jsonl")

# New
_CLEAN_FILENAMES = ("chatml.jsonl", "stage_2_audit.jsonl", "parse_failures.jsonl",
                    "experiment_summary.md", "answers.jsonl")
```

### Output path variable

```python
# Old
sharegpt_path = exp_dir / "sharegpt.jsonl"
...
append_answer(sharegpt_path, sharegpt_row)

# New
chatml_path = exp_dir / "chatml.jsonl"
...
append_answer(chatml_path, dataset_row)
```

### Return-value variable rename inside `process_ticket_phase2`

The return tuple stays the same positional shape. Only the *internal* variable name changes:

```python
# Old (internal)
sharegpt_row = build_multi_turn_row(...)
...
return answers_record, sharegpt_row, outcome, stderr_msgs, parse_failure_record

# New
dataset_row = build_multi_turn_row(...)
...
return answers_record, dataset_row, outcome, stderr_msgs, parse_failure_record
```

No change to callers — the tuple is unpacked positionally everywhere.

### Log / stderr messages

Any string containing `"sharegpt row"` should become `"dataset row"` or `"chatml row"`. Example:

```python
# Old
stderr_msgs.append("sharegpt row skipped: no gold comment")

# New
stderr_msgs.append("dataset row skipped: no gold comment")
```

### Docstring

Update module docstring and `process_ticket_phase2` docstring:
- "primary artifact: `sharegpt.jsonl`" → "primary artifact: `chatml.jsonl`"
- Any mention of ShareGPT row shape → ChatML row shape

---

## Prompt file changes

### Global prompt

```
server/config/prompts/sharegpt_system_prompt.txt
  → server/config/prompts/chatml_system_prompt.txt
```

Content is unchanged — only the filename changes.

### Global config references

**`server/config/configuration.yaml`** line 45:
```yaml
# Old
training_system_prompt_file: config/prompts/sharegpt_system_prompt.txt

# New
training_system_prompt_file: config/prompts/chatml_system_prompt.txt
```

**`server/config/sft_export.yaml`**:
```yaml
# Old
system_prompt_file: config/prompts/sharegpt_system_prompt.txt
# comment: "Ingest already embeds the system turn in sharegpt.jsonl..."

# New
system_prompt_file: config/prompts/chatml_system_prompt.txt
# comment: "Ingest already embeds the system turn in chatml.jsonl..."
```

### Per-dataset prompt files and configs

Four datasets reference `sharegpt_system_prompt.txt` in their `configuration.yaml`:

| Dataset | Has on-disk `sharegpt_system_prompt.txt`? |
|---------|-------------------------------------------|
| `data/datasets/openai-4o/` | Yes — rename the file |
| `data/datasets/openai-54mini-hashed/` | Check; rename if present |
| `data/datasets/qwen3.5/` | Check; rename if present |
| `data/datasets/openai-54mini/` | Check; rename if present |

For each dataset:
1. If `sharegpt_system_prompt.txt` exists in the dataset dir → `git mv` to `chatml_system_prompt.txt`.
2. Update `configuration.yaml` line: `training_system_prompt_file: chatml_system_prompt.txt`.

---

## Test changes

### `test_select_answers.py` — clean test

```python
# Old
(ds / "sharegpt.jsonl").write_text("{}\n")
...
assert not (ds / "sharegpt.jsonl").exists()

# New
(ds / "chatml.jsonl").write_text("{}\n")
...
assert not (ds / "chatml.jsonl").exists()
```

### `test_ingest_sharegpt_pipeline.py` → `test_ingest_chatml_pipeline.py`

Rename the file. Update assertions inside:

```python
# Old
answers_rec, sharegpt_row, outcome, _, _ = process_ticket_phase2(...)
assert "conversations" in sharegpt_row
roles = [t["from"] for t in sharegpt_row["conversations"]]
assert roles[0] == "system"
assert "gpt" in roles
system_value = sharegpt_row["conversations"][0]["value"]

# New
answers_rec, dataset_row, outcome, _, _ = process_ticket_phase2(...)
assert "messages" in dataset_row
roles = [m["role"] for m in dataset_row["messages"]]
assert roles[0] == "system"
assert "assistant" in roles
system_value = dataset_row["messages"][0]["content"]
```

---

## How to verify

```bash
cd server
pytest training/tests/test_select_answers.py training/tests/test_ingest_chatml_pipeline.py -v
```

Run `select-answers --clean` against a local dataset and confirm `chatml.jsonl` is removed (not `sharegpt.jsonl`).
