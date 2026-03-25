# Initial review — TODO checklist

Work through these in order where dependencies apply. Check items off as you complete them.

## TODO

### 1. Zendesk data pipeline (extraction + splits)

Full detail, file layout, incremental sync, and sub-checklists: **[docs/features/zendesk.md](features/zendesk.md)**.

- [x] **1a — Extraction to local** — complete the [Extraction to local (1a)](features/zendesk.md#extraction-to-local-1a) checklist in the Zendesk doc.
- [x] **1b — Filtering down to subset** — complete the [Separating into datasets (1b)](features/zendesk.md#separating-into-datasets-1b) checklist in the Zendesk doc.
- [x] **1c — Answer selection (stage 3)** — LLM-assisted identification of the best agent answer per ticket. Config: `config/answer_selection.yaml`, prompts: `config/prompts/select_answer_system.txt` and `config/prompts/select_answer_user.txt`, output: `data/processed/{dataset_id}/`. Run: `python -m training.data select-answers` (from `server/`).
- [x] **1d — Extraction of datasets** — taking the answer mappings from stage 3 and producing training, test and validation **`messages`** JSONL via `export-sft` (hash or temporal split; no separate stage-3 NDJSON split required)

---

### 2. Training and experiment setup

- [ ] Pin Python and document CUDA/WSL2 for SFT (see `server/requirements.txt` and [`server/training/train/sft.py`](../server/training/train/sft.py)).
- [ ] Add `config/base_config.yaml` (or equivalent) for shared hyperparameters and paths if you want one place to edit runs.
- [ ] Run initial SFT with `python -m training.train sft --data data/processed/<dataset_id>/sft/train.jsonl ...`; store adapters under `data/experiments/<train_name>/artifacts/adapter/`.
- [ ] Validate `python -m training.train continue-sft` (alias for `sft` with `--prev-adapter`) against Unsloth's recommended "resume LoRA / incremental data" flow; confirm checkpoint vs adapter semantics.

---

### 3. Evaluation

- [ ] Run batch generation: `python -m training.train generate-batch --test data/processed/<dataset_id>/sft/test.jsonl --model ...` (API key / base URL).
- [ ] Run generations on the held-out test set; inspect failure modes.
- [ ] Run `python -m training.train judge --judge-model ...` (OpenAI-compatible API); optionally `--parse-scores`.
- [ ] Track results per training experiment (e.g. under `data/experiments/<train_name>/artifacts/generations/` and `artifacts/eval_results.jsonl`).

---

### 4. Inference and product

- [ ] Define merge/export pipeline from LoRA adapter to deployment format (GGUF, HF, etc.).
- [ ] Add or wire `server/` API (e.g. FastAPI) so prompts match the SFT template documented in [docs/training/DATA_FORMAT.md](training/DATA_FORMAT.md) at inference time.
- [ ] If adding RAG later: ingestion, chunking, retrieval, and eval that includes retrieval — only after baseline full-context SFT is stable.

---

### 5. Repo hygiene

- [ ] Keep [docs/training/DATA_FORMAT.md](training/DATA_FORMAT.md) as the single source of truth for on-disk schemas and the derived `messages` contract; update if the live prompt changes.
- [ ] Add `README.md` usage examples and data layout (see root `README.md`).
- [ ] Ignore secrets, large exports, and checkpoints in `.gitignore` as appropriate.
