# `data/experiments`

Output root for **stage 3 (answer selection)**: which Zendesk agent comment to treat as the gold reply per ticket. The pipeline is `training/data select-answers` (see root `README.md` and `docs/features/zendesk.md`). Column semantics for `answers.jsonl`: [docs/training/DATA_FORMAT.md](../../../docs/training/DATA_FORMAT.md). The active YAML config is usually `config/answer_selection.yaml`; its `output_dir` points here.

## Subfolders (experiments)

Each **immediate child directory** is one **named experiment**. The folder name equals the `experiment` field in the answer-selection config (`data/experiments/{experiment}/`). Use a new name when you change model, prompt, or other settings you want to compare or keep isolated.

Example: `baseline-qwen35/` is one experiment’s artifacts.

You can **resume** a run: the tool reuses the existing folder and appends to `answers.jsonl` (and updates the summary). Tickets listed in `parse_failures.jsonl` are skipped on later runs unless you edit that file.

## Layout inside `{experiment}/`

| File | Purpose |
|------|---------|
| `answer_selection.yaml` (or `<cfg-basename>.yaml`) | Frozen copy of the answer-selection config seeded from `config/answer_selection.yaml` (or whatever `--config` was passed). The `system_prompt_file` and `user_prompt_file` keys are rewritten to bare basenames so the folder is self-contained. |
| `select_answer_system.txt` / `select_answer_user.txt` (or source basenames) | Frozen copies of the system and user prompt templates. Basenames match the source files in `config/prompts/`. |
| `answers.jsonl` | One JSON object per line: `answered` (bool), `comment_id` / `comment_idx`, `ticket_summary`, `comments_summary`, `llm_response`, confidence, `source` (`llm` on success), model id, reasoning, timestamps, etc. Append-only across resumed runs. Rows with `parse_failed: true` / `source: llm_parse_fail` record a failed validation attempt (including raw `llm_response`; summaries null) and **do not** count as mapped until a later successful row for the same `ticket_id` overwrites them. |
| `parse_failures.jsonl` | Tickets where the model output could not be parsed or validated against the JSON schema. Each line includes `ticket_id`, `reason`, full `prompt`, and raw `llm_response` for debugging. |
| `experiment_summary.md` | Human-readable stats for the **last** invocation (counts, confidence breakdown, prompt text snapshot). |

### `sft/` (stage 5 — export-sft)

| Path | Purpose |
|------|---------|
| `sft/train.jsonl`, `val.jsonl`, `test.jsonl` | `messages`-format JSONL for LoRA SFT and eval. |
| `sft/export_manifest.json` | Metadata for the export run. |

### `artifacts/` (stages 6–8 and eval)

All training exports and batch eval outputs for this experiment live here (not under a separate `server/experiments/` tree).

| Path | Purpose |
|------|---------|
| `artifacts/adapter/`, `artifacts/checkpoints/` | LoRA weights and HF trainer checkpoints from `./6-train-sft.zsh`. |
| `artifacts/training_run.json`, `artifacts/training.html` | Run manifest and HTML report. |
| `artifacts/gguf/` | `*.gguf` from `./7-export-gguf.zsh` when the runtime emits GGUF files. |
| `artifacts/hf-sharded/` | Hugging Face–sharded weights when stage 7 produced no `.gguf` (directory is renamed automatically by `export-gguf`). |
| `artifacts/merged-hf/` | Full merged HF model from `./8-export-merged.zsh`. |
| `artifacts/ollama/` | Optional `Modelfile` and Ollama-oriented snippets (references your real GGUF path). |
| `artifacts/generations/` | Per-model JSON from `python -m training.train generate-batch` (default output when `--test` is `.../sft/test.jsonl`). |
| `artifacts/eval_results.jsonl` | LLM-as-judge output from `judge --experiment-dir data/experiments/<this>`. |

### Stage 9 — local chat (`./9-chat.zsh`)

From `server/`, `./9-chat.zsh <experiment>` starts an interactive session using `artifacts/merged-hf/`, `artifacts/hf-sharded/`, or `artifacts/gguf/*.gguf` (see [`9-chat.zsh`](../9-chat.zsh)). Equivalent: `python -m training.train chat --experiment <experiment>`.
