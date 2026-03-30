# Approach C — Multi-turn full thread

Definitive description of **Approach C** in this repo: ShareGPT-style **multi-turn** training using the same generic row as Approach A (**`ticket.description`** = opening, **`prior_comments`** = follow-on comments only), with one chat turn per `prior_comments` entry.

See also: [historical-approach-a-full-thread.md](historical-approach-a-full-thread.md), [summarize-generic-row.md](summarize-generic-row.md), [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md](DATA_FORMAT.md).

## What Approach C means

**Approach C** trains the model to produce the **gold reply** at `comment_idx` using:

- **System** — same `system_prompt` as other approaches (from export config).
- **First user turn** — ticket header only: subject, `Tags: (none)`, optional **`Initial message:`** from `ticket.description` (opening text; no flattened “Thread so far” blob).
- **Subsequent turns** — each entry in `prior_comments` in order: **Customer** → `user`, **Agent** → `assistant`; **content** is the comment **body only** (stripped). Public/private and speaker are not repeated in the text — the chat `role` field encodes user vs assistant.
- **Final assistant** — `assistant_target` (gold agent body or `y_none` when `answered == false`).

Generic Stage-5 JSONL is **unchanged**; materialization happens in Stage 6 via `build_messages_from_generic_row(..., approach="C")` in `server/training/prompts/ticket_user_prompt.py`.

## Training step (Stage 6)

- `training_config.yaml` sets `approach: C`.
- `./6-train-sft.zsh` passes `--approach C` to `python -m training.train sft`.

## Audit JSONL (post `max_seq` filter)

For approach **C** (and **D**), Stage 6 **by default** writes `sharegpt-train.jsonl` and `sharegpt-eval.jsonl` under the run `--output` directory (same folder as the adapter). Each line is JSON with `approach`, `ticket_id`, `comment_idx`, `answered`, `messages`, and `ticket_prompt` — the same rows the trainer sees after length filtering. Opt out with `--no-write-sharegpt` or `write_sharegpt: false` in `training_config.yaml`. Approaches **A** / **B** omit these files unless you pass `--write-sharegpt` or `write_sharegpt: true`.

## Inference parity

Build the **same** multi-turn prefix as training (system + header user + per-comment turns), then generate the next assistant reply with `add_generation_prompt=True`. Stage 9 (`chat`) accepts JSON with `ticket` and `prior_comments` for Approach C (see `chat_local.py`).

## Example experiment

Use any processed dataset with stage 5 export; set `approach: C` in `training_config.yaml`.
