"""SFT trainer selection: TRL (PyTorch / CUDA Unsloth) vs ``mlx_tune`` (Apple MLX).

If ``import unsloth`` succeeds, we use Hugging Face TRL's ``SFTTrainer`` (typical Linux + CUDA).

If ``unsloth`` is missing (common on macOS), we build ``mlx_tune.sft_trainer.SFTTrainer`` instead.
The same ``training_args_kwargs`` dict is translated into ``mlx_tune``'s ``SFTConfig``; see
``_build_mlx_sft_trainer`` for the field mapping.

Memory on Apple Silicon: peak usage is driven by **max sequence length**, **train microbatch**
(``per_device_train_batch_size``), and **eval microbatch** (``per_device_eval_batch_size``).
``gradient_accumulation_steps`` increases effective batch size without multiplying peak memory
like larger microbatch. Metal may raise ``Insufficient Memory`` on a command buffer even when
system RAM looks free—see ``docs/training/mlx_memory.md``.
"""

from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any

from training.train.unsloth_compat import ensure_hf_tokenizer


def _is_mlx_training_backend() -> bool:
    """True when ``unsloth`` (CUDA) is unavailable and we use ``unsloth_mlx`` / MLX-Tune."""
    try:
        import unsloth  # noqa: F401

        return False
    except ImportError:
        return True


def build_sft_trainer(
    *,
    model: Any,
    tokenizer: Any,
    model_name_for_tokenizer: str,
    train_dataset: Any,
    eval_dataset: Any,
    training_args_kwargs: dict,
    max_seq_length: int,
    dataset_text_field: str = "messages",
    experiment_output_dir: Path | None = None,
) -> Any:
    if _is_mlx_training_backend():
        return _build_mlx_sft_trainer(
            model=model,
            tokenizer=tokenizer,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            training_args_kwargs=training_args_kwargs,
            max_seq_length=max_seq_length,
            dataset_text_field=dataset_text_field,
            experiment_output_dir=experiment_output_dir,
        )

    hf_tok = ensure_hf_tokenizer(model_name_for_tokenizer, tokenizer)
    from trl import SFTTrainer
    from transformers import TrainingArguments

    if "processing_class" in inspect.signature(SFTTrainer.__init__).parameters:
        from trl import SFTConfig

        # Unsloth requires an explicit formatting_func when the dataset field is a list of
        # message dicts (chat format).  Apply the tokenizer's chat template here so Unsloth
        # receives fully-formatted strings rather than raw dicts.
        # NOTE: Unsloth probes with a single example (next(iter(dataset))), so examples[field]
        # is a bare message list in that case; during batch mapping it's a list-of-lists.
        _field = dataset_text_field

        def formatting_func(examples: dict) -> list[str]:
            msgs = examples[_field]
            if msgs and isinstance(msgs[0], dict):
                # Single example probe: msgs is the bare conversation list; wrap result in list
                return [hf_tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)]
            # Batch: msgs is a list of conversations
            return [
                hf_tok.apply_chat_template(m, tokenize=False, add_generation_prompt=False)
                for m in msgs
            ]

        sft_args = SFTConfig(
            **training_args_kwargs,
            max_length=max_seq_length,
        )
        return SFTTrainer(
            model=model,
            processing_class=hf_tok,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            args=sft_args,
            formatting_func=formatting_func,
        )
    return SFTTrainer(
        model=model,
        tokenizer=hf_tok,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        dataset_text_field=dataset_text_field,
        max_seq_length=max_seq_length,
        args=TrainingArguments(**training_args_kwargs),
    )


def _build_mlx_sft_trainer(
    *,
    model: Any,
    tokenizer: Any,
    train_dataset: Any,
    eval_dataset: Any,
    training_args_kwargs: dict,
    max_seq_length: int,
    dataset_text_field: str,
    experiment_output_dir: Path | None,
) -> Any:
    """Build ``mlx_tune.SFTTrainer`` (TRL is PyTorch-only).

    Maps Hugging Face-style keys from ``training_args_kwargs`` onto ``MLXSFTConfig``:

    - ``per_device_train_batch_size`` → train microbatch (peak memory ∝ this × seq length).
    - ``per_device_eval_batch_size`` → eval-only microbatch; defaults to train batch if absent.
      Use a smaller eval batch on MLX when validation OOMs while training fits.
    - ``gradient_accumulation_steps`` → optimizer steps after N microbatches; effective batch
      is ``train_batch × grad_accum`` without the same peak-memory cost as ``train_batch × N``.
    - ``max_seq_length`` (constructor + config) → token cap for packed sequences; dominant
      memory lever for long-context runs.
    - ``fp16`` / ``bf16`` → passed through for MLX-Tune training precision.
    - ``optim``, ``weight_decay``, ``learning_rate``, schedulers → optimizer behavior.

    Paths: ``experiment_output_dir/mlx`` holds MLX-Tune outputs; ``experiment_output_dir/adapter``
    is passed as ``adapter_path`` for saved LoRA weights. ``use_native_training=True`` selects
    MLX-Tune's native training path.

    See ``docs/training/mlx_memory.md`` for Metal OOM tuning.
    """
    from mlx_tune.sft_trainer import SFTConfig as MLXSFTConfig
    from mlx_tune.sft_trainer import SFTTrainer as MLXSFTTrainer

    ta = training_args_kwargs
    bs = ta["per_device_train_batch_size"]
    gacc = ta.get("gradient_accumulation_steps", 1)
    epochs = ta["num_train_epochs"]
    max_steps = ta.get("max_steps", -1)

    n = len(train_dataset) if hasattr(train_dataset, "__len__") else 1000
    steps_per_epoch = max(1, n // max(bs * gacc, 1))
    save_steps = steps_per_epoch if ta.get("save_strategy") == "epoch" else ta.get("save_steps", max(100, steps_per_epoch))

    out = experiment_output_dir
    if out is None:
        out = Path(ta.get("output_dir", ".")).resolve()
        if out.name == "checkpoints":
            out = out.parent
    mlx_data_dir = out / "mlx"
    mlx_data_dir.mkdir(parents=True, exist_ok=True)

    adapter_dir = out / "adapter"
    adapter_dir.mkdir(parents=True, exist_ok=True)

    mlx_cfg = MLXSFTConfig(
        output_dir=str(mlx_data_dir),
        per_device_train_batch_size=bs,
        per_device_eval_batch_size=ta.get("per_device_eval_batch_size", bs),
        gradient_accumulation_steps=gacc,
        learning_rate=ta["learning_rate"],
        lr_scheduler_type=ta.get("lr_scheduler_type", "linear"),
        warmup_steps=ta.get("warmup_steps", 10),
        num_train_epochs=epochs,
        max_steps=max_steps,
        logging_steps=ta.get("logging_steps", 20),
        save_steps=save_steps,
        fp16=ta.get("fp16", False),
        bf16=ta.get("bf16", False),
        optim=ta.get("optim", "adamw"),
        weight_decay=ta.get("weight_decay", 0.01),
        max_seq_length=max_seq_length,
        dataset_text_field=dataset_text_field,
        use_native_training=True,
    )

    return MLXSFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        args=mlx_cfg,
        max_seq_length=max_seq_length,
        dataset_text_field=dataset_text_field,
        output_dir=str(mlx_data_dir),
        adapter_path=str(adapter_dir.resolve()),
    )
