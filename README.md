# support-trainer

Fine-tune chat models on support-ticket conversations (Unsloth / TRL), then evaluate generations with llama.cpp and an optional LLM-as-judge.

## Layout

| Path | Purpose |
|------|---------|
| `DATA_FORMAT.md` | Required JSONL shape for `train.jsonl`, test files, etc. |
| `docs/initial_review.md` | Checklist for data, training, eval, and follow-ups |
| `docs/features/zendesk.md` | Zendesk extraction, incremental sync, dataset splits |
| `server/training/train.py` | Initial LoRA SFT |
| `server/training/continue_train.py` | Continued training from a previous adapter + new (and optional replay) data |
| `server/training/generate_batch.py` | Batch replies from GGUF models on a test JSONL |
| `server/training/judge.py` | Compare model output vs gold with a judge GGUF |
| `server/training/download_hf_gguf.py` | Download `.gguf` from a Hugging Face model URL into `server/models/<name>/` |
| `server/download-model.cmd` | Windows: run `download_hf_gguf.py` with `.venv` if present; forwards args |
| `server/training/zendesk/` | Zendesk ingest: `pull` (API), `to-ndjson` (stage 2, local only) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/training/data/` | Dataset splits (`split`, stage 3) and answer selection (`select-answers`, stage 4) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/config/answer_selection.yaml` | Stage 4 config: LLM provider, experiment name, paths |
| `server/config/prompts/select_answer.txt` | Default prompt template for answer selection (editable) |
| `server/setup-venv.cmd` / `server/setup-venv.zsh` | Create `.venv` and install [server/requirements.txt](server/requirements.txt) (not numbered — not part of the extract pipeline) |
| `server/activate-venv.cmd` / `server/activate-venv.ps1` / `server/activate-venv.zsh` | Activate the project venv in the **current** shell (see Setup) |
| `server/1-extract-next.cmd` | Windows: one sample ticket (`pull --next-one`); uses `.venv` Python if present |
| `server/1-extract-n.cmd` | Windows: `1-extract-n.cmd N` runs `pull --limit N` with a progress bar |
| `server/2-zendesk-to-ndjson.cmd` | Windows: stage 2 — `raw_zendesk` → `data/processed/tickets.ndjson`; uses `.venv` if present |
| `server/3-split-datasets.cmd` | Windows: stage 3 — `tickets.ndjson` → train/val/test NDJSON (editable defaults in script); uses `.venv` if present |
| `server/4-grade-experiment-answers.cmd` | Windows: stage 4 — full answer-selection run (`python -m training.data select-answers`); forwards args |
| `server/4-grade-experiment-answers-few.cmd` | Windows: stage 4 sample run — `--limit` (default 5, override with `FEW_LIMIT`); forwards args (e.g. `--dry-run`) |
| `server/4-visualize.cmd` | Windows: optional HTML report for an experiment (`report.html`); pass experiment dir (e.g. `data\experiments\baseline-llama3`); not grading — uses `visualize-experiment` |
| `server/requirements.txt` | Dependencies (`unsloth` on Linux/NVIDIA, `unsloth-mlx` on macOS, `httpx` for Zendesk) |

Expected data locations (create as needed, all under `server/`):

- `server/data/raw_zendesk/` — raw per-ticket JSON + `sync_state.json` (Zendesk pull; see feature doc)
- `server/data/processed/tickets.ndjson` — stage 2 output (all tickets, projected NDJSON)
- `server/data/processed/{train,val,test}.ndjson` — stage 3 splits
- `server/data/experiments/{experiment}/` — stage 4 answer-selection experiments (answers.jsonl, parse_failures.jsonl, snapshots, summary)
- `server/data/train.jsonl` — training examples (future: stage 1d output)
- `server/data/test_set_100.jsonl` — held-out eval set
- `server/data/replay_buffer.jsonl` — optional, for `continue_train.py`
- `server/models/<repo-name>/` — GGUF files for llama.cpp (gitignored except `server/models/.gitkeep`; use the download script below)

## Setup

All Python commands below run from the **`server/`** directory (where `.venv`, `requirements.txt`, and `config/` live).

Use **Python 3.9+** (required by training dependencies). On **macOS**, `setup-venv.zsh` prefers Miniconda **`/opt/miniconda3/bin/python3.12`** (then `3.11` … `3.9`) before **`python3`** (often still 3.8 in `base`), then another conda prefix if `CONDA_PREFIX` differs, then `python3.12` … `python3` on `PATH`. It recreates `.venv` with **`venv --clear`**. On **NVIDIA Linux**, use a Python version compatible with your PyTorch / CUDA stack, or follow Unsloth docs.

### One-time: create the virtual environment

Setup installs **[server/requirements.txt](server/requirements.txt)** (Unsloth, llama-cpp-python, Zendesk libraries, etc.).

**Windows (CMD or PowerShell):** from the `server/` directory

```bat
setup-venv.cmd
```

Before `pip install`, the script **fails fast** if the usual native build chain is missing: **`vswhere`**, a Visual Studio install with **VC++ build tools**, **`VsDevCmd.bat`**, and **`cmake`** on `PATH`. It then runs **`VsDevCmd.bat`** so MSVC and **nmake** are available (same problem as opening a normal terminal without the VS environment). Install [CMake](https://cmake.org/download/) and the **Desktop development with C++** workload (or equivalent) if anything is reported missing.

**macOS / Linux (zsh):** `chmod +x server/setup-venv.zsh` once, then from `server/`:

```bash
./setup-venv.zsh
```

This creates `.venv/` (replacing any existing one) and installs dependencies using the chosen interpreter (no activation required for this step). The script refuses to run if no **3.9+** Python is found or if the venv is not 3.9+.

### Every new terminal: activate

From the `server/` directory:

Activation updates `PATH` for **this shell only** so `python` and `pip` point at the project venv—you do not need to type `.venv\Scripts\python` each time.

| Shell | Command |
|-------|---------|
| **CMD** | `call activate-venv.cmd` |
| **PowerShell** | `. .\activate-venv.ps1` |
| **zsh** | `source ./activate-venv.zsh` |

`call` (CMD), dot-sourcing (PowerShell), and `source` (zsh) are required so the script runs in the **current** session; otherwise the venv would not stay active after the script exits.

### Environment and secrets

Copy [`server/.env.example`](server/.env.example) to `server/.env` and edit (Zendesk and other settings). `.env` is gitignored.

### Optional: direnv

Copy [`server/.envrc.example`](server/.envrc.example) to `server/.envrc`, then run `direnv allow` in the `server/` directory so the venv activates when you `cd` there ([direnv](https://direnv.net/) must be installed and hooked into your shell).

### Download a GGUF model (llama.cpp)

From the **`server/`** directory, with `huggingface_hub` installed (included in [server/requirements.txt](server/requirements.txt)). Paste a model page URL or pass `org/repo`:

```bash
python training/download_hf_gguf.py "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF"
```

Fetch one quant only:

```bash
python training/download_hf_gguf.py "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF" --include "*q5_k_m*.gguf"
```

The script checks that the repo lists at least one `.gguf` file, downloads into `models/<repo-name>/`, and prints a suggested path for `llama_cpp.model_path` in `config/answer_selection.yaml`. For gated models, set **`HF_TOKEN`** in `.env` (loaded automatically), export it in the shell, or run **`huggingface-cli login`**.

Optional **`--merge`**: if the repo uses split shards (`*-00001-of-*.gguf`) and `gguf-split` from [llama.cpp](https://github.com/ggml-org/llama.cpp) is on your `PATH`, merges to a single `-merged.gguf`. Otherwise you can point `model_path` at the **first shard**; llama-cpp-python loads sibling shards automatically.

**Windows:** `download-model.cmd` from the `server/` directory (same as the `python training/download_hf_gguf.py ...` lines above; forwards all arguments).

## Zendesk pull (stage 1)

From the **`server/`** directory, set `ZENDESK_SUBDOMAIN`, `ZENDESK_EMAIL`, and `ZENDESK_API_TOKEN` (e.g. in `.env`), then:

```bash
python -m training.zendesk pull
```

**Windows:** from the `server/` directory: `1-extract-next.cmd` (one ticket), or `1-extract-n.cmd 25` to pull 25 tickets with a progress bar. These use `.venv\Scripts\python.exe` automatically when `.venv` exists. Extra args work: `1-extract-n.cmd 10 --no-progress`.

Options and timestamps are documented in [docs/features/zendesk.md](docs/features/zendesk.md). Use `pull --dry-run` to verify incremental pages without writing files. Use `pull --next-one` for a single sample ticket file, or `pull --clear-all --yes` to wipe local state and ticket JSON (no API call).

## Zendesk raw → NDJSON (stage 2)

No Zendesk credentials required — reads whatever is already under `data/raw_zendesk/`. From the **`server/`** directory:

```bash
python -m training.zendesk to-ndjson
```

Default output: `data/processed/tickets.ndjson`. Override paths: `python -m training.zendesk to-ndjson --data-dir data/raw_zendesk --output data/processed/tickets.ndjson`. Projection rules live in `config/zendesk_export_fields.yaml` (override with `--fields-config`; use `--full` for an unpruned dump). Optional known agents: `config/zendesk_author_ids.yaml` and `--validate-agent-authors` (see [docs/features/zendesk.md](docs/features/zendesk.md)).

**Windows:** `2-zendesk-to-ndjson.cmd` from the `server/` directory (uses `.venv` when present). Extra args are forwarded, e.g. `2-zendesk-to-ndjson.cmd --output data/processed/my.ndjson`.

## Dataset splits (stage 3)

After `tickets.ndjson` exists, split into train / val / test NDJSON (defaults **0.85 / 0.10 / 0.05**, seed `support-trainer`; edit variables at the top of the script). From the `server/` directory:

```bash
python -m training.data split --input data/processed/tickets.ndjson --seed support-trainer --train-ratio 0.85 --val-ratio 0.10 --test-ratio 0.05
```

**Windows:** `3-split-datasets.cmd` from the `server/` directory (uses `.venv` when present). Append extra CLI args if needed, e.g. `3-split-datasets.cmd --help`.

## Answer selection (stage 4)

After `tickets.ndjson` exists, run stage 4 to identify the best agent reply per ticket. Two **LLM providers** are supported — configure which one via the `provider:` field in `config/answer_selection.yaml`:

| Provider | When to use |
|----------|-------------|
| `llama_cpp` (default) | Local GGUF inference with `llama-cpp-python`. Set `llama_cpp.model_path` to the `.gguf` file. Supports `n_gpu_layers`, `n_ctx`, and `verbose` settings. |
| `openai_compat` | Any server exposing an OpenAI-compatible `/v1/completions` endpoint (LM Studio, vLLM, Ollama, etc.). Set `openai_compat.base_url`, `api_key`, and `model`. No GPU check needed — the server manages hardware. |

Edit the config, then from the `server/` directory:

```bash
python -m training.data select-answers
```

Use `--dry-run` to see ticket counts without loading the LLM. Use `--config path/to/config.yaml` to override the default config. Use `--limit N` to process at most **N** unmapped tickets in this run (handy for manual testing). While processing, a **tqdm** progress bar shows position and running counts (`auto` / `llm` / `skip` / `fail`); use **`--no-progress`** to disable it (e.g. logs only).

When the run needs the LLM (multi-agent tickets), a **short smoke inference** runs right after load; if it fails, the command exits before processing any tickets. Use **`--skip-llm-probe`** only if you must bypass that check (e.g. debugging).

**GPU check (`llama_cpp` only):** if `n_gpu_layers` is non-zero (the default) and the installed `llama-cpp-python` build has no GPU offload, the command stops with a clear message. Pass **`--allow-cpu`** to override this check and run on CPU anyway (not recommended for speed).

**LM Studio example:** start LM Studio with a model loaded, then:

```yaml
# config/answer_selection.yaml
provider: openai_compat

openai_compat:
  base_url: http://localhost:1234/v1
  api_key: lm-studio
  model: qwen2.5-7b-instruct
```

**Windows:** from the `server/` directory, `4-grade-experiment-answers.cmd` runs a full pass (extra args forwarded). For a short test run, `4-grade-experiment-answers-few.cmd` adds `--limit 5` by default; set `FEW_LIMIT=10` before calling to change the cap, or use `4-grade-experiment-answers.cmd --limit 10`.

To **browse** selections in a static HTML report (joins `answers.jsonl` with ticket text from the NDJSON path in the experiment snapshot), run `4-visualize.cmd data\experiments\<name>` or `python -m training.data visualize-experiment --experiment-dir ...` (writes `report.html` in the experiment folder).

Each experiment creates a folder under `data/experiments/{experiment}/` containing:
- `config.yaml` / `prompt.txt` — frozen snapshots for reproducibility
- `answers.jsonl` — one entry per ticket with `comment_idx`, `confidence`, and `reasoning`
- `parse_failures.jsonl` — if the LLM output cannot be validated (no usable `BEST:` line, or index out of range), one JSON object per line: `ticket_id`, `reason`, `prompt`, `llm_response`, `created_at`. Those tickets are **not retried** on later runs; delete a line or the file to force a retry.
- `experiment_summary.md` — run stats including a confidence breakdown and the prompt used

Re-runs of the same experiment only process unmapped tickets (append-only). To try a different prompt or model, change `experiment:` in the config and re-run for a fresh experiment folder.

The default prompt template lives at `config/prompts/select_answer.txt`. Override per-experiment by either changing `prompt_file:` in the config before the first run, or by placing a `prompt.txt` directly in the experiment folder.

## Training (example)

From the `server/` directory:

```bash
python training/train.py --data data/train.jsonl --output experiments/my-run
```

Adapter weights are written to `experiments/my-run/adapter/`.

## Continued training (example)

From the `server/` directory:

```bash
python training/continue_train.py --prev-adapter experiments/run1/adapter --output experiments/run2 --new-data data/train.jsonl
```

## Evaluation (example)

Build or download GGUF checkpoints, then from the `server/` directory:

```bash
python training/generate_batch.py --models models/model-a.gguf models/model-b.gguf --test data/test_set_100.jsonl
python training/judge.py --judge-gguf models/judge.gguf --generations-dir experiments/generations
```

## Docs

- **Checklist:** [docs/initial_review.md](docs/initial_review.md)
- **Zendesk ingest & splits:** [docs/features/zendesk.md](docs/features/zendesk.md)
- **Message format:** [DATA_FORMAT.md](DATA_FORMAT.md)
