# `data/experiments`

Output root for **stage 3 (answer selection)**: which Zendesk agent comment to treat as the gold reply per ticket. The pipeline is `training/data select-answers` (see root `README.md` and `docs/features/zendesk.md`). The active YAML config is usually `config/answer_selection.yaml`; its `output_dir` points here.

## Subfolders (experiments)

Each **immediate child directory** is one **named experiment**. The folder name equals the `experiment` field in the answer-selection config (`data/experiments/{experiment}/`). Use a new name when you change model, prompt, or other settings you want to compare or keep isolated.

Example: `baseline-llama3/` is one experiment’s artifacts.

You can **resume** a run: the tool reuses the existing folder and appends to `answers.jsonl` (and updates the summary). Tickets listed in `parse_failures.jsonl` are skipped on later runs unless you edit that file.

## Layout inside `{experiment}/`

| File | Purpose |
|------|---------|
| `config.yaml` | Frozen copy of the answer-selection config used for this folder (so results stay reproducible even if the repo default config changes). |
| `prompt.txt` | Frozen copy of the prompt template referenced by that config. |
| `answers.jsonl` | One JSON object per line: selected `comment_id`, confidence, `source` (`llm` or `auto` for a single agent reply), model id, reasoning, timestamps, etc. Append-only across resumed runs. |
| `parse_failures.jsonl` | Tickets where the model output could not be parsed into the required `BEST:` / `CONFIDENCE:` / `REASON:` shape. Each line includes `ticket_id`, `reason`, full `prompt`, and raw `llm_response` for debugging. |
| `experiment_summary.md` | Human-readable stats for the **last** invocation (counts, confidence breakdown, prompt text snapshot). |

No other standard files are required; the directory may grow only these five types for a typical experiment.
