# training/train/continue_sft.py — resume LoRA training on new + optional replay data.
# MLX memory tuning: docs/training/mlx_memory.md

import argparse
import inspect
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Continue LoRA SFT from a previous adapter.")
    parser.add_argument("--base-model", default="meta-llama/Llama-3.1-8B-Instruct", type=str)
    parser.add_argument("--prev-adapter", required=True, type=str, help="Path to previous adapter folder")
    parser.add_argument(
        "--new-data",
        required=True,
        type=str,
        help="New training JSONL, e.g. data/experiments/<exp>/sft/train.jsonl",
    )
    parser.add_argument(
        "--replay",
        default=None,
        type=str,
        help="Optional second JSONL concatenated with new-data when this path exists (replay buffer)",
    )
    parser.add_argument(
        "--eval-data",
        default=None,
        type=str,
        help="Optional validation JSONL (same schema as --new-data)",
    )
    parser.add_argument("--output", required=True, type=str)
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--epochs", default=1, type=int)
    parser.add_argument("--lr", default=5e-5, type=float)  # lower for continued training
    parser.add_argument("--batch", default=4, type=int)
    parser.add_argument(
        "--grad-accum",
        default=2,
        type=int,
        help="Gradient accumulation steps (effective batch = batch × this).",
    )
    parser.add_argument(
        "--eval-batch",
        default=None,
        type=int,
        help="Microbatch size for validation only; defaults to --batch. Use 1 on Apple MLX if eval OOMs.",
    )
    parser.add_argument("--max-seq", default=8192, type=int)
    args = parser.parse_args()

    from datasets import load_dataset, concatenate_datasets

    from training.train.trl_compat import build_sft_trainer
    from training.train.unsloth_compat import (
        config_use_bfloat16,
        ensure_hf_like_model_config,
        ensure_hf_tokenizer,
        fast_language_model,
    )

    FastLanguageModel = fast_language_model()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=args.max_seq,
        dtype=None,
        load_in_4bit=True,
    )

    model = FastLanguageModel.from_pretrained(
        model_name=str(Path(args.prev_adapter)),
        max_seq_length=args.max_seq,
        dtype=None,
        load_in_4bit=True,
        is_trainable=True,
    )

    model = FastLanguageModel.get_peft_model(
        model,
        r=args.rank,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=args.rank,
        lora_dropout=0.05,
    )

    ensure_hf_like_model_config(model)

    ds_new = load_dataset("json", data_files=args.new_data, split="train")
    replay_path = Path(args.replay) if args.replay else None
    ds_replay = (
        load_dataset("json", data_files=str(replay_path), split="train")
        if replay_path is not None and replay_path.is_file()
        else None
    )

    if ds_replay:
        dataset = concatenate_datasets([ds_new, ds_replay]).shuffle(seed=42)
    else:
        dataset = ds_new

    eval_ds = None
    if args.eval_data:
        ep = Path(args.eval_data)
        if ep.is_file():
            eval_ds = load_dataset("json", data_files=str(ep), split="train")

    use_bf16 = config_use_bfloat16(model.config)
    training_args_kwargs: dict = dict(
        per_device_train_batch_size=args.batch,
        gradient_accumulation_steps=args.grad_accum,
        warmup_steps=5,
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        fp16=not use_bf16,
        bf16=use_bf16,
        logging_steps=10,
        optim="adamw_8bit",
        output_dir=str(output_dir / "checkpoints"),
        save_strategy="epoch",
        report_to="none",
    )
    if eval_ds is not None:
        training_args_kwargs["eval_strategy"] = "epoch"
        training_args_kwargs["per_device_eval_batch_size"] = (
            args.eval_batch if args.eval_batch is not None else args.batch
        )

    trainer = build_sft_trainer(
        model=model,
        tokenizer=tokenizer,
        model_name_for_tokenizer=args.base_model,
        train_dataset=dataset,
        eval_dataset=eval_ds,
        training_args_kwargs=training_args_kwargs,
        max_seq_length=args.max_seq,
        dataset_text_field="messages",
        experiment_output_dir=output_dir,
    )

    train_kw: dict = {}
    if "resume_from_checkpoint" in inspect.signature(trainer.train).parameters:
        train_kw["resume_from_checkpoint"] = True
    trainer.train(**train_kw)
    model.save_pretrained(str(output_dir / "adapter"))
    ensure_hf_tokenizer(args.base_model, tokenizer).save_pretrained(str(output_dir / "adapter"))

    print(f"Continued training saved to: {output_dir}/adapter")


if __name__ == "__main__":
    main()
