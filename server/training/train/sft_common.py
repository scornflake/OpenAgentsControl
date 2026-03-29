"""Shared pieces for SFT training and export (Unsloth + TRL)."""

from __future__ import annotations

import inspect
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from training.train.trl_compat import build_sft_trainer
from training.train.unsloth_compat import (
    BaseLoadMode,
    ensure_hf_tokenizer,
    fast_language_model,
    unsloth_load_kwargs,
)


@dataclass(frozen=True)
class SftScheduleConfig:
    """Hyperparameters that differ between fresh SFT and continue-SFT."""

    warmup_steps: int
    logging_steps: int
    max_steps: int = -1
    weight_decay: float | None = None
    lr_scheduler_type: str | None = None
    load_best_model_at_end: bool | None = None
    eval_steps: int | None = None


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
        if schedule.eval_steps is not None:
            out["eval_strategy"] = "steps"
            out["eval_steps"] = schedule.eval_steps
        else:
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
    enable_thinking: bool = False,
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
        enable_thinking=enable_thinking,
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


def load_adapter_for_export(
    adapter_path: Path,
    max_seq_override: int | None,
    *,
    label: str = "export",
) -> tuple[Any, Any, int]:
    """Load Unsloth model+tokenizer from an adapter dir; resolve ``max_seq`` from ``training_run.json`` if omitted."""
    adapter_path = adapter_path.resolve()
    if not (adapter_path / "adapter_config.json").is_file():
        print(
            f"{label}: adapter_config.json not found in: {adapter_path}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    max_seq = max_seq_override
    base_load_mode: BaseLoadMode = "4bit"
    run_json = adapter_path.parent / "training_run.json"
    if run_json.is_file():
        try:
            data = json.loads(run_json.read_text(encoding="utf-8"))
            if max_seq is None:
                max_seq = int(data.get("max_seq", 2048))
            if data.get("load_precision") is not None and data.get("base_load_mode") is None:
                print(
                    f"{label}: {run_json} has obsolete 'load_precision'; "
                    "use 'base_load_mode' (4bit|non_quantized). Regenerate or edit the manifest.",
                    file=sys.stderr,
                )
                raise SystemExit(1)
            bl = data.get("base_load_mode")
            if bl == "4bit" or bl == "non_quantized":
                base_load_mode = bl
            else:
                print(
                    f"{label}: {run_json} must set 'base_load_mode' to 4bit or non_quantized.",
                    file=sys.stderr,
                )
                raise SystemExit(1)
        except SystemExit:
            raise
        except Exception:
            if max_seq is None:
                max_seq = 2048
    elif max_seq is None:
        max_seq = 2048

    load_kw = unsloth_load_kwargs(base_load_mode)
    print(f"{label}: base_load_mode={base_load_mode}")

    # Unsloth's get_statistics() force-downloads tiny HF repos for telemetry; on slow networks
    # that raises httpx.ReadTimeout and breaks merge/GGUF export. Skip unless already set.
    if "UNSLOTH_DISABLE_STATISTICS" not in os.environ:
        os.environ["UNSLOTH_DISABLE_STATISTICS"] = "1"

    FastLanguageModel = fast_language_model()
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=str(adapter_path),
        max_seq_length=max_seq,
        dtype=None,
        **load_kw,
    )
    return model, tokenizer, max_seq
