# Training hardware

This project no longer includes an Apple Silicon / MLX training path. **LoRA SFT** uses **Unsloth + TRL** on **Linux with NVIDIA CUDA** (the primary workflow is **WSL2** on Windows—see [README](../../README.md) and `.cursor/rules` for shell/path notes).

If you need local training, use a CUDA-capable machine or cloud GPU; the CLI is unchanged: `python -m training.train sft` and `./6-train-sft.zsh` from `server/`.
