# Multi-turn (full thread) — generic row

Definitive description of the **multi-turn** approach: chat-thread training using the generic Stage-5 row (when **`messages`** are built at train time instead of read from exported **`chatml.jsonl`**): **`ticket.description`** is the opening message, **`prior_comments`** lists follow-on comments only, with one chat turn per `prior_comments` entry.

The other supported approach is **summarize** (ticket summary + comments summary as user turns); see [summarize-generic-row.md](summarize-generic-row.md).

See also: [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md](DATA_FORMAT.md).

## What multi-turn means

**Multi-turn** trains the model to produce the **gold reply** at `comment_idx` using:

- **System** — same `system_prompt` as other runs (from export config).
- **First user turn** — ticket header only: subject, `Tags: (none)`, optional **`Initial message:`** from `ticket.description` (opening text; no flattened “Thread so far” blob).
- **Subsequent turns** — each entry in `prior_comments` in order: **Customer** → `user`, **Agent** → `assistant`; **content** is the comment **body only** (stripped). Public/private and speaker are not repeated in the text — the chat `role` field encodes user vs assistant.
- **Final assistant** — `assistant_target` (gold agent body or `y_none` when `answered == false`).

Generic Stage-5 JSONL is **unchanged**; materialization happens in Stage 6 via `build_messages_from_generic_row(..., approach="multi-turn")` in `server/training/prompts/ticket_user_prompt.py`.

## Training step (Stage 6)

- `training_config.yaml` sets `approach: multi-turn`.
- `./6-train-sft.zsh` passes `--approach multi-turn` to `python -m training.train sft`.

## Audit JSONL (post `max_seq` filter)

For **multi-turn** and **summarize**, Stage 6 **by default** writes `chatml-audit-train.jsonl` and `chatml-audit-eval.jsonl` under the run `--output` directory (same folder as the adapter). Each line is JSON with `approach`, `ticket_id`, `comment_idx`, `answered`, `messages`, and `ticket_prompt` — the same rows the trainer sees after length filtering. Opt out with `--no-write-chatml-audit` or `write_chatml_audit: false` in `training_config.yaml`.

## Inference parity

Build the **same** multi-turn prefix as training (system + header user + per-comment turns), then generate the next assistant reply with `add_generation_prompt=True`. Stage 9 (`chat`) accepts JSON with `ticket` and `prior_comments` for multi-turn (see `chat_local.py`).

## Example experiment

Use any processed dataset with stage 5 export; set `approach: multi-turn` in `training_config.yaml`.
