# Approach A — Full-thread user prompt

Definitive description of **Approach A** in this repo: what it is for, what data it uses, how training builds prompts, and what you must match at inference.

See also: [Approach B.md](Approach%20B.md), [Approach C.md](Approach%20C.md), [Approach D.md](Approach%20D.md), [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md](DATA_FORMAT.md).

## What Approach A means

**Approach A** trains the model to write the **next public agent reply** given:

- Ticket metadata (at minimum **subject** and an **opening message** in `ticket.description`), and  
- A **serialized thread** of **subsequent** comments only — `comments[1]` … `comments[comment_idx-1]` in `prior_comments` (the first thread comment is **not** repeated here; it is only in `ticket.description` when `comment_idx >= 1`).

The gold agent message at `comments[comment_idx]` appears **only** in the **assistant** training target, never in the user prompt (no leakage). The task (“produce the next public agent reply”) is implied by SFT: the model learns to predict the assistant turn from the user turn plus system prompt.

## Inputs (data pipeline)

1. **`tickets.ndjson`** — Zendesk tickets with `ticket` + chronological `comments[]` (see [DATA_FORMAT.md](DATA_FORMAT.md)).
2. **`data/processed/<dataset_id>/answers.jsonl`** — One label row per ticket (subset): `ticket_id`, `comment_idx`, `answered`, `ticket_summary`, etc. For Approach A, the **user** prompt is built from **`ticket.description`** (opening) + **`prior_comments`** (follow-on thread) as projected by Stage 5; `ticket_summary` is stored on the row but **not** used in the Approach A user string.
3. **Stage 5** — `./5-export-sft.zsh <dataset-dir>` runs `export-sft`, which joins NDJSON + `answers.jsonl`, applies body strip / filters, assigns train/val/test, and writes **generic** JSONL under `<dataset_dir>/sft/`. Export is **approach-neutral** (same file can be trained as A or B).
4. **Shared config** — System prompt from `config/sft_export.yaml` (`system_prompt_file`, default `config/prompts/sft_system.txt`), abstention text `y_none` when `answered == false`, body-strip settings, etc.

## How the user message is built (ground truth: code)

Implementation: `format_approach_a` / `format_approach_a_from_prior_comments` in `server/training/prompts/ticket_user_prompt.py`.

- **Subject** line from the ticket.
- **Tags** line is currently the literal **`Tags: (none)`** (not a live tag list from Zendesk).
- If **`ticket.description`** is non-empty on the generic row, it is included as **`Initial message:`** … (Stage 5 sets this from **`comments[0]`** when `comment_idx >= 1`, else from Zendesk description when `comment_idx == 0`).
- **`Thread so far:`** then one block per **`prior_comments`** entry, labeled `[Customer|Agent, public|private] <body>` (bodies normalized per export config).

## Training step (Stage 6)

- The experiment directory has `training_config.yaml` with `approach: A`, `dataset_dir`, `base_model`, and hyperparameters (`max_seq`, `batch`, …).
- `./6-train-sft.zsh <exp-dir>` passes `--approach A` to `python -m training.train sft`.
- `sft.py` loads **generic** JSONL, maps each row to `messages` = [system, user, assistant] via `build_messages_from_generic_row(..., approach="A")`, then chat-templates for training (see [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md)).

Rows longer than `max_seq` (tokenized, after templating) are **dropped** from train/eval, not truncated.

## Assistant target

- If `answered == true`: normalized/stripped body of `comments[comment_idx]`.
- If `answered == false`: the configured **`y_none`** string (canonical abstention).

## Expected outputs

- **Primary:** LoRA **adapter** weights and tokenizer under `<experiment-dir>/artifacts/` (e.g. `adapter/`, `checkpoints/`, `training_run.json`, HTML report from `training_report_html`). Merged HF weights / GGUF are **separate** export steps.

## Inference parity

To avoid train/serve skew, at run time build the **same** user string shape: system prompt from the same source as export, then Approach A formatting for subject, **opening message** (`ticket.description`), and **prior thread** (`prior_comments` only — no duplicate of the opening comment). Use **`add_generation_prompt=True`** when generating (no gold assistant in the prompt).

**Project CLI:** `python -m training.train chat` reads **`approach`** from `training_config.yaml` (not `export_manifest.json`) and uses `sft/export_manifest.json` for system-prompt provenance.

## Example experiment in this repo

`server/data/experiments/qwen35-a/training_config.yaml` — `approach: A` with `dataset_dir: data/processed/openai-54mini`. The dataset name does **not** define the approach; **`approach: A` in `training_config.yaml`** does.
