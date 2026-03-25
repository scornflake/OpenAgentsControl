"""Shared pieces for ``sft`` and ``continue_sft`` CLIs (Unsloth + TRL)."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from training.train.trl_compat import build_sft_trainer
from training.train.unsloth_compat import ensure_hf_tokenizer


@dataclass(frozen=True)
class SftScheduleConfig:
    """Hyperparameters that differ between fresh SFT and continue-SFT."""

    warmup_steps: int
    logging_steps: int
    max_steps: int = -1
    weight_decay: float | None = None
    lr_scheduler_type: str | None = None
    load_best_model_at_end: bool | None = None


def training_args_kwargs(
    *,
    batch: int,
    grad_accum: int,
    epochs: int,
    lr: float,
    use_bf16: bool,
    checkpoints_dir: Path,
    schedule: SftScheduleConfig,
    eval_ds: Any,
    eval_batch: int | None,
) -> dict[str, Any]:
    out: dict[str, Any] = dict(
        per_device_train_batch_size=batch,
        gradient_accumulation_steps=grad_accum,
        warmup_steps=schedule.warmup_steps,
        max_steps=schedule.max_steps,
        num_train_epochs=epochs,
        learning_rate=lr,
        fp16=not use_bf16,
        bf16=use_bf16,
        logging_steps=schedule.logging_steps,
        optim="adamw_8bit",
        output_dir=str(checkpoints_dir),
        save_strategy="epoch",
        report_to="none",
    )
    if schedule.weight_decay is not None:
        out["weight_decay"] = schedule.weight_decay
    if schedule.lr_scheduler_type is not None:
        out["lr_scheduler_type"] = schedule.lr_scheduler_type
    if eval_ds is not None:
        out["eval_strategy"] = "epoch"
        out["per_device_eval_batch_size"] = eval_batch if eval_batch is not None else batch
        if schedule.load_best_model_at_end is not None:
            out["load_best_model_at_end"] = schedule.load_best_model_at_end
    return out


def train_and_save_adapter(
    *,
    model: Any,
    tokenizer: Any,
    model_name_for_tokenizer: str,
    train_dataset: Any,
    eval_dataset: Any,
    training_args_kwargs_dict: dict[str, Any],
    max_seq_length: int,
    output_dir: Path,
    resume_from_checkpoint: bool = False,
) -> Any:
    trainer = build_sft_trainer(
        model=model,
        tokenizer=tokenizer,
        model_name_for_tokenizer=model_name_for_tokenizer,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        training_args_kwargs=training_args_kwargs_dict,
        max_seq_length=max_seq_length,
        dataset_text_field="messages",
    )
    train_kw: dict[str, Any] = {}
    if resume_from_checkpoint and "resume_from_checkpoint" in inspect.signature(trainer.train).parameters:
        train_kw["resume_from_checkpoint"] = True
    trainer.train(**train_kw)
    adapter = output_dir / "adapter"
    adapter.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(adapter))
    ensure_hf_tokenizer(model_name_for_tokenizer, tokenizer).save_pretrained(str(adapter))
    return trainer
