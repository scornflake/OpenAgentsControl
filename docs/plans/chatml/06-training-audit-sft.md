# 06 — Training audit (sft.py + 6-train-sft.zsh)

**Naming:** [README.md — Naming convention](README.md#naming-convention) (`chatml-audit-*.jsonl`, `test_sft_chatml_audit.py`, `write_chatml_audit`).

**Scope:** `server/training/train/sft.py`, `server/6-train-sft.zsh`.  
**Depends on:** nothing (stage 6 consumes `sft/{train,val}.jsonl` which is already `messages` format; this plan only changes flag names and output filenames).  
**Blocked by this:** nothing.

---

## Goal

Rename the "write-sharegpt" audit flags, output filenames, and `training_run.json` key so nothing in stage 6 uses the word "sharegpt". The audit JSONL rows themselves already contain `messages`/`role`/`content` — the format does not change, only the names.

---

## Changes: `training/train/sft.py`

### Rename internal functions

| Old | New |
|-----|-----|
| `_resolve_write_sharegpt` | `_resolve_write_chatml_audit` |
| `_write_sharegpt_audit_jsonl` | `_write_chatml_audit_jsonl` |

### Rename CLI flags

Both flags are in a mutually exclusive group:

| Old flag | New flag |
|----------|----------|
| `--write-sharegpt` | `--write-chatml-audit` |
| `--no-write-sharegpt` | `--no-write-chatml-audit` |

Updated help strings:
```python
# Old
"--write-sharegpt: Write sharegpt-train.jsonl and sharegpt-eval.jsonl under --output
 (post max_seq filter)."

# New
"--write-chatml-audit: Write chatml-audit-train.jsonl and chatml-audit-eval.jsonl
 under --output (post max_seq filter)."
```

```python
# Old
"--no-write-sharegpt: Do not write audit JSONL (overrides default-on for
 multi-turn/summarize / C/D)."

# New
"--no-write-chatml-audit: Do not write audit JSONL (overrides default-on for
 multi-turn/summarize / C/D)."
```

### Output filenames

```python
# Old
output_dir / "sharegpt-train.jsonl"
output_dir / "sharegpt-eval.jsonl"

# New
output_dir / "chatml-audit-train.jsonl"
output_dir / "chatml-audit-eval.jsonl"
```

### `training_run.json` key

```python
# Old
training_run["write_sharegpt"] = do_write_sharegpt

# New
training_run["write_chatml_audit"] = do_write_chatml_audit
```

### `--data` help string

```python
# Old
"HF messages from export-sft (sharegpt pipeline) or generic rows"

# New
"HF messages from export-sft (ChatML pipeline) or generic rows"
```

---

## Changes: `server/6-train-sft.zsh`

### YAML key parsing

Wherever the script reads `write_sharegpt` from `training_config.yaml` or passes `--write-sharegpt` / `--no-write-sharegpt` to Python, update to the new names:

```bash
# Old
write_sharegpt=$(yq '.write_sharegpt // "default"' "$config_file")
...
if [[ "$write_sharegpt" == "true" ]]; then
    python_args+=("--write-sharegpt")
elif [[ "$write_sharegpt" == "false" ]]; then
    python_args+=("--no-write-sharegpt")
fi

# New
write_chatml_audit=$(yq '.write_chatml_audit // "default"' "$config_file")
...
if [[ "$write_chatml_audit" == "true" ]]; then
    python_args+=("--write-chatml-audit")
elif [[ "$write_chatml_audit" == "false" ]]; then
    python_args+=("--no-write-chatml-audit")
fi
```

### Comment in script header

```bash
# Old
# Audit files: sharegpt-train.jsonl / sharegpt-eval.jsonl (written by default for multi-turn and summarize)

# New
# Audit files: chatml-audit-train.jsonl / chatml-audit-eval.jsonl (written by default for multi-turn and summarize)
```

---

## Existing `training_run.json` artifacts

Five committed `training_run.json` files contain `"write_sharegpt": true`:

```
server/data/experiments/openai4o-multi-turn/artifacts/training_run.json
server/data/experiments/openai54-summarized/artifacts/training_run.json
server/data/experiments/openai54-multi-turn/artifacts/training_run.json
server/data/experiments/Llama-3.1-8B-c/artifacts/training_run.json
server/data/experiments/Llama-3.1-8B-d/artifacts/training_run.json
```

In each, rename the key:
```json
// Old
{ "write_sharegpt": true, ... }

// New
{ "write_chatml_audit": true, ... }
```

These are static JSON artifacts from past runs. They do not need re-running — only the key rename.

---

## Existing audit JSONL artifacts

Check each `artifacts/` directory for `sharegpt-train.jsonl` / `sharegpt-eval.jsonl`. If present, rename via `git mv`:

```
sharegpt-train.jsonl → chatml-audit-train.jsonl
sharegpt-eval.jsonl  → chatml-audit-eval.jsonl
```

---

## Test changes

### Rename

`training/tests/test_sft_sharegpt_audit.py` → `training/tests/test_sft_chatml_audit.py`

### Update imports

```python
from training.train.sft import _resolve_write_chatml_audit, _write_chatml_audit_jsonl
```

### `_resolve_write_chatml_audit` tests

```python
# Old
_resolve_write_sharegpt(approach="multi-turn", write_sharegpt=False, no_write_sharegpt=False)

# New
_resolve_write_chatml_audit(approach="multi-turn", write_chatml_audit=False, no_write_chatml_audit=False)
```

### `_write_chatml_audit_jsonl` test

```python
# Old — output path was "sharegpt-train.jsonl"
path = tmp_path / "sharegpt-train.jsonl"

# New — output path is "chatml-audit-train.jsonl"
path = tmp_path / "chatml-audit-train.jsonl"
```

Assertions on JSON line keys are unchanged (the *content* of the rows already uses `messages`/`role`/`content`).

---

## How to verify

```bash
cd server
pytest training/tests/test_sft_chatml_audit.py -v
```

Manual smoke test:
```bash
python -m training.train.sft --help | grep chatml
# Should show: --write-chatml-audit, --no-write-chatml-audit
```
