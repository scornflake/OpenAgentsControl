# support-trainer

Fine-tune chat models on support-ticket conversations (Unsloth / TRL), then **stage 10 evaluate** runs local merged-HF generation and uses an **OpenAI-compatible API** for LLM-as-judge (ad-hoc **generate-batch** can still call an API for baselines).

All commands below assume the working directory is **`server/`** (`.venv`, `requirements.txt`, `config/`, `data/`).

## Layout

| Path | Purpose |
|------|---------|
| `server/training/train/` | `python -m training.train …` — LoRA SFT, OpenAI API fine-tune, batch gen, judge, GGUF/HF export, chat, evaluate |
| `server/training/data/` | `python -m training.data …` — answer selection, SFT export, dataset utilities, HTML reports |
| `server/training/ingest/` | Phase 2 ticket normalization and ChatML row building (used by `select-answers`; not a separate CLI entrypoint) |
| `server/training/zendesk/` | `python -m training.zendesk …` — pull, `to-ndjson`, `list-agents` |
| `server/config/` | YAML for Zendesk fields, **`configuration.yaml`** (stage 3 template: `schema_version: 2`, `experiment`, `input` → `tickets.ndjson`, …), prompts (`config/prompts/`) |
| `server/data/datasets/` | **Prepared datasets** (stages 2–5): `tickets.ndjson` + one folder per **`experiment`** name — see **Data locations** below and [docs/training/DATA_FORMAT.md](docs/training/DATA_FORMAT.md) |
| `server/data/experiments/` | **Training runs** (stage 6+): `training_config.yaml` + `artifacts/` — `dataset_dir` points at a folder under `data/datasets/` — see [server/data/experiments/README.md](server/data/experiments/README.md) |
| `server/requirements.txt` | Dependencies (Unsloth, TRL, Zendesk, httpx, …); local SFT needs **NVIDIA CUDA** |

## Python entrypoints

**`python -m training.train`** — subcommands:

`sft`, `continue-sft`, `openai-finetune`, `generate-batch`, `judge`, `evaluate`, `compare-evals`, `training-report`, `export-gguf`, `export-merged-hf`, `chat`

**`python -m training.data`** — subcommands:

`select-answers`, `visualize-experiment`, `export-sft`, `filter-oversized-processed`, `strip-dropped-answers`, `compare-processed`

**`python -m training.zendesk`** — `pull`, `to-ndjson`, `list-agents`

## Shell wrappers (`server/*.zsh`)

Numbered scripts mirror the default pipeline; each `cd`s to `server/` and prefers `.venv/bin/python` when present.

| Script | Stage | Calls |
|--------|--------|--------|
| `1-extract.zsh` | 1 — Zendesk pull | `pull --next-one` or `pull --limit N` if first arg is a positive integer; extra args forwarded |
| `2-zendesk-to-ndjson.zsh` | 2 — raw JSON → NDJSON | `python -m training.zendesk to-ndjson` |
| `3-grade-experiment-answers.zsh` | 3 — answer selection | **First arg:** `configuration.yaml` (e.g. `config/configuration.yaml`). Optional `few` before the config → `--limit` (default 5; override `FEW_LIMIT`). `--clean` deletes prior stage-3 outputs then runs; `--clean-only` deletes and exits (`--yes` skips delete confirmation) |
| `4-visualize.zsh` | 4 — HTML report | `visualize-experiment` (pass `data/datasets/<experiment>/`) |
| `4-compare-processed.zsh` | 4 — dataset diff | `compare-processed --left-dir … --right-dir …` |
| `5-export-sft.zsh` | 5 — SFT JSONL (HF `messages`) | `export-sft` reads `data/datasets/<experiment>/chatml.jsonl` → `…/sft/{train,val,test}.jsonl` |
| `6-train-sft.zsh` | 6 — LoRA SFT | `training.train sft` from `data/experiments/<train_name>/training_config.yaml` |
| `6-openai-finetune.zsh` | 6b — OpenAI API SFT | **Disabled in-repo** (hard exit); remove the block in the script to enable billing-risk command → `training.train openai-finetune` |
| `7-export-gguf.zsh` | 7 | `export-gguf` |
| `8-export-merged.zsh` | 8 | `export-merged-hf` |
| `9-chat.zsh` | 9 — local chat | `chat` (HF default `--web`; GGUF via `llama-cli`) |
| `10-evaluate.zsh` | 10 — full eval pipeline | `training.train evaluate` → under `data/evaluations/` |

Other: `setup-venv.zsh`, `activate-venv.zsh`, `cli.zsh` (forwards to `python -m training.zendesk`), `validate-wsl.zsh` (WSL2 + venv sanity checks), `scripts/setup_cuda_nvcc_wsl2.sh` (optional `nvcc` for building `causal-conv1d`).

## Data locations (under `server/`)

- `data/raw_zendesk/` — per-ticket JSON + `sync_state.json` (stage 1 pull)
- `data/datasets/tickets.ndjson` — stage 2 NDJSON (all tickets; default `to-ndjson` output; **`input`** in `configuration.yaml` points here)
- `data/datasets/{train,val,test}.ndjson` — **optional** manual shards for external tools; **not** used by `export-sft`
- `data/datasets/{experiment}/` — **Prepared dataset** (Phase 2): directory name **must match** the **`experiment`** field in `configuration.yaml`. Stage 3 writes frozen `configuration.yaml`, copied prompts, **`chatml.jsonl`** (primary SFT source), **`stage_2_audit.jsonl`** (audit; rename legacy **`answers.jsonl`** → **`stage_2_audit.jsonl`** — tools do not read `answers.jsonl`), and optional **`parse_failures.jsonl`**. Training consumes **`export-sft`** output under `sft/`, not a separate `unsloth-data.jsonl`. `filter-oversized-processed` / `strip-dropped-answers` adjust `chatml.jsonl` when present so it stays aligned with `tickets.ndjson`
- `data/datasets/{experiment}/sft/{train,val,test}.jsonl` — stage 5 (`export-sft`); manifest `export_manifest.json`
- `data/experiments/{train_name}/` — **one folder per training run**: `training_config.yaml` (`dataset_dir` → `data/datasets/{experiment}/` relative to `server/`) + `artifacts/` (adapter, checkpoints, optional `gguf/`, `merged-hf/`, `generations/`, …)
- `data/evaluations/` — stage 10 eval outputs (see `evaluate` / `10-evaluate.zsh`)
- `data/replay_buffer.jsonl` — optional for `continue-sft --replay`
- `data/eval_cache/judge/` — optional judge cache (evaluate)
- `models/<repo-name>/` — optional local weights (mostly gitignored)

## Migration: `data/datasets/` vs `data/experiments/`

**Prepared data** lives under `data/datasets/<experiment>/` (same name as in `configuration.yaml`). **Training runs** live under `data/experiments/<train_name>/`; `training_config.yaml` sets **`dataset_dir`** to the prepared folder (e.g. `data/datasets/my-run`).

Older monolithic layouts: re-run stage 3 if needed, ensure `training_config.yaml` has `dataset_dir` and `base_model`, then stage 5 → 6 as usual.

## Setup

1. **Python 3.9+** (Unsloth/TRL). Local LoRA SFT needs **CUDA** (typical: **WSL2** or Linux + NVIDIA). macOS venv is fine for ingest/eval; **not** for local Unsloth training without a GPU setup.

2. **Create venv** (from `server/`):

   ```bash
   chmod +x ./setup-venv.zsh   # once
   ./setup-venv.zsh
   ```

   Optional: set `VENV_DIR` to a native Linux path before running so the venv lives off `/mnt/...` (WSL2 performance). See `validate-wsl.zsh`.

3. **Activate** (each shell):

   ```bash
   source ./activate-venv.zsh
   ```

4. **Secrets:** copy [`server/.env.example`](server/.env.example) → `server/.env`. Optional: [`server/.envrc.example`](server/.envrc.example) with [direnv](https://direnv.net/).

5. **Optional — Unsloth fast paths** (with venv active):

   ```bash
   pip install flash-linear-attention causal-conv1d
   ```

   If `causal-conv1d` builds from source, install **`nvcc`** (e.g. `scripts/setup_cuda_nvcc_wsl2.sh` on Ubuntu/WSL2).

## Typical pipeline (commands)

**Stage 1 — pull:** `python -m training.zendesk pull` (credentials in `.env`; see [docs/features/zendesk.md](docs/features/zendesk.md)). Or `./1-extract.zsh`.

**Stage 2 — NDJSON:** `python -m training.zendesk to-ndjson` → default `data/datasets/tickets.ndjson`. Projection: `config/zendesk_export_fields.yaml`. Or `./2-zendesk-to-ndjson.zsh`.

**Stage 3 — answer selection:** `python -m training.data select-answers` with `config/configuration.yaml` (`schema_version: 2`, `provider: openai_compat` or `anthropic`; OpenAI-compatible endpoints in `config/openai_endpoints.yaml` from `openai_endpoints.example.yaml`). `select-answers --clean --config …` removes derived outputs then continues; `select-answers --clean-only --config …` removes only. Add `--yes` for non-interactive deletes. Or `./3-grade-experiment-answers.zsh config/configuration.yaml`.

**Stage 5 — SFT JSONL:** `python -m training.data export-sft --dataset-dir data/datasets/<experiment> --base-dir . --split temporal` (see `--help` for `--approach`, `--as-of`, …). Or `./5-export-sft.zsh data/datasets/<experiment>`.

**Stage 6 — train:** `python -m training.train sft --data … --eval-data … --output data/experiments/<train_name>/artifacts` or `./6-train-sft.zsh data/experiments/<train_name>` (reads `training_config.yaml`, loads `HF_TOKEN` from `.env` for gated models). OOM hints: `--eval-batch 1`, lower `--batch` / `--max-seq` (see script header).

**Stage 7–8 — export:** `./7-export-gguf.zsh`, `./8-export-merged.zsh` or the matching `python -m training.train` subcommands. Stage 7’s `--quant` (e.g. `bf16`, `q8_0`) names **GGUF file** quantization, not SFT base load — see [GGUF export quantization](docs/training/terms.md#gguf-export-quantization-stage-7) in `docs/training/terms.md`.

**Stage 9 — chat:** `python -m training.train chat --experiment <train_name>` or `./9-chat.zsh` — `<train_name>` is the folder under `data/experiments/` (a `data/experiments/...` path also works).

**Stage 10 — evaluate:** `python -m training.train evaluate …` or `./10-evaluate.zsh data/experiments/<train_name> --judge <name>` (requires `artifacts/merged-hf/` from stage 8). Compare runs: `python -m training.train compare-evals`.

**Batch + judge (manual):** set `OPENAI_API_KEY` (and optional `OPENAI_BASE_URL`):

```bash
python -m training.train generate-batch --model gpt-4o-mini --test data/datasets/<experiment>/sft/test.jsonl
python -m training.train judge --judge-model gpt-4o-mini --experiment-dir data/experiments/<train_name>
```

**Continued training:** `python -m training.train continue-sft` — same module as `sft` with `--prev-adapter`, `--new-data`, optional `--replay`.

## Docs

- [docs/training/DATA_FORMAT.md](docs/training/DATA_FORMAT.md) — NDJSON, `chatml.jsonl`, `stage_2_audit.jsonl`, SFT JSONL; canonical on-disk shapes; includes a **pytest command** for split/export coverage
- [docs/training/evaluation.md](docs/training/evaluation.md) — Stage 10 evaluation, judge, platinum ground truth
- [docs/training/qwen_models.md](docs/training/qwen_models.md) — CUDA / WSL2 / VRAM
- [docs/features/zendesk.md](docs/features/zendesk.md) — pull, sync, fields
- [docs/initial_review.md](docs/initial_review.md) — checklist
