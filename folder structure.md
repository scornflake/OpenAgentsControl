support-trainer/
├── README.md
├── folder structure.md             ← this file
├── .gitignore
├── .envrc                          ← optional direnv (repo root)
├── .cursor/                        ← Cursor IDE: plans, rules
│   ├── plans/
│   └── rules/
├── docs/
│   ├── initial_review.md
│   ├── server_impl.md
│   ├── features/
│   │   └── zendesk.md
│   └── training/
│       ├── DATA_FORMAT.md          ← tickets.ndjson, answers.jsonl, SFT messages JSONL
│       ├── confidence_refactor.md
│       ├── terms.md
│       ├── training_function.md
│       ├── ticket_answering_methodology.md
│       └── plans/
│           └── extract_attachments_info.md
├── server/                         ← all Python / backend work
│   ├── .env, .env.example          ← secrets (gitignored), template
│   ├── .envrc, .envrc.example      ← optional direnv
│   ├── .venv/                      ← Python virtual environment
│   ├── requirements.txt
│   ├── setup-venv.cmd / .zsh       ← create venv + install deps
│   ├── activate-venv.cmd / .ps1 / .zsh
│   ├── cli.cmd / cli.zsh           ← shared CLI entry (see scripts)
│   ├── 1-extract-next.cmd          ← stage 1: one sample ticket
│   ├── 1-extract-n.cmd             ← stage 1: pull N tickets
│   ├── 1-extract.zsh               ← stage 1 (zsh variant)
│   ├── 2-zendesk-to-ndjson.cmd     ← stage 2: raw → NDJSON
│   ├── 2-zendesk-to-ndjson.zsh
│   ├── 3-split-datasets.cmd        ← stage 3 (Windows): train/val/test splits
│   ├── 3-grade-experiment-answers.zsh     ← stage 3 (zsh): full answer selection
│   ├── 4-grade-experiment-answers.cmd     ← stage 4 (Windows): full answer selection
│   ├── 4-grade-experiment-answers-few.cmd ← stage 4 (Windows): sample run (--limit)
│   ├── 4-visualize.cmd             ← optional HTML report (after experiments)
│   ├── 4-visualize.zsh
│   ├── 5-export-sft.zsh            ← stage 5: messages JSONL under experiment/sft/
│   ├── 6-train-sft.zsh             ← stage 6: LoRA SFT → data/experiments/<exp>/artifacts/
│   ├── 7-export-gguf.zsh         ← stage 7: GGUF or hf-sharded under artifacts/
│   ├── 8-export-merged.zsh       ← stage 8: merged HF model → artifacts/merged-hf/
│   ├── 9-chat.zsh                ← stage 9: local / WSL2 chat (HF or llama-cli + GGUF)
│   ├── config/
│   │   ├── answer_selection.yaml
│   │   ├── zendesk_author_ids.yaml
│   │   ├── zendesk_body_strip.yaml
│   │   ├── zendesk_export_fields.yaml
│   │   └── prompts/
│   │       ├── REFERENCE.md
│   │       ├── select_answer_system.txt
│   │       └── select_answer_user.txt
│   ├── data/
│   │   ├── raw_zendesk/            ← per-ticket JSON exports (gitignored)
│   │   ├── processed/              ← tickets.ndjson, splits (gitignored)
│   │   └── experiments/            ← per experiment: answers.jsonl, sft/, artifacts/
│   │       ├── README.md
│   │       ├── baseline-openai/
│   │       ├── baseline-qwen35-s/
│   │       └── baseline-llama3/
│   ├── models/                     ← optional local weights (gitignored except .gitkeep)
│   └── training/                   ← Python package
│       ├── __init__.py
│       ├── train/                  ← `python -m training.train` (sft, …, export-merged-hf, chat)
│       │   ├── sft.py
│       │   ├── generate_batch.py
│       │   ├── judge.py
│       │   ├── export_gguf.py
│       │   ├── export_merged_hf.py
│       │   ├── chat_local.py
│       │   └── __main__.py
│       ├── tests/
│       │   ├── test_body_strip.py
│       │   └── test_select_answers.py
│       ├── data/                   ← answer selection, splits, visualization
│       │   ├── providers/          ← LLM provider backends (OpenAI-compat, Anthropic, …)
│       │   ├── cli.py
│       │   ├── select_answers.py
│       │   ├── select_answer_schema.py
│       │   ├── split_ndjson.py     ← assign_split() for export-sft (hash split)
│       │   ├── export_sft.py
│       │   ├── date_window.py
│       │   └── visualize_experiment.py
│       └── zendesk/                ← Zendesk API pull, NDJSON, body strip, spam, …
│           ├── pull.py
│           ├── to_ndjson.py
│           ├── body_strip.py
│           └── …
