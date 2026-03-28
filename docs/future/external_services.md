# Training on external GPU services

This document outlines **modern options** for running stage-6 SFT (and related export/merge steps) **off your local machine** when VRAM, time, or reliability are limiting.

Project context: **CUDA + Unsloth + TRL**, entry via [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh) and [`server/training/train/sft.py`](../../server/training/train/sft.py). See [`qwen_models.md`](qwen_models.md) for local VRAM notes.

---

## 1. Three approaches

| Approach | Idea | Best when |
|----------|------|-----------|
| **Rent a GPU VM or pod** | Same workflow as WSL/Linux: clone repo, venv or Docker, sync data, run training. | You want full control, Unsloth quirks, and your existing scripts unchanged. |
| **Managed training jobs** | Package code + container; platform schedules GPUs and (often) stores artifacts. | Team already on AWS/GCP/Azure and wants IAM, buckets, and job history. |
| **Job / “serverless” runners** | Define an image or workspace; trigger runs; pull logs and checkpoints. | Repeatable one-off or CI-style training with less SSH maintenance. |

LoRA SFT produces a small **adapter** plus tokenizer sidecars; you do not need to upload full merged weights unless you run export steps on the same machine.

---

## 2. Provider categories (current landscape)

**GPU marketplaces and bare-metal clouds** — Often strong **price/performance** vs hyperscaler list pricing. Typical pattern: pick GPU (A100, H100, L40S, RTX 4090/3090 class), SSH in, run your stack.

- Examples: **Lambda Labs**, **RunPod**, **Vast.ai**, **TensorDock**, **CoreWeave** (and similar regional providers).

**Hyperscalers** — **AWS** (e.g. g5, p4, p5), **GCP** (A2, A3), **Azure** (NC series). Use **spot / preemptible** instances for long SFT runs when you can checkpoint and tolerate interruption.

**Developer-oriented runners** — Products such as **Modal**, **Beam**, and similar services let you run containerized jobs on cloud GPUs with minimal VM babysitting. Good for scripted training; interactive debugging depends on the product.

**Notebooks and IDE clouds** — **Google Colab** (Pro/Pro+), **Kaggle**, **Lightning Studio**, **Gradient**, etc. Useful for experiments; long jobs, large datasets, and strict reproducibility need extra discipline (exports, versioning, secrets).

**MLOps + tracking** — **Weights & Biases Launch**, **Neptune**, **MLflow** often sit *on top of* SageMaker, Vertex AI, or Azure ML for experiment tracking and artifact storage—not a GPU source by themselves.

**Hugging Face** — **Hub** is ideal for storing datasets, base models, and pushed **adapters**; **training still usually runs on a GPU you rent or own**. Spaces are oriented toward demos and inference, not typical multi-hour Unsloth jobs. Check current HF and partner docs if a guided “train from Hub” flow fits your case.

---

## 3. What this repo needs on the remote side

- **OS**: Linux with **NVIDIA drivers** and a **CUDA stack compatible with your PyTorch wheel** (or use a **Docker image** that already matches PyTorch+CUDA, then `pip install` project deps including Unsloth/TRL).
- **Auth**: **`HF_TOKEN`** for gated models — inject via the provider’s secret/env mechanism; do not commit `.env` or tokens into the image.
- **Data**: Sync prepared dataset dirs (e.g. `server/data/processed/<dataset_id>/sft/train.jsonl`) and keep **`export_manifest.json`** with the run for traceability.
- **Artifacts**: Download **`artifacts/adapter/`**, tokenizer files, `training_run.json`, and checkpoints as needed; run **merge / GGUF export** on the same machine or locally if VRAM allows (see [`ticket_answering_methodology.md`](ticket_answering_methodology.md) and repo `README.md`).

If you hit **VRAM limits** on a smaller remote GPU, the same levers apply as locally: lower **`--max-seq`**, reduce **`--batch`**, increase **`--grad-accum`**, use **`--eval-batch 1`** for eval-only OOMs (see comments in [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)).

---

## 4. Split workflows

| Pattern | Description |
|---------|-------------|
| **Train remote, infer local** | Train LoRA on a large GPU; download adapter; merge or export GGUF on a machine with enough VRAM, or serve merged HF from a host with a suitable GPU. |
| **Train and export remote** | Single VM with enough VRAM for training *and* merge/GGUF export; download only final artifacts. |
| **Spot training** | Use checkpointing and the same `output` / experiment layout so a preempted job can be resumed if your training stack supports it. |

---

## 5. Quick selection guide

| Goal | Reasonable starting point |
|------|---------------------------|
| Cheapest ad hoc GPU time | Spot/on-demand pod on a GPU marketplace; run existing zsh/Python workflow over SSH. |
| Enterprise buckets + IAM | Managed job on AWS/GCP/Azure + object storage for data and artifacts. |
| Minimal VM operations | Containerized job on a developer-focused runner (Modal-style) with secrets for `HF_TOKEN`. |
| Short experiments | Notebook GPU tier; migrate to a dedicated pod once runs exceed free quotas or need stability. |

---

## Related docs

- [`qwen_models.md`](qwen_models.md) — Qwen vs Llama, local VRAM table.
- [`sft_data_flow_and_prompt_contracts.md`](../training/sft_data_flow_and_prompt_contracts.md) — Data flow from `train.jsonl` into SFT.
- [`ticket_answering_methodology.md`](ticket_answering_methodology.md) — Objectives, Approaches A–C, splits, metrics, abstention.
- Repo root **`README.md`** — venv setup and stage overview.
