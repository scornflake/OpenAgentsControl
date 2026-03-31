# Qwen3.5 in SFT

LoRA fine-tuning uses **CUDA + Unsloth + TRL** (`python -m training.train sft` from the `server/` tree, typically via [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)). Use the project venv at `server/.venv`.

**Entry points:** [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh) · [`server/training/train/sft.py`](../../server/training/train/sft.py) · Qwen detection / defaults: [`server/training/train/unsloth_compat.py`](../../server/training/train/unsloth_compat.py)

**See also (load vs training numerics):** [AMP](terms.md#amp--automatic-mixed-precision) · [Base load vs training AMP](terms.md#base-load-vs-training-amp) · [GGUF export `--quant`](terms.md#gguf-export-quantization-stage-7) in [`docs/training/terms.md`](terms.md).

---

## Default `base_load_mode` when omitted

[`infer_default_base_load_mode`](../../server/training/train/unsloth_compat.py) applies when you do not pass `--base-load` / YAML `base_load` and there is no prior run manifest to read (see **Continue-SFT** below).

| Condition on `--model` / `base_model` (HF id) | Default | Rationale |
|-----------------------------------------------|---------|-----------|
| Matches **Qwen3.5** (`qwen3[._-]5`, case-insensitive) | `non_quantized` | 4-bit **base load** for Qwen3.5 is unsupported here; default avoids that path. |
| Any other model (e.g. Llama 3.1, Mistral) | `4bit` | Saves VRAM when the user omits an explicit base load mode. |

Override with **`--base-load`** or **`base_load`** in `training_config.yaml` when you need a different mode.

---

## How the trainer treats Qwen3.5

Repo ids matching `qwen3[._-]5` (case-insensitive) are classified as Qwen3.5 in [`unsloth_compat.py`](../../server/training/train/unsloth_compat.py).

| Behavior | Detail |
|----------|--------|
| Default **base load** (`--base-load` omitted) | Resolved load mode **`non_quantized`** — meaning **non–4-bit** base load (`load_in_4bit=False`, `load_in_16bit=True` in Unsloth), **not** a promise that every tensor is `torch.bfloat16`. Training **AMP** (bf16 vs fp16 in `TrainingArguments`) is chosen separately from the model config ([`config_use_bfloat16`](../../server/training/train/unsloth_compat.py)). Non–Qwen3.5 bases default to **4-bit** load when `--base-load` is omitted. |
| `--base-load 4bit` | **Rejected** for Qwen3.5 (`sft.py` exits with an error). |
| Manifest | `artifacts/training_run.json` records `base_load_mode` (4bit or non_quantized) so later loads (export, chat, etc.) stay consistent. |

**Continue-SFT:** if `--base-load` is omitted and `--prev-adapter` is set, resolution can use the previous run’s `training_run.json` (see `resolve_base_load_mode` in `unsloth_compat.py`).

[`6-train-sft.zsh`](../../server/6-train-sft.zsh) reads `<experiment>/training_config.yaml` and passes `base_model` as `--model`, along with `dataset_dir`, `approach`, and optional `epochs`, `batch`, `grad_accum`, `max_seq`, `eval_batch`, `base_load`, `rank`. **Extra arguments after the experiment directory are appended last** and override YAML (e.g. `--model Qwen/...`, `--batch 2`). Invoking `sft.py` directly, the default `--model` is `meta-llama/Llama-3.1-8B-Instruct`.

**Defaults in `sft.py`:** `--batch 4`, `--grad-accum 2` → effective batch **8**; `--max-seq 4096`; `--enable-thinking` defaults to **false**. Longer sequences increase memory use.

---

## `enable_thinking`

`training_config.yaml` can set:

```yaml
enable_thinking: false
```

This is a **behavior intent** option, not a separate training mode. In this repo it is threaded through:

- **Stage 6 / SFT**: chat templating for token-length filtering and TRL `text` construction
- **Stage 9 / chat**: local HF chat prompt rendering
- **Stage 10 / evaluate**: local generation from `artifacts/merged-hf/` (OpenAI-compatible endpoints are used only for the judge)

Local tokenizer-backed flows decide transport in code: they try passing `enable_thinking` directly to `tokenizer.apply_chat_template(...)` and fall back to plain templating if that tokenizer does not support the kwarg. OpenAI-compatible endpoint flows keep their request-shape choice in endpoint/request code rather than in `training_config.yaml`.

For ticket-reply SFT, the default should usually stay **false** because gold `assistant_target` text is plain customer-visible prose, not reasoning traces. Current Qwen3.5 experiment configs set the key explicitly so the behavior is visible and reproducible.

When `enable_thinking` is **false**, **stage 9** local HF chat also strips well-formed `<think>`…`</think>` spans from the decoded assistant reply (the template may still open a thinking region; this is display-only cleanup). It does not change training exports.

Optional **`chat_system_message_extra`** in `training_config.yaml` appends inference-only text to the stage 9 HF system message after the exported system prompt (see `data/experiments/README.md`).

---

## VRAM (rule of thumb, non–4-bit Qwen3.5 LoRA)

Approximate Unsloth-style figures for the default Qwen3.5 path (non-quantized base load + LoRA); real usage depends on `--max-seq`, microbatch, dataset, and driver overhead.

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
