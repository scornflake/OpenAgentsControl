# support-trainer

Fine-tune chat models on support-ticket conversations (Unsloth / TRL), then evaluate generations via **OpenAI-compatible APIs** (batch generation and LLM-as-judge).

## Layout

| Path | Purpose |
|------|---------|
| `docs/training/DATA_FORMAT.md` | Schemas for `tickets.ndjson`, experiment `answers.jsonl`, and derived SFT `messages` JSONL |
| `docs/training/qwen_models.md` | Training stack (CUDA/Unsloth, WSL2), VRAM notes, and optional Qwen3.5 base models |
| `docs/initial_review.md` | Checklist for data, training, eval, and follow-ups |
| `docs/features/zendesk.md` | Zendesk extraction, incremental sync, dataset splits |
| `server/training/train/` | LoRA SFT and eval: `python -m training.train {sft,continue-sft,generate-batch,judge,export-gguf}` |
| `server/training/zendesk/` | Zendesk ingest: `pull` (API), `to-ndjson` (stage 2, local only) — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/training/data/` | Stage 3 (`select-answers`), **post–stage-3 SFT export** (`export-sft`), HTML reports — [docs/features/zendesk.md](docs/features/zendesk.md) |
| `server/config/sft_export.yaml` | Defaults for `export-sft` (system prompt path, `y_none`, body strip) |
| `server/config/answer_selection.yaml` | Stage 3 answer-selection config: LLM provider, dataset name, paths |
| `server/config/prompts/select_answer_system.txt` / `select_answer_user.txt` | Default system and user templates for answer selection (editable) |
| `server/setup-venv.cmd` / `server/setup-venv.zsh` | Create `.venv` and install [server/requirements.txt](server/requirements.txt) (not numbered — not part of the extract pipeline) |
| `server/scripts/setup_cuda_nvcc_wsl2.sh` | Optional (Ubuntu / WSL2): install NVIDIA CUDA toolkit (`nvcc`) if a pip package must compile CUDA extensions (e.g. `causal-conv1d`) |
| `server/activate-venv.cmd` / `server/activate-venv.ps1` / `server/activate-venv.zsh` | Activate the project venv in the **current** shell (see Setup) |
| `server/1-extract-next.cmd` | Windows: one sample ticket (`pull --next-one`); uses `.venv` Python if present |
| `server/1-extract-n.cmd` | Windows: `1-extract-n.cmd N` runs `pull --limit N` with a progress bar |
| `server/2-zendesk-to-ndjson.cmd` | Windows: stage 2 — `raw_zendesk` → `data/processed/tickets.ndjson`; uses `.venv` if present |
| `server/3-split-datasets.cmd` | Windows: **optional** — `tickets.ndjson` → train/val/test NDJSON (local script; not required; SFT splits come from `export-sft`) |
| `server/4-grade-experiment-answers.cmd` | Windows: stage 4 — full answer-selection run (`python -m training.data select-answers`); forwards args |
| `server/4-grade-experiment-answers-few.cmd` | Windows: stage 4 sample run — `--limit` (default 5, override with `FEW_LIMIT`); forwards args (e.g. `--dry-run`) |
| `server/4-visualize.cmd` | Windows: optional HTML report for an experiment (`report.html`); pass experiment dir (e.g. `data\experiments\baseline-qwen35`); not grading — uses `visualize-experiment` |
| `server/3-grade-experiment-answers.zsh` | macOS/Linux: stage 3 — **`select-answers`**; **first argument must be** the answer-selection YAML path (passed as `--config`). Optional `few` before the config adds `--limit` (default 5, override `FEW_LIMIT`). No-args invocation exits with an error |
| `server/4-visualize.zsh` | macOS/Linux: optional HTML report for a processed dataset; pass dataset dir |
| `server/5-export-sft.zsh` | macOS/Linux: stage 5 — messages JSONL under `processed/<dataset>/sft/` |
| `server/6-train-sft.zsh` | macOS/Linux: stage 6 — LoRA SFT from `training_config.yaml` in `<experiment>/` (reads processed `<dataset>/sft/*.jsonl`); see script header |
| `server/7-export-gguf.zsh` | macOS/Linux: stage 7 — merge LoRA adapter and export GGUF (or HF-sharded weights → `artifacts/hf-sharded/` if no `.gguf`) |
| `server/8-export-merged.zsh` | macOS/Linux: stage 8 — merge LoRA into full HF model under `artifacts/merged-hf/` |
| `server/9-chat.zsh` | macOS/Linux / WSL2: stage 9 — local chat (`--web` default for HF; `--no-web` for terminal; GGUF uses `llama-cli`) |
| `server/requirements.txt` | Dependencies (`unsloth`, `trl`, `httpx` for Zendesk, …) — SFT needs NVIDIA CUDA |

Expected data locations (create as needed, all under `server/`):

- `server/data/raw_zendesk/` — raw per-ticket JSON + `sync_state.json` (Zendesk pull; see feature doc)
- `server/data/processed/tickets.ndjson` — stage 2 output (all tickets, projected NDJSON)
- `server/data/processed/{train,val,test}.ndjson` — optional **manual** NDJSON shards (e.g. Windows `3-split-datasets.cmd`); **not** used by `export-sft`, which builds `sft/{train,val,test}.jsonl` from `tickets.ndjson` + `answers.jsonl`
- `server/data/processed/{dataset_id}/` — stage 3 answer-selection dataset bundle (answers.jsonl, parse_failures.jsonl, snapshots, summary)
- `server/data/processed/{dataset_id}/sft/{train,val,test}.jsonl` — **post–stage-3** `messages` JSONL from `python -m training.data export-sft` (manifest: `export_manifest.json`). Pass these paths explicitly to `python -m training.train` (see below).
- `server/data/experiments/{experiment}/` — stage 6–8 training outputs: `training_config.yaml` + `artifacts/` (LoRA adapter, checkpoints, `training_run.json`, optional `gguf/` or `hf-sharded/`, `merged-hf/`, `generations/`, `eval_results.jsonl`, etc.). See [server/data/experiments/README.md](server/data/experiments/README.md).
- `server/data/replay_buffer.jsonl` — optional replay JSONL for `python -m training.train continue-sft --replay ...`
- `server/models/<repo-name>/` — optional local weights / exports (gitignored except `server/models/.gitkeep`)

## Migration: `data/processed/` vs `data/experiments/`

Stage outputs are now split:

1. **Stage 3 + Stage 5** write to `server/data/processed/<dataset_id>/` (`answers.jsonl`, frozen answer-selection YAML + prompt snapshots, and `sft/{train,val,test}.jsonl`).
2. **Stage 6+** training outputs write to `server/data/experiments/<train_name>/` (`training_config.yaml` + `artifacts/`).

If you have older runs created before this split:

- Re-run stage 3 `select-answers` to regenerate `data/processed/<dataset_id>/` (recommended; older prompt/config snapshot naming doesn’t automatically carry over cleanly).
- Create `data/experiments/<train_name>/training_config.yaml` with at least:
  - `dataset_dir: data/processed/<dataset_id>` (path to the prepared dataset)
  - `base_model: <HF model id>`
- Run stage 5 export on the prepared dataset directory:
  - `./5-export-sft.zsh data/processed/<dataset_id>`
- Run stage 6 training on the training experiment directory:
  - `./6-train-sft.zsh data/experiments/<train_name>`

## Setup

All Python commands below run from the **`server/`** directory (where `.venv`, `requirements.txt`, and `config/` live).

Use **Python 3.9+** (required by training dependencies). **LoRA SFT** in this repo targets **Unsloth + TRL on NVIDIA CUDA** (typical setup: **WSL2** on Windows or Linux with an NVIDIA driver). On **macOS**, `setup-venv.zsh` still picks a 3.9+ interpreter for the venv, but you will not get a supported local SFT stack without CUDA—use WSL2 or a remote GPU. On **NVIDIA Linux/WSL2**, use a Python version compatible with your PyTorch / CUDA stack, or follow Unsloth docs.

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

### Optional: Unsloth fast-path packages (CUDA)

Unsloth may print that the **fast path** is unavailable until extra packages are installed; training still runs using the PyTorch fallback. With the venv **activated**, install:

```bash
pip install flash-linear-attention causal-conv1d
```

- **`flash-linear-attention`** — efficient linear-attention kernels ([fla-org/flash-linear-attention](https://github.com/fla-org/flash-linear-attention)).
- **`causal-conv1d`** — dependency for some fused paths ([Dao-AILab/causal-conv1d](https://github.com/Dao-AILab/causal-conv1d)).

If `pip` cannot find a prebuilt wheel for `causal-conv1d` and tries to compile from source, you need **`nvcc`** (NVIDIA CUDA toolkit). On **Ubuntu / WSL2**, run [`server/scripts/setup_cuda_nvcc_wsl2.sh`](server/scripts/setup_cuda_nvcc_wsl2.sh) (see script header), add the printed `PATH` / `LD_LIBRARY_PATH` to your shell config, open a new terminal, then retry `pip install causal-conv1d`.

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

## Train / val / test for SFT

**Labeled SFT splits** are produced by **`python -m training.data export-sft`** (hash or temporal split on ticket ids), which writes `data/processed/<dataset_id>/sft/{train,val,test}.jsonl`. The old `python -m training.data split` helper (separate NDJSON shards of all tickets) was removed as redundant with that flow.

If you still want **raw** NDJSON shards for other tooling, use **`3-split-datasets.cmd`** on Windows (local script; not part of the default pipeline).

## Answer selection (stage 3)

After `tickets.ndjson` exists, run stage 3 to identify the best agent reply per ticket. The LLM must return **JSON** constrained by a fixed schema (enforced by the API). Configure the backend via the `provider:` field in `config/answer_selection.yaml`:

| Provider | When to use |
|----------|-------------|
| `openai_compat` | OpenAI or any server with OpenAI-compatible **`/v1/chat/completions`** and JSON-schema structured output (LM Studio, vLLM, etc.). Set `openai_compat.endpoint` to a name from `server/config/openai_endpoints.yaml` (create it from `server/config/openai_endpoints.example.yaml`). |
| `anthropic` | Anthropic Claude via the official API (`anthropic.api_key`, `model`, optional `max_tokens`). Uses tool use to emit the same JSON object. |

Edit the config, then from the `server/` directory:

```bash
python -m training.data select-answers
```

**macOS / Linux (zsh):** [`server/3-grade-experiment-answers.zsh`](server/3-grade-experiment-answers.zsh) wraps the same command but **requires** the answer-selection YAML as the **first** argument (e.g. `./3-grade-experiment-answers.zsh config/answer_selection.yaml`). Use `./3-grade-experiment-answers.zsh few <config.yaml>` for a short `--limit` run (default 5; override with `FEW_LIMIT`).

Use `--dry-run` to see ticket counts without loading the LLM. Use `--config path/to/config.yaml` to override the default config. Use `--limit N` to process at most **N** unmapped tickets in this run (handy for manual testing). While processing, a **tqdm** progress bar shows position and running counts (`auto` / `llm` / `skip` / `fail`); use **`--no-progress`** to disable it (e.g. logs only).

When the run needs the LLM (multi-agent tickets), a **short smoke inference** runs right after load; if it fails, the command exits before processing any tickets. Use **`--skip-llm-probe`** only if you must bypass that check (e.g. debugging).

**LM Studio example:** start LM Studio with a model loaded that supports structured JSON output, then:

```yaml
# config/answer_selection.yaml
provider: openai_compat

openai_compat:
  endpoint: lmstudio-local-qwen25-7b
```

**Windows:** from the `server/` directory, `4-grade-experiment-answers.cmd` runs a full pass (extra args forwarded). For a short test run, `4-grade-experiment-answers-few.cmd` adds `--limit 5` by default; set `FEW_LIMIT=10` before calling to change the cap, or use `4-grade-experiment-answers.cmd --limit 10`.

To **browse** selections in a static HTML report (joins `answers.jsonl` with ticket text from the NDJSON path in the dataset snapshot), run `4-visualize.cmd data\processed\<dataset-id>` or `python -m training.data visualize-experiment --dataset-dir ...` (writes `report.html` in the dataset folder).

Each prepared dataset creates a folder under `data/processed/{dataset_id}/` containing:
- `answer_selection.yaml` — frozen config snapshot (prompt file paths are rewritten to the local basenames)
- `select_answer_system.txt` / `select_answer_user.txt` — frozen prompt templates
- `answers.jsonl` — one entry per ticket with `comment_idx`, `confidence`, and `reasoning`
- `parse_failures.jsonl` — if the LLM output cannot be validated (invalid JSON vs schema, or index out of range), one JSON object per line: `ticket_id`, `reason`, `system_prompt`, `user_prompt`, `llm_response`, `created_at`. Those tickets are **not retried** on later runs; delete a line or the file to force a retry.
- `experiment_summary.md` — run stats including a confidence breakdown and the prompt used

Re-runs of the same experiment only process unmapped tickets (append-only). To try a different prompt or model, change `experiment:` in the config and re-run for a fresh experiment folder.

The default templates live at `config/prompts/select_answer_system.txt` and `config/prompts/select_answer_user.txt`. Override per-dataset by changing `system_prompt_file:` / `user_prompt_file:` in the config before the first run.

## SFT dataset export (after stage 3)

Join `tickets.ndjson` with an experiment’s `answers.jsonl`, apply Approach **A** or **B**, and write train/val/test **`messages`** JSONL (hash or time-ordered split). From the `server/` directory:

```bash
python -m training.data export-sft --dataset-dir data/processed/my-dataset --base-dir . --split temporal
```

See `python -m training.data export-sft --help` (`--approach`, `--answered-only`, `--as-of`, `--config`, etc.). Outputs default to `data/processed/{dataset_id}/sft/`.

**Stage 6 (zsh):** from `server/`, `./6-train-sft.zsh data/experiments/<train-name>` runs `python -m training.train sft` and reads `training_config.yaml` from `<train-name>/` to locate the prepared dataset under `data/processed/<dataset_id>/sft/`. Default output is `data/experiments/<train-name>/artifacts/`. The script loads **`HF_TOKEN`** from `server/.env` and logs in to Hugging Face first (for gated base models). Pass extra args after the experiment dir (e.g. `--epochs 2 --output other/path/artifacts`).

If you hit **CUDA out-of-memory** during validation or long-context runs, try `--eval-batch 1`, reduce `--batch` while increasing `--grad-accum`, or lower `--max-seq` (see the header of [`server/6-train-sft.zsh`](server/6-train-sft.zsh)).

## Training (example)

From the `server/` directory:

```bash
python -m training.train sft --data data/processed/<dataset_id>/sft/train.jsonl --eval-data data/processed/<dataset_id>/sft/val.jsonl --output data/experiments/<train-name>/artifacts
```

Adapter weights are written to `data/experiments/my-exp/artifacts/adapter/`.

## Continued training (example)

`continue-sft` is an alias for the same `sft` module (loads a base model, then your previous adapter, then trains further). Equivalent flags on **`python -m training.train sft`**: `--prev-adapter`, `--replay`, `--data` / `--new-data`.

From the `server/` directory:

```bash
python -m training.train continue-sft --prev-adapter data/experiments/my-exp/artifacts/adapter --output data/experiments/my-exp/artifacts-run2 --new-data data/processed/<dataset_id>/sft/train.jsonl --eval-data data/processed/<dataset_id>/sft/val.jsonl
```

## Evaluation (example)

Set **`OPENAI_API_KEY`** (and optionally **`OPENAI_BASE_URL`** for a local gateway), then from the `server/` directory:

```bash
python -m training.train generate-batch --model gpt-4o-mini --test data/processed/<dataset_id>/sft/test.jsonl
python -m training.train judge --judge-model gpt-4o-mini --experiment-dir data/experiments/my-exp
```

## Local chat (stage 9)

From the `server/` directory:

```bash
python -m training.train chat --experiment <experiment-or-path>
```

- Default is web mode for HF targets (`merged-hf` / `hf-sharded`), showing the resolved system prompt and approach-aware fields.
- Use `--no-web` for terminal mode.
- Approach A web fields: `Subject`, `Tags`, `Request` (with optional full prompt override).
- Approach B web fields: `Subject`, `Tags`, `Problem summary`.
- GGUF targets are terminal-only (`llama-cli` path); web mode is not supported there.

## Docs

- **Checklist:** [docs/initial_review.md](docs/initial_review.md)
- **Zendesk ingest & splits:** [docs/features/zendesk.md](docs/features/zendesk.md)
- **Data formats:** [docs/training/DATA_FORMAT.md](docs/training/DATA_FORMAT.md)
- **Training stack & VRAM (CUDA / WSL2):** [docs/training/qwen_models.md](docs/training/qwen_models.md)
