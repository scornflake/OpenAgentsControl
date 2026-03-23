# Initial review — TODO checklist

Work through these in order where dependencies apply. Check items off as you complete them.

## TODO

### 1. Zendesk data pipeline (extraction + splits)

Full detail, file layout, incremental sync, and sub-checklists: **[docs/features/zendesk.md](features/zendesk.md)**.

- [x] **1a — Extraction to local** — complete the [Extraction to local (1a)](features/zendesk.md#extraction-to-local-1a) checklist in the Zendesk doc.
- [x] **1b — Filtering down to subset** — complete the [Separating into datasets (1b)](features/zendesk.md#separating-into-datasets-1b) checklist in the Zendesk doc.
- [x] **1c — Answer selection (stage 4)** — LLM-assisted identification of the best agent answer per ticket. Config: `config/answer_selection.yaml`, prompts: `config/prompts/select_answer_system.txt` and `config/prompts/select_answer_user.txt`, output: `data/experiments/{experiment}/`. Run: `python -m training.data select-answers` (from `server/`).
- [x] **1d — Extraction of datasets** — taking the answer mappings from stage 4 plus splits from stage 3 and producing training, test and validation datasets in messages JSONL format

---

### 2. Training and experiment setup

- [ ] Pin Python and document OS-specific Unsloth vs MLX (see `server/requirements.txt` and comments in `training/train.py`).
- [ ] Add `config/base_config.yaml` (or equivalent) for shared hyperparameters and paths if you want one place to edit runs.
- [ ] Run initial SFT with `training/train.py`; store adapters under `experiments/<run>/adapter`.
- [ ] Validate `training/continue_train.py` against Unsloth's recommended "resume LoRA / incremental data" flow; confirm checkpoint vs adapter semantics.

---

### 3. Evaluation

- [ ] Run batch generation against your eval JSONL (`training/generate_batch.py` with an API key / base URL).
- [ ] Run generations on the held-out test set; inspect failure modes.
- [ ] Run `training/judge.py` with a judge model id (OpenAI-compatible API); optionally parse scores from raw judgments or standardize output format.
- [ ] Track results per experiment (e.g. under `experiments/generations/` and a single eval summary file).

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
