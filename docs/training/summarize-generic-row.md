# Summarize — generic-row layout (summary-conditioned)

Definitive description of the **`summarize`** approach for generic (non–embedded-`messages`) rows: **multi-turn** chat formatting with the same **facts** as the historical “summary blob” write-up (subject, tags, `ticket_summary`), split across two **user** turns before the gold assistant reply.

See also: [historical-approach-b-summary.md](historical-approach-b-summary.md), [multi-turn-generic-row.md](multi-turn-generic-row.md), [sft_data_flow_and_prompt_contracts.md](sft_data_flow_and_prompt_contracts.md), [DATA_FORMAT.md](DATA_FORMAT.md).

## Message layout

**`summarize`** trains the model with:

- **System** — same `system_prompt` as other approaches.
- **First user turn** — `Subject: …` and `Tags: (none)`.
- **Second user turn** — `Problem summary:` + `ticket_summary` from labels.
- **Assistant** — `assistant_target` (gold or `y_none`).

This preserves the same string content as Approach B’s single user blob, but as **two consecutive user messages** for templates that benefit from explicit turn boundaries.

## Training step (Stage 6)

- `training_config.yaml` sets **`approach: summarize`**.
- `./6-train-sft.zsh` passes that value through as **`--approach`** to `python -m training.train sft`.

## Audit JSONL (post `max_seq` filter)

Same as [multi-turn-generic-row.md § Audit JSONL](multi-turn-generic-row.md#audit-jsonl-post-max_seq-filter): for **`summarize`**, audit files are written **by default** under `--output` (`chatml-audit-train.jsonl`, `chatml-audit-eval.jsonl` when validation is used). Use `--no-write-chatml-audit` or `write_chatml_audit: false` to skip.

## Inference parity

Match training: two user turns (subject/tags, then problem summary), then generation. Stage 9 web/CLI use **`--subject`** and problem summary text while building the same **`summarize`** message layout as training.

## Example experiment

Use a dataset whose audit sidecar (**`stage_2_audit.jsonl`**, or on-disk legacy renamed from **`answers.jsonl`**) has reliable `ticket_summary`; set **`approach: summarize`** in `training_config.yaml`.
