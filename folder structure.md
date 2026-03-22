support-bot-training/
├── README.md
├── DATA_FORMAT.md                  ← EXACT import spec you asked for (below)
├── requirements.txt
├── data/
│   ├── train.jsonl                 ← your 10k tickets in the exact format
│   ├── replay_buffer.jsonl         ← auto-generated 20% sample
│   ├── test_set_100.jsonl          ← held-out tickets (never train on these)
│   └── raw_zendesk_export/         ← (optional – where you'll drop JSON exports later)
├── experiments/
│   ├── llama3.1-8b-run1/
│   ├── llama3.1-8b-run2/
│   ├── mistral-nemo-12b-run1/
│   ├── qwen2.5-14b-run1/
│   └── gemma2-9b-run1/             ← your 5 experiments go here
├── models/                         ← final GGUF files live here
├── scripts/
│   ├── train.py                    ← unified initial + continued training
│   ├── continue_train.py           ← monthly incremental retrain
│   ├── generate_batch.py           ← run test_set on all 5 models
│   └── judge.py                    ← LLM-as-judge comparison + CSV scores
├── backend/                        ← your FastAPI (from earlier)
│   └── app.py
└── config/
    └── base_config.yaml            ← hyperparameters for all runs