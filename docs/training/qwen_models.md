# Training with Qwen3.5 models

## Training stack

Fine-tuning uses **CUDA + Unsloth + TRL** in the project venv (see repo `README.md` for setup). There is **no** Apple Silicon MLX training path in this repository—use **WSL2** (Windows) or Linux with an NVIDIA GPU.

---

This document covers using Qwen3.5 as a base model instead of the default `meta-llama/Llama-3.1-8B-Instruct`, including VRAM requirements, recommended settings for a 24GB GPU (e.g. RTX 3090), and why Qwen3.5 is a strong choice for this task.

Related:

- Stage 6 wrapper: [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)
- CLI entry point: [`server/training/train/sft.py`](../../server/training/train/sft.py)

---

## 1. What is Qwen3.5?

Qwen3.5 is Alibaba's third-generation language model series (released mid-2025), succeeding Qwen2.5. Key improvements relevant to fine-tuning:

- **Native 262,144-token context window** — well beyond Llama 3.1's 128K
- **Stronger base benchmarks** at equivalent parameter counts vs Llama 3.1
- **Full Unsloth support** — the CUDA/Unsloth path in this repo works without any code changes
- **Dense small variants** suitable for a 24GB GPU: 0.8B, 2B, **4B**, **9B**

The experiment naming convention `baseline-qwen35-s` refers to the *data pipeline*, not the base model. The base model is set via `--model`; the default in `sft.py` remains `meta-llama/Llama-3.1-8B-Instruct` unless overridden.

---

## 2. VRAM requirements on CUDA (Unsloth, bf16 LoRA)

These figures are from Unsloth's documentation for bf16 LoRA fine-tuning:

| Model | VRAM (bf16 LoRA) | Fits on RTX 3090 (24GB)? |
|---|---|---|
| Qwen3.5-0.8B | ~3 GB | Yes — lots of headroom |
| Qwen3.5-2B | ~5 GB | Yes |
| Qwen3.5-4B | ~10 GB | Yes — comfortable, room for large batch |
| Qwen3.5-9B | ~22 GB | Yes — tight, needs reduced batch |
| Qwen3.5-27B | ~56 GB | No |

**Qwen3.5-9B** is the recommended choice for a 3090: it's the most capable model that fits, and the 2GB headroom is enough for batch size 1–2 with gradient accumulation.

**Qwen3.5-4B** is a good alternative if you want faster iteration or larger batches without memory pressure.

---

## 3. Recommended stage 6 commands

### Qwen3.5-9B on RTX 3090 (tight fit — reduced batch)

```bash
./6-train-sft.zsh data/experiments/baseline-qwen35-s \
  --model Qwen/Qwen3.5-9B-Instruct \
  --batch 2 --grad-accum 4
```

Effective batch size: 8 (same as defaults). The reduced microbatch keeps peak activation memory within 24GB.

If you still hit OOM, drop to `--batch 1 --grad-accum 8`.

### Qwen3.5-4B on RTX 3090 (comfortable)

```bash
./6-train-sft.zsh data/experiments/baseline-qwen35-s \
  --model Qwen/Qwen3.5-4B-Instruct \
  --batch 4 --grad-accum 2
```

Default batch settings work fine. You could push `--batch 8` if you want higher throughput.

---

## 4. Base model and load precision

Training uses Unsloth + TRL (`SFTConfig` + `processing_class` in [`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py)). Pass `--model` with a Qwen3.5 Hugging Face id (e.g. `Qwen/Qwen3.5-9B-Instruct`) like in the commands above.

**Load precision:** [`server/training/train/sft.py`](../../server/training/train/sft.py) supports `--precision {4bit,bf16}`. If you omit it, **Qwen3.5 defaults to bf16** (aligned with Unsloth’s bf16 LoRA guidance and the VRAM table in §2). Other bases default to 4-bit. **Explicit `--precision 4bit` is rejected for Qwen3.5** (QLoRA is not recommended on that family). The manifest `training_run.json` records `load_precision` so export steps reload the adapter consistently.
