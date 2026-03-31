# `data/experiments`

Output root for **stage 6+ training runs** (LoRA SFT and exports).

Stage 3 answer selection + stage 5 export operate on `server/data/datasets/<dataset_id>/`.
Each training run is configured via `training_config.yaml` inside this experiment directory.

## Subfolders (experiments)

Each **immediate child directory** is one **named experiment** (training run).
The folder name equals the `experiment` argument you pass to stage 6/9 tooling (`data/experiments/{experiment}/`).

## Layout inside `{experiment}/`

| File | Purpose |
|------|---------|
| `training_config.yaml` | Training config for this run: points at the prepared dataset (processed `.../sft/*.jsonl`), base model id, required `approach: multi-turn|summarize` (legacy **`C`**/**`D`** accepted as aliases), and optional training knobs including `enable_thinking: true|false` for models/endpoints whose chat templates support thinking mode. Optional **`chat_system_message_extra`** (string) is appended to the **stage 9** HF chat system message only (after the exported training system prompt, separated by a blank line); it does not change SFT rows or export manifest. Optional **`openai_finetune`** block (`model`, `suffix`, `n_epochs`, `validation_file`) configures [OpenAI API supervised fine-tuning](https://developers.openai.com/api/docs/guides/supervised-fine-tuning) via `python -m training.train openai-finetune` or `./6-openai-finetune.zsh`. OpenAI rejects examples where the **whole** `messages` thread does not fit in training context (~65536 tokens); the uploader skips rows over **`--max-example-tokens`** (default 62000, tiktoken). |
| `artifacts/` | Stage 6–8 and eval outputs: LoRA adapter, checkpoints, `training_run.json` (must include `base_load_mode`: `4bit` or `non_quantized` for tools that reload the adapter), optional `gguf/` or `hf-sharded/`, merged HF model, `generations/`, `eval_results.jsonl`, optional `openai_finetune/last_job.json` (OpenAI fine-tune job + file ids), etc. **If** `training_run.json` predates `base_load_mode`, delete `artifacts/` for that experiment and re-run `./6-train-sft.zsh` (do not hand-edit unless you rename fields consistently). |

### Stage 9 — local chat (`./9-chat.zsh`)

Chat reads `approach`, `enable_thinking`, and optional `chat_system_message_extra` from experiment `training_config.yaml` and system prompt provenance from the processed dataset’s `sft/export_manifest.json` (written by stage 5). Local tokenizer-backed chat decides how to pass `enable_thinking` internally; when it is false, decoded assistant replies strip well-formed Qwen-style `<think>`…`</think>` blocks for display. OpenAI-compatible endpoint transport belongs in endpoint/request code instead of experiment YAML.
Then it loads `artifacts/merged-hf/`, `artifacts/hf-sharded/`, or `artifacts/gguf/*.gguf` to run the interactive model.

