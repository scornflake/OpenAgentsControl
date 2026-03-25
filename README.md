# support-trainer

Fine-tune chat models on support-ticket conversations (Unsloth / TRL), then evaluate generations via **OpenAI-compatible APIs** (batch generation and LLM-as-judge).

## Layout

| Path | Purpose |
|------|---------|
| `docs/training/DATA_FORMAT.md` | Schemas for `tickets.ndjson`, experiment `answers.jsonl`, and derived SFT `messages` JSONL |
| `docs/training/mlx_memory.md` | Apple Silicon (MLX): Metal memory limits, CLI flags (`--eval-batch`, `--max-seq`, …), tuning order |
| `docs/initial_review.md` | Checklist for data, training, eval, and follow-ups |
| `docs/features/zendesk.md` | Zendesk extraction, incremental sync, dataset splits |
| `server/training/train/` | LoRA SFT and eval: `python -m training.train {sft,continue-sft,generate-batch,judge,export-gguf}` |
| `server/training/zendesk/` | Zendesk ingest: `pull` (API), `to-ndjson` (stage 2, local only) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/training/data/` | Stage 3 (`select-answers`), **post–stage-3 SFT export** (`export-sft`), HTML reports — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/config/sft_export.yaml` | Defaults for `export-sft` (system prompt path, `y_none`, body strip) |
| `server/config/answer_selection.yaml` | Stage 3 config: LLM provider, experiment name, paths |
| `server/config/prompts/select_answer_system.txt` / `select_answer_user.txt` | Default system and user templates for answer selection (editable) |
| `server/setup-venv.cmd` / `server/setup-venv.zsh` | Create `.venv` and install [server/requirements.txt](server/requirements.txt) (not numbered — not part of the extract pipeline) |
| `server/activate-venv.cmd` / `server/activate-venv.ps1` / `server/activate-venv.zsh` | Activate the project venv in the **current** shell (see Setup) |
| `server/1-extract-next.cmd` | Windows: one sample ticket (`pull --next-one`); uses `.venv` Python if present |
| `server/1-extract-n.cmd` | Windows: `1-extract-n.cmd N` runs `pull --limit N` with a progress bar |
| `server/2-zendesk-to-ndjson.cmd` | Windows: stage 2 — `raw_zendesk` → `data/processed/tickets.ndjson`; uses `.venv` if present |
| `server/3-split-datasets.cmd` | Windows: stage 3 — `tickets.ndjson` → train/val/test NDJSON (editable defaults in script); uses `.venv` if present |
| `server/4-grade-experiment-answers.cmd` | Windows: stage 4 — full answer-selection run (`python -m training.data select-answers`); forwards args |
| `server/4-grade-experiment-answers-few.cmd` | Windows: stage 4 sample run — `--limit` (default 5, override with `FEW_LIMIT`); forwards args (e.g. `--dry-run`) |
| `server/4-visualize.cmd` | Windows: optional HTML report for an experiment (`report.html`); pass experiment dir (e.g. `data\experiments\baseline-qwen35`); not grading — uses `visualize-experiment` |
| `server/3-grade-experiment-answers.zsh` | macOS/Linux: stage 3 — full answer-selection run (`python -m training.data select-answers`); forwards args |
| `server/4-visualize.zsh` | macOS/Linux: optional HTML report for an experiment; pass experiment dir |
| `server/5-export-sft.zsh` | macOS/Linux: stage 5 — messages JSONL under experiment/sft/ |
| `server/6-train-sft.zsh` | macOS/Linux: stage 6 — LoRA SFT from `<experiment>/sft/train.jsonl` (and `val.jsonl` if present); see script header |
| `server/7-export-gguf.zsh` | macOS/Linux: stage 7 — merge LoRA adapter and export GGUF (or HF-sharded weights → `artifacts/hf-sharded/` if no `.gguf`) |
| `server/8-export-merged.zsh` | macOS/Linux: stage 8 — merge LoRA into full HF model under `artifacts/merged-hf/` |
| `server/9-chat.zsh` | macOS/Linux / WSL2: stage 9 — interactive terminal chat with `merged-hf/`, `hf-sharded/`, or `gguf/` + `llama-cli` |
| `server/requirements.txt` | Dependencies (`unsloth` on Linux/NVIDIA, `unsloth-mlx` on macOS, `httpx` for Zendesk) |

Expected data locations (create as needed, all under `server/`):

- `server/data/raw_zendesk/` — raw per-ticket JSON + `sync_state.json` (Zendesk pull; see feature doc)
- `server/data/processed/tickets.ndjson` — stage 2 output (all tickets, projected NDJSON)
- `server/data/processed/{train,val,test}.ndjson` — optional splits
- `server/data/experiments/{experiment}/` — stage 3 answer-selection experiments (answers.jsonl, parse_failures.jsonl, snapshots, summary)
- `server/data/experiments/{experiment}/sft/{train,val,test}.jsonl` — **post–stage-3** `messages` JSONL from `python -m training.data export-sft` (manifest: `export_manifest.json`). Pass these paths explicitly to `python -m training.train` (see below).
- `server/data/experiments/{experiment}/artifacts/` — stages 6–8 and eval: LoRA adapter, checkpoints, `training_run.json`, optional `gguf/` or `hf-sharded/`, `merged-hf/`, `generations/`, `eval_results.jsonl`, etc. (see [server/data/experiments/README.md](server/data/experiments/README.md)).
- `server/data/replay_buffer.jsonl` — optional replay JSONL for `python -m training.train continue-sft --replay ...`
- `server/models/<repo-name>/` — optional local weights / exports (gitignored except `server/models/.gitkeep`)

## Setup

All Python commands below run from the **`server/`** directory (where `.venv`, `requirements.txt`, and `config/` live).

Use **Python 3.9+** (required by training dependencies). On **macOS**, `setup-venv.zsh` prefers Miniconda **`/opt/miniconda3/bin/python3.12`** (then `3.11` … `3.9`) before **`python3`** (often still 3.8 in `base`), then another conda prefix if `CONDA_PREFIX` differs, then `python3.12` … `python3` on `PATH`. It recreates `.venv` with **`venv --clear`**. On **NVIDIA Linux**, use a Python version compatible with your PyTorch / CUDA stack, or follow Unsloth docs.

### One-time: create the virtual environment

Setup installs **[server/requirements.txt](server/requirements.txt)** (Unsloth, OpenAI/Anthropic clients, Zendesk libraries, etc.).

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

## Answer selection (stage 3)

After `tickets.ndjson` exists, run stage 3 to identify the best agent reply per ticket. The LLM must return **JSON** constrained by a fixed schema (enforced by the API). Configure the backend via the `provider:` field in `config/answer_selection.yaml`:

| Provider | When to use |
|----------|-------------|
| `openai_compat` | OpenAI or any server with OpenAI-compatible **`/v1/chat/completions`** and JSON-schema structured output (LM Studio, vLLM, etc.). Set `openai_compat.base_url`, `api_key`, and `model`. |
| `anthropic` | Anthropic Claude via the official API (`anthropic.api_key`, `model`, optional `max_tokens`). Uses tool use to emit the same JSON object. |

Edit the config, then from the `server/` directory:

```bash
python -m training.data select-answers
```

Use `--dry-run` to see ticket counts without loading the LLM. Use `--config path/to/config.yaml` to override the default config. Use `--limit N` to process at most **N** unmapped tickets in this run (handy for manual testing). While processing, a **tqdm** progress bar shows position and running counts (`auto` / `llm` / `skip` / `fail`); use **`--no-progress`** to disable it (e.g. logs only).

When the run needs the LLM (multi-agent tickets), a **short smoke inference** runs right after load; if it fails, the command exits before processing any tickets. Use **`--skip-llm-probe`** only if you must bypass that check (e.g. debugging).

**LM Studio example:** start LM Studio with a model loaded that supports structured JSON output, then:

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
- `config.yaml` / `prompt_system.txt` / `prompt_user.txt` — frozen snapshots for reproducibility
- `answers.jsonl` — one entry per ticket with `comment_idx`, `confidence`, and `reasoning`
- `parse_failures.jsonl` — if the LLM output cannot be validated (invalid JSON vs schema, or index out of range), one JSON object per line: `ticket_id`, `reason`, `system_prompt`, `user_prompt`, `llm_response`, `created_at`. Those tickets are **not retried** on later runs; delete a line or the file to force a retry.
- `experiment_summary.md` — run stats including a confidence breakdown and the prompt used

Re-runs of the same experiment only process unmapped tickets (append-only). To try a different prompt or model, change `experiment:` in the config and re-run for a fresh experiment folder.

The default templates live at `config/prompts/select_answer_system.txt` and `config/prompts/select_answer_user.txt`. Override per-experiment by changing `system_prompt_file:` / `user_prompt_file:` in the config before the first run, or by placing `prompt_system.txt` and `prompt_user.txt` directly in the experiment folder.

## SFT dataset export (after stage 3)

Join `tickets.ndjson` with an experiment’s `answers.jsonl`, apply Approach **A** or **B**, and write train/val/test **`messages`** JSONL (hash or time-ordered split). From the `server/` directory:

```bash
python -m training.data export-sft --experiment-dir data/experiments/my-exp --base-dir . --split temporal
```

See `python -m training.data export-sft --help` (`--approach`, `--answered-only`, `--as-of`, `--config`, etc.). Outputs default to `data/experiments/{experiment}/sft/`.

**Stage 6 (zsh):** from `server/`, `./6-train-sft.zsh data/experiments/<name>` runs `python -m training.train sft` with `--data` / `--eval-data` under that experiment’s `sft/` folder and default `--output data/experiments/<name>/artifacts`. The script loads **`HF_TOKEN`** from `server/.env` and logs in to Hugging Face first (for gated base models). Pass extra args after the experiment dir (e.g. `--epochs 2 --output other/path/artifacts`).

On **macOS**, training uses **MLX** (not CUDA Unsloth). If you see Metal **out-of-memory** during validation or long-context runs, see [docs/training/mlx_memory.md](docs/training/mlx_memory.md) (`--eval-batch`, `--max-seq`, `--grad-accum`, …).

## Training (example)

From the `server/` directory:

```bash
python -m training.train sft --data data/experiments/my-exp/sft/train.jsonl --eval-data data/experiments/my-exp/sft/val.jsonl --output data/experiments/my-exp/artifacts
```

Adapter weights are written to `data/experiments/my-exp/artifacts/adapter/`.

## Continued training (example)

From the `server/` directory:

```bash
python -m training.train continue-sft --prev-adapter data/experiments/my-exp/artifacts/adapter --output data/experiments/my-exp/artifacts-run2 --new-data data/experiments/my-exp/sft/train.jsonl --eval-data data/experiments/my-exp/sft/val.jsonl
```

## Evaluation (example)

Set **`OPENAI_API_KEY`** (and optionally **`OPENAI_BASE_URL`** for a local gateway), then from the `server/` directory:

```bash
python -m training.train generate-batch --model gpt-4o-mini --test data/experiments/my-exp/sft/test.jsonl
python -m training.train judge --judge-model gpt-4o-mini --experiment-dir data/experiments/my-exp
```

## Docs

- **Checklist:** [docs/initial_review.md](docs/initial_review.md)
- **Zendesk ingest & splits:** [docs/features/zendesk.md](docs/features/zendesk.md)
- **Data formats:** [docs/training/DATA_FORMAT.md](docs/training/DATA_FORMAT.md)
- **MLX / Apple Silicon memory:** [docs/training/mlx_memory.md](docs/training/mlx_memory.md)
