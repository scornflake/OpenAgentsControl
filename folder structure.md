support-trainer/
├── README.md
├── DATA_FORMAT.md                  ← EXACT import spec for JSONL shape
├── .gitignore
├── docs/
│   ├── initial_review.md
│   └── features/
│       └── zendesk.md
├── server/                         ← all Python / backend work
│   ├── .env, .env.example          ← secrets (gitignored), template
│   ├── .envrc.example              ← optional direnv
│   ├── .venv/                      ← Python virtual environment
│   ├── requirements.txt
│   ├── setup-venv.cmd / .zsh       ← create venv + install deps
│   ├── activate-venv.cmd / .ps1 / .zsh
│   ├── 1-extract-next.cmd          ← stage 1: one sample ticket
│   ├── 1-extract-n.cmd             ← stage 1: pull N tickets
│   ├── 2-zendesk-to-ndjson.cmd     ← stage 2: raw → NDJSON
│   ├── 3-split-datasets.cmd        ← stage 3: train/val/test splits
│   ├── 4-grade-experiment-answers.cmd     ← stage 4: full answer selection
│   ├── 4-grade-experiment-answers-few.cmd ← stage 4: sample run (--limit)
│   ├── 4-visualize.cmd             ← optional HTML report (after experiments)
│   ├── download-model.cmd          ← download GGUF from Hugging Face
│   ├── config/
│   │   ├── answer_selection.yaml
│   │   ├── zendesk_author_ids.yaml
│   │   ├── zendesk_export_fields.yaml
│   │   └── prompts/
│   │       └── select_answer.txt
│   ├── data/
│   │   ├── raw_zendesk/            ← per-ticket JSON exports (gitignored)
│   │   ├── processed/              ← tickets.ndjson, splits (gitignored)
│   │   └── experiments/            ← stage 4 experiments (answers.jsonl etc.)
│   ├── models/                     ← GGUF weights (gitignored except .gitkeep)
│   └── training/                   ← Python package (renamed from scripts/)
│       ├── __init__.py
│       ├── train.py                ← initial LoRA SFT
│       ├── continue_train.py       ← continued training
│       ├── generate_batch.py       ← batch inference on test set
│       ├── judge.py                ← LLM-as-judge comparison
│       ├── download_hf_gguf.py     ← download GGUF from HF
│       ├── data/                   ← answer selection + dataset splits
│       │   ├── providers/          ← LLM provider backends
│       │   └── ...
│       └── zendesk/                ← Zendesk API pull + to-ndjson
│           └── ...
└── web/                            ← (future) Next.js frontend
