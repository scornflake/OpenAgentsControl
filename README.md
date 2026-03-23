# support-trainer

Fine-tune chat models on support-ticket conversations (Unsloth / TRL), then evaluate generations with llama.cpp and an optional LLM-as-judge.

## Layout

| Path | Purpose |
|------|---------|
| `DATA_FORMAT.md` | Required JSONL shape for `train.jsonl`, test files, etc. |
| `docs/initial_review.md` | Checklist for data, training, eval, and follow-ups |
| `docs/features/zendesk.md` | Zendesk extraction, incremental sync, dataset splits |
| `scripts/train.py` | Initial LoRA SFT |
| `scripts/continue_train.py` | Continued training from a previous adapter + new (and optional replay) data |
| `scripts/generate_batch.py` | Batch replies from GGUF models on a test JSONL |
| `scripts/judge.py` | Compare model output vs gold with a judge GGUF |
| `scripts/zendesk/` | Zendesk ingest: `pull` (API), `to-ndjson` (stage 2, local only) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `scripts/data/` | Dataset splits from processed NDJSON (`python -m scripts.data split`) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `setup-venv.cmd` / `setup-venv.zsh` | Create `.venv` and install [requirements.txt](requirements.txt) (not numbered — not part of the extract pipeline) |
| `activate-venv.cmd` / `activate-venv.ps1` / `activate-venv.zsh` | Activate the project venv in the **current** shell (see Setup) |
| `1-extract-next.cmd` | Windows: one sample ticket (`pull --next-one`); uses `.venv` Python if present |
| `1-extract-n.cmd` | Windows: `1-extract-n.cmd N` runs `pull --limit N` with a progress bar |
| `2-zendesk-to-ndjson.cmd` | Windows: stage 2 — `raw_zendesk` → `data/processed/tickets.ndjson`; uses `.venv` if present |
| `3-split-datasets.cmd` | Windows: stage 1b — `tickets.ndjson` → train/val/test NDJSON (editable defaults in script); uses `.venv` if present |
| `requirements.txt` | Dependencies (`unsloth` on Linux/NVIDIA, `unsloth-mlx` on macOS, `httpx` for Zendesk) |

Expected data locations (create as needed):

- `data/train.jsonl` — training examples
- `data/test_set_100.jsonl` — held-out eval set
- `data/replay_buffer.jsonl` — optional, for `continue_train.py`
- `data/raw_zendesk/` — raw per-ticket JSON + `sync_state.json` (Zendesk pull; see feature doc)

## Setup

Use a Python version compatible with your PyTorch / CUDA stack (NVIDIA) or follow Unsloth MLX docs on Apple Silicon.

### One-time: create the virtual environment

Setup installs **[requirements.txt](requirements.txt)** (Unsloth, llama-cpp-python, Zendesk libraries, etc.).

**Windows (CMD or PowerShell):** from the repository root

```bat
setup-venv.cmd
```

Before `pip install`, the script **fails fast** if the usual native build chain is missing: **`vswhere`**, a Visual Studio install with **VC++ build tools**, **`VsDevCmd.bat`**, and **`cmake`** on `PATH`. It then runs **`VsDevCmd.bat`** so MSVC and **nmake** are available (same problem as opening a normal terminal without the VS environment). Install [CMake](https://cmake.org/download/) and the **Desktop development with C++** workload (or equivalent) if anything is reported missing.

**macOS / Linux (zsh):** `chmod +x setup-venv.zsh` once, then

```bash
./setup-venv.zsh
```

This creates `.venv/` and installs dependencies using that interpreter (no activation required for this step).

### Every new terminal: activate

Activation updates `PATH` for **this shell only** so `python` and `pip` point at the project venv—you do not need to type `.venv\Scripts\python` each time.

| Shell | Command |
|-------|---------|
| **CMD** | `call activate-venv.cmd` |
| **PowerShell** | `. .\activate-venv.ps1` |
| **zsh** | `source ./activate-venv.zsh` |

`call` (CMD), dot-sourcing (PowerShell), and `source` (zsh) are required so the script runs in the **current** session; otherwise the venv would not stay active after the script exits.

### Environment and secrets

Copy [`.env.example`](.env.example) to `.env` and edit (Zendesk and other settings). `.env` is gitignored.

### Optional: direnv

Copy [`.envrc.example`](.envrc.example) to `.envrc`, then run `direnv allow` in this directory so the venv activates when you `cd` here ([direnv](https://direnv.net/) must be installed and hooked into your shell).

## Zendesk pull (stage 1)

From the **repository root**, set `ZENDESK_SUBDOMAIN`, `ZENDESK_EMAIL`, and `ZENDESK_API_TOKEN` (e.g. in `.env`), then:

```bash
python -m scripts.zendesk pull
```

**Windows:** double-click or run from the repo root: `1-extract-next.cmd` (one ticket), or `1-extract-n.cmd 25` to pull 25 tickets with a progress bar. These use `.venv\Scripts\python.exe` automatically when `.venv` exists. Extra args work: `1-extract-n.cmd 10 --no-progress`.

Options and timestamps are documented in [docs/features/zendesk.md](docs/features/zendesk.md). Use `pull --dry-run` to verify incremental pages without writing files. Use `pull --next-one` for a single sample ticket file, or `pull --clear-all --yes` to wipe local state and ticket JSON (no API call).

## Zendesk raw → NDJSON (stage 2)

No Zendesk credentials required — reads whatever is already under `data/raw_zendesk/`. From the **repository root**:

```bash
python -m scripts.zendesk to-ndjson
```

Default output: `data/processed/tickets.ndjson`. Override paths: `python -m scripts.zendesk to-ndjson --data-dir data/raw_zendesk --output data/processed/tickets.ndjson`. Projection rules live in `config/zendesk_export_fields.yaml` (override with `--fields-config`; use `--full` for an unpruned dump). Optional known agents: `config/zendesk_author_ids.yaml` and `--validate-agent-authors` (see [docs/features/zendesk.md](docs/features/zendesk.md)).

**Windows:** `2-zendesk-to-ndjson.cmd` (uses `.venv` when present). Extra args are forwarded, e.g. `2-zendesk-to-ndjson.cmd --output data/processed/my.ndjson`.

## Zendesk splits (stage 1b)

After `tickets.ndjson` exists, split into train / val / test NDJSON (defaults **0.85 / 0.10 / 0.05**, seed `support-trainer`; edit variables at the top of the script):

```bash
python -m scripts.data split --input data/processed/tickets.ndjson --seed support-trainer --train-ratio 0.85 --val-ratio 0.10 --test-ratio 0.05
```

**Windows:** `3-split-datasets.cmd` (uses `.venv` when present). Append extra CLI args if needed, e.g. `3-split-datasets.cmd --help`.

## Training (example)

```bash
python scripts/train.py --data data/train.jsonl --output experiments/my-run
```

Adapter weights are written to `experiments/my-run/adapter/`.

## Continued training (example)

```bash
python scripts/continue_train.py --prev-adapter experiments/run1/adapter --output experiments/run2 --new-data data/train.jsonl
```

## Evaluation (example)

Build or download GGUF checkpoints, then:

```bash
python scripts/generate_batch.py --models models/model-a.gguf models/model-b.gguf --test data/test_set_100.jsonl
python scripts/judge.py --judge-gguf models/judge.gguf --generations-dir experiments/generations
```

## Docs

- **Checklist:** [docs/initial_review.md](docs/initial_review.md)
- **Zendesk ingest & splits:** [docs/features/zendesk.md](docs/features/zendesk.md)
- **Message format:** [DATA_FORMAT.md](DATA_FORMAT.md)
