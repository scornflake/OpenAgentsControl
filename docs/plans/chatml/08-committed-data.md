# 08 — Committed data conversion

**Naming:** [README.md — Naming convention](README.md#naming-convention) (on-disk `chatml.jsonl` only).

**Scope:** `server/data/datasets/*/`, `server/data/experiments/*/artifacts/`.  
**Depends on:** plans 01, 03, 04 (code must be able to produce and consume `chatml.jsonl` before running these steps).  
**Blocked by this:** nothing (leaf).

---

## Goal

Every tracked data file that uses the ShareGPT format or the word "sharegpt" in its name is converted or renamed. After this plan the working tree contains no file named `sharegpt*.jsonl` and no JSONL with `conversations`/`from`/`value` rows.

---

## Step 1 — Convert `openai-4o/sharegpt.jsonl` → `chatml.jsonl`

This is the only committed `sharegpt.jsonl` on disk (1025 lines).

### Conversion script

Write a one-off script (not committed — run once, then discard):

```python
#!/usr/bin/env python3
"""Convert ShareGPT conversations rows to ChatML messages rows."""
import json, sys

ROLE_MAP = {"system": "system", "human": "user", "gpt": "assistant"}

in_path, out_path = sys.argv[1], sys.argv[2]
with open(in_path) as fin, open(out_path, "w") as fout:
    for line in fin:
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        row["messages"] = [
            {"role": ROLE_MAP[t["from"]], "content": t["value"]}
            for t in row.pop("conversations")
        ]
        fout.write(json.dumps(row, ensure_ascii=False) + "\n")
print("done")
```

Run:
```bash
cd server
python convert_sharegpt_to_chatml.py \
    data/datasets/openai-4o/sharegpt.jsonl \
    data/datasets/openai-4o/chatml.jsonl
```

Verify row count matches:
```bash
wc -l data/datasets/openai-4o/sharegpt.jsonl data/datasets/openai-4o/chatml.jsonl
```

Then remove the old file:
```bash
git rm data/datasets/openai-4o/sharegpt.jsonl
git add data/datasets/openai-4o/chatml.jsonl
```

---

## Step 2 — Rename per-dataset prompt file

```bash
git mv server/data/datasets/openai-4o/sharegpt_system_prompt.txt \
        server/data/datasets/openai-4o/chatml_system_prompt.txt
```

Update `openai-4o/configuration.yaml`:
```yaml
# Old
training_system_prompt_file: sharegpt_system_prompt.txt

# New
training_system_prompt_file: chatml_system_prompt.txt
```

Check other datasets for on-disk `sharegpt_system_prompt.txt`:
```bash
find server/data/datasets -name "sharegpt_system_prompt.txt"
```
Rename any found with `git mv` and update the corresponding `configuration.yaml`.

---

## Step 3 — Re-export `sft/` for `openai-4o`

The existing `sft/export_manifest.json` will be at schema v6 and reference `sharegpt_jsonl`. Re-run `export-sft` to regenerate it at v7:

```bash
cd server
python -m training.data.cli export-sft \
    --dataset-dir data/datasets/openai-4o \
    --split random \
    --seed 42
```

Confirm the new manifest:
```bash
python -c "import json; m=json.load(open('data/datasets/openai-4o/sft/export_manifest.json')); print(m['schema_version'], m.get('chatml_jsonl'))"
# Should print: 7 data/datasets/openai-4o/chatml.jsonl
```

Commit the regenerated `sft/{train,val,test,excluded}.jsonl` and `export_manifest.json`.

Note: `openai-54mini`, `openai-54mini-hashed`, `qwen3.5` have no `sharegpt.jsonl` on disk and do not need a re-export — only their `configuration.yaml` prompt file reference is updated (done in plan 03).

---

## Step 4 — Update `training_run.json` artifacts

Five files have `"write_sharegpt": true`. Rename the key in each:

```
server/data/experiments/openai4o-multi-turn/artifacts/training_run.json
server/data/experiments/openai54-summarized/artifacts/training_run.json
server/data/experiments/openai54-multi-turn/artifacts/training_run.json
server/data/experiments/Llama-3.1-8B-c/artifacts/training_run.json
server/data/experiments/Llama-3.1-8B-d/artifacts/training_run.json
```

One-liner (run from `server/`):
```bash
for f in \
  data/experiments/openai4o-multi-turn/artifacts/training_run.json \
  data/experiments/openai54-summarized/artifacts/training_run.json \
  data/experiments/openai54-multi-turn/artifacts/training_run.json \
  data/experiments/Llama-3.1-8B-c/artifacts/training_run.json \
  data/experiments/Llama-3.1-8B-d/artifacts/training_run.json; do
    python3 -c "
import json, sys
p = sys.argv[1]
d = json.load(open(p))
if 'write_sharegpt' in d:
    d['write_chatml_audit'] = d.pop('write_sharegpt')
    json.dump(d, open(p, 'w'), indent=2)
    print('updated', p)
" "$f"
done
```

---

## Step 5 — Rename audit JSONL artifacts

Check experiment `artifacts/` directories for `sharegpt-*.jsonl`:

```bash
find server/data/experiments -name "sharegpt-*.jsonl"
```

For each found, rename with `git mv`:
```bash
git mv <path>/sharegpt-train.jsonl <path>/chatml-audit-train.jsonl
git mv <path>/sharegpt-eval.jsonl  <path>/chatml-audit-eval.jsonl
```

---

## Step 6 — Final grep to confirm clean state

```bash
cd server
rg -l "sharegpt|\"conversations\"" data/
```

Must return zero results (only exception: any legacy archive directories explicitly excluded from tooling, e.g. `data/archive/`).

---

## How to verify

```bash
# No sharegpt filenames remain
find server/data -name "*sharegpt*"   # expected: empty

# No conversations fields remain in dataset JSONL
rg '"conversations"' server/data/datasets/  # expected: empty

# Manifest is v7
python -c "import json; m=json.load(open('server/data/datasets/openai-4o/sft/export_manifest.json')); assert m['schema_version']==7; print('ok')"
```
