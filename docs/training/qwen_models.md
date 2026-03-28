# Qwen3.5 in SFT

LoRA fine-tuning uses **CUDA + Unsloth + TRL** (`python -m training.train sft` from the `server/` tree, typically via [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)). Use the project venv at `server/.venv`.

**Entry points:** [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh) · [`server/training/train/sft.py`](../../server/training/train/sft.py) · Qwen detection / defaults: [`server/training/train/unsloth_compat.py`](../../server/training/train/unsloth_compat.py)

---

## How the trainer treats Qwen3.5

Repo ids matching `qwen3[._-]5` (case-insensitive) are classified as Qwen3.5 in [`unsloth_compat.py`](../../server/training/train/unsloth_compat.py).

| Behavior | Detail |
|----------|--------|
| Default load precision | **bf16** LoRA (Unsloth-style: `load_in_16bit=True`). Non–Qwen3.5 bases default to **4-bit** when `--precision` is omitted. |
| `--precision 4bit` | **Rejected** for Qwen3.5 (`sft.py` exits with an error). |
| Manifest | `artifacts/training_run.json` records `load_precision` so later loads (export, chat, etc.) stay consistent. |

**Continue-SFT:** if `--precision` is omitted and `--prev-adapter` is set, resolution can use the previous run’s `training_run.json` (see `resolve_load_precision` in `unsloth_compat.py`).

[`6-train-sft.zsh`](../../server/6-train-sft.zsh) reads `<experiment>/training_config.yaml` and passes `base_model` as `--model`, along with `dataset_dir`, `approach`, and optional `epochs`, `batch`, `grad_accum`, `max_seq`, `eval_batch`, `precision`, `rank`. **Extra arguments after the experiment directory are appended last** and override YAML (e.g. `--model Qwen/...`, `--batch 2`). Invoking `sft.py` directly, the default `--model` is `meta-llama/Llama-3.1-8B-Instruct`.

**Defaults in `sft.py`:** `--batch 4`, `--grad-accum 2` → effective batch **8**; `--max-seq 4096`. Longer sequences increase memory use.

---

## VRAM (bf16 LoRA, rule of thumb)

Approximate Unsloth-style bf16 LoRA figures; real usage depends on `--max-seq`, microbatch, dataset, and driver overhead.

| Model | ~VRAM | Fits RTX 3090 (24GB)? |
|-------|-------|------------------------|
| Qwen3.5-0.8B | ~3 GB | Yes |
| Qwen3.5-2B | ~5 GB | Yes |
| Qwen3.5-4B | ~10 GB | Yes |
| Qwen3.5-9B | ~22 GB | Yes — tight; prefer smaller `--batch` / `--eval-batch` if needed |
| Qwen3.5-27B | ~56 GB | No (typical single-GPU setup) |

On 24GB, **9B** is the largest listed size that usually fits; **4B** is easier if you want larger microbatches or headroom. If training or eval OOMs, reduce `--batch` and increase `--grad-accum` to keep the same effective batch, and/or set `--eval-batch 1` (see comments in `6-train-sft.zsh`).

---

## Example: stage 6 from `server/`

**9B (tighter — matches script guidance for long context / eval):**

```bash
./6-train-sft.zsh data/experiments/baseline-qwen35-s \
  --model Qwen/Qwen3.5-9B-Instruct \
  --batch 2 --grad-accum 4
```

Effective batch remains 8 (same as `4×2` defaults).

**4B (more headroom — defaults often suffice):**

```bash
./6-train-sft.zsh data/experiments/baseline-qwen35-s \
  --model Qwen/Qwen3.5-4B-Instruct
```

Use the HF id that matches your task (e.g. `-Instruct` variants for chat-style SFT). `baseline-qwen35-s` is only the example experiment path used in repo scripts; your `training_config.yaml` must point at the right `dataset_dir` and `base_model`.

---

## Implementation note

Training uses TRL/Unsloth with a `processing_class` that may be a tokenizer or a processor (e.g. Qwen VL processors); see [`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py).
