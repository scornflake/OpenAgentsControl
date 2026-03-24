# Apple Silicon (MLX) training and memory

This document explains **how supervised fine-tuning (SFT) runs on macOS** when CUDA Unsloth is unavailable, **why Metal can report out-of-memory even on large unified RAM**, and **what each tunable parameter does** in that path.

Related code:

- Backend selection and MLX trainer construction: [`server/training/train/trl_compat.py`](../../server/training/train/trl_compat.py)
- CLI entry points: [`server/training/train/sft.py`](../../server/training/train/sft.py), [`server/training/train/continue_sft.py`](../../server/training/train/continue_sft.py)
- Unsloth vs `unsloth_mlx`: [`server/training/train/unsloth_compat.py`](../../server/training/train/unsloth_compat.py)
- Stage 6 wrapper: [`server/6-train-sft.zsh`](../../server/6-train-sft.zsh)

General training objective and metrics: [original_training_function.md](original_training_function.md).

---

## 1. Two backends: TRL (PyTorch/CUDA) vs MLX-Tune (Apple)

`build_sft_trainer` in `trl_compat.py` chooses a backend **by import availability**:

- If `import unsloth` succeeds, training uses **Hugging Face TRL** (`SFTTrainer`) with the CUDA Unsloth stack—typical for Linux + NVIDIA GPUs.
- If `unsloth` is **not** installed (common on Mac), training uses **`mlx_tune.SFTTrainer`** with models loaded via **`unsloth_mlx.FastLanguageModel`**.

There is no separate flag: the same CLI (`python -m training.train sft`, `continue-sft`) and the same **Hugging Face–style** training arguments are **mapped** into MLX-Tune’s `SFTConfig` when the MLX path is active. Defaults in `sft.py` / `continue_sft.py` were chosen to be reasonable for both stacks, but **memory behavior differs**; the CUDA machine is not constrained by Metal the same way.

---

## 2. Unified memory and why “64GB RAM” is not a guarantee

Apple Silicon uses **unified memory**: CPU, GPU (Metal), and other accelerators **share one physical pool**. That helps avoid slow PCIe copies and allows large models that would not fit in a discrete GPU’s VRAM alone.

However:

1. **The Metal GPU still submits work in command buffers.** Kernels allocate **device-accessible** memory for activations, temporaries, and graph state for the **current step** (and sometimes overlapping work). If a single forward/backward (or eval pass) requires a **spike** larger than what the driver/allocator can satisfy for that submission, you get a **Metal** failure such as:
   - `kIOGPUCommandBufferCallbackErrorOutOfMemory`
   - surfacing as `std::runtime_error: [METAL] Command buffer execution failed: Insufficient Memory`

2. **System RAM can look mostly free** in Activity Monitor while Metal still fails: the limit is not “did we use every gigabyte of 64GB?” but **whether this particular kernel batch + sequence length + batch size fits the allocator’s constraints** for GPU work. Fragmentation and peak transient usage matter.

3. **Validation is often the spike.** Training may use gradient accumulation and a steady microbatch; **eval** often runs forward-only but can still **batch** examples to `per_device_eval_batch_size`. A long **max sequence length** plus a **large eval microbatch** produces a large activation footprint **once per epoch**—exactly when logs show a long “Val took …s” line before a crash.

So the issue is **fixable by tuning** (smaller microbatches, shorter context, or fewer simultaneous long sequences), not a hard “Mac cannot train this model” ceiling in general.

---

## 3. How this repo maps arguments to MLX-Tune

When `_is_mlx_training_backend()` is true, `build_sft_trainer` calls `_build_mlx_sft_trainer`, which:

1. Resolves an experiment output directory and creates `<output>/mlx` (MLX-Tune checkpoints/logs) and `<output>/adapter` (LoRA adapter weights).
2. Builds **`mlx_tune.sft_trainer.SFTConfig`** (`MLXSFTConfig` in code) with fields aligned to our `training_args_kwargs` dict.
3. Instantiates **`mlx_tune.sft_trainer.SFTTrainer`** with `use_native_training=True` in the config (MLX-native training path inside MLX-Tune).

The following table ties **CLI / Python arguments** to **behavior** and **memory impact** on the MLX path.

| Parameter | Source | Role under MLX | Memory notes |
|-----------|--------|----------------|--------------|
| `--max-seq` | `sft.py`, `continue_sft.py` | Upper bound on **tokenized sequence length** for packing/c truncation (`max_seq_length` in `MLXSFTConfig` and trainer). | **Dominant lever.** Activations and attention-related state scale roughly with sequence length (and model width). Long examples padded/truncated to this cap dominate peak usage. |
| `--batch` | `per_device_train_batch_size` | **Microbatch size** for training: number of examples processed together before gradient accumulation divides. | Linear in batch for many per-step tensors. Increasing batch raises peak **unless** offset by shorter sequences or accumulation. |
| `--grad-accum` | `gradient_accumulation_steps` | Number of microbatches **averaged** before an optimizer step. | **Does not** multiply peak memory like batch size in the same way: steps are usually sequential. Increases **effective batch** = `batch × grad-accum` for optimizer statistics while keeping microbatch smaller. |
| `--eval-batch` | `per_device_eval_batch_size` | Microbatch for **validation only**; defaults to `--batch` if omitted. | Use **`1`** when eval OOMs but train does not. Eval does not need large microbatches for correctness of logged loss. |
| `--epochs` | `num_train_epochs` | Full passes over the training dataset. | Indirectly affects total time, not peak memory per step. |
| Learning rate, warmup, scheduler | `learning_rate`, `warmup_steps`, `lr_scheduler_type` | Standard optimization schedule in MLX-Tune. | No meaningful direct memory effect. |
| `fp16` / `bf16` | From model config via `config_use_bfloat16` | Precision flags passed into `MLXSFTConfig`. | Can reduce activation and weight memory versus FP32; actual dtype behavior follows MLX-Tune + model defaults. |
| `optim` (e.g. `adamw_8bit`) | `training_args_kwargs["optim"]` | Optimizer identifier forwarded to MLX-Tune. | May map to an MLX or quantized optimizer implementation depending on MLX-Tune version; affects **optimizer state** size, not usually the main spike next to activations at long context. |
| LoRA `--rank` | `get_peft_model(...)` | Low-rank adapter size. | Adds trainable parameters and optimizer state; usually secondary to **sequence length × batch** for peak activation memory. |

**Effective batch size** (for how many examples influence one optimizer update on average):

\[
\text{effective batch} \approx \texttt{batch} \times \texttt{grad-accum}
\]

Example: `--batch 2 --grad-accum 4` matches the effective update size of `--batch 4 --grad-accum 2` but **halves** the training microbatch peak.

---

## 4. Why defaults are what they are

These defaults live in `sft.py` / `continue_sft.py` and are **not MLX-specific**; they are a compromise for small CUDA GPUs and for Mac without requiring every user to pass dozens of flags.

| Default | Value | Rationale |
|---------|--------|-----------|
| `--max-seq` | `8192` | Common cap for long-context chat models; allows long tickets in one example. **Raises MLX memory pressure**; lower if OOM (e.g. 4096). |
| `--batch` | `4` | Reasonable throughput on many setups; **too high for MLX + 8k + eval** on some Macs. |
| `--grad-accum` | `2` | Doubles effective batch without doubling microbatch vs `grad-accum 1`; paired with `batch 4` → effective 8. |
| `--eval-batch` | (unset → same as `--batch`) | Simplest behavior match to training. **Override to `1`** when Metal OOM happens after validation starts. |
| `load_in_4bit` | `True` in `from_pretrained` | Smaller base weights in memory; standard for LoRA fine-tuning in this stack. |

When you hit Metal OOM, **prefer changing microbatch and eval batch before blaming total RAM**: unified memory is large, but **per-step peak** is what matters.

---

## 5. Practical tuning order (MLX)

1. **`--eval-batch 1`** — If the crash happens right after or during “Val …”, reduce eval microbatch first; training stays unchanged.
2. **Reduce `--batch` and increase `--grad-accum`** to preserve approximate effective batch (e.g. `batch 2`, `grad-accum 4` vs `batch 4`, `grad-accum 2`).
3. **Lower `--max-seq`** (e.g. 4096 or 2048) if examples do not need full 8k context.
4. **Shorten or split long training lines** in JSONL so fewer rows sit near the cap (warnings like “longest sentence … will be truncated” hint at this).
5. **Reduce `--rank`** only if adapter/optimizer state is suspected; usually step (1)–(3) are enough.

Example using the stage-6 script:

```bash
./6-train-sft.zsh data/experiments/my-exp --eval-batch 1 --batch 2 --grad-accum 4 --max-seq 4096
```

---

## 6. Artifacts and logs

- MLX-Tune writes under **`<output>/mlx/`** (per `_build_mlx_sft_trainer`).
- Final LoRA adapter is saved under **`<output>/adapter/`** by the training scripts after `train()`.
- `sft.py` writes **`training_run.json`** with `batch`, `grad_accum`, `eval_batch`, `max_seq`, etc., for reproducibility.

---

## 7. Secondary symptoms

A **Python `resource_tracker` semaphore warning** at process exit often appears when a worker or subprocess aborts uncleanly after a hard GPU failure. Treat it as **cleanup noise**; fix the Metal OOM, not the semaphore warning in isolation.

---

## 8. When to use Linux + CUDA instead

If you **must** train at **very long context** and **large microbatch** with minimal wall-clock pain, a **CUDA** box with Unsloth + TRL may be more predictable than tuning MLX for every run. The repo supports the same CLI; only the backend branch changes.
