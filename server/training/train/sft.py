# training/train/sft.py — LoRA SFT via Unsloth + TRL
import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Supervised fine-tuning (LoRA) on messages JSONL.")
    parser.add_argument("--model", default="meta-llama/Llama-3.1-8B-Instruct", type=str)
    parser.add_argument(
        "--data",
        required=True,
        type=str,
        help="Training JSONL (messages field), e.g. data/experiments/<exp>/sft/train.jsonl",
    )
    parser.add_argument(
        "--eval-data",
        default=None,
        type=str,
        help="Optional validation JSONL for eval loss / perplexity (same schema as --data)",
    )
    parser.add_argument("--output", default="experiments/llama3.1-8b-run1", type=str)
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--epochs", default=1, type=int)
    parser.add_argument("--lr", default=2e-4, type=float)
    parser.add_argument("--batch", default=4, type=int)
    parser.add_argument("--max-seq", default=8192, type=int)
    args = parser.parse_args()

    from datasets import load_dataset
    from trl import SFTTrainer
    from transformers import TrainingArguments
    from unsloth import FastLanguageModel  # on M4 Pro → from unsloth_mlx import FastLanguageModel

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading model: {args.model}")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq,
        dtype=None,  # auto
        load_in_4bit=True,
    )

    model = FastLanguageModel.get_peft_model(
        model,
        r=args.rank,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=args.rank,
        lora_dropout=0.05,
        bias="none",
        use_gradient_checkpointing="unsloth",
    )

    dataset = load_dataset("json", data_files=args.data, split="train")

    eval_ds = None
    eval_path = args.eval_data
    if eval_path:
        ep = Path(eval_path)
        if ep.is_file():
            eval_ds = load_dataset("json", data_files=str(ep), split="train")
            print(f"Validation: {ep} ({eval_ds.num_rows} rows)")
        else:
            print(f"Warning: --eval-data not found, skipping eval: {ep}")

    training_args_kwargs: dict = dict(
        per_device_train_batch_size=args.batch,
        gradient_accumulation_steps=2,
        warmup_steps=10,
        max_steps=-1,
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        fp16=not model.config.use_bfloat16,
        bf16=model.config.use_bfloat16,
        logging_steps=20,
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="linear",
        output_dir=str(output_dir / "checkpoints"),
        save_strategy="epoch",
        report_to="none",
    )
    if eval_ds is not None:
        training_args_kwargs["eval_strategy"] = "epoch"
        training_args_kwargs["per_device_eval_batch_size"] = args.batch
        training_args_kwargs["load_best_model_at_end"] = False

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        eval_dataset=eval_ds,
        dataset_text_field="messages",
        max_seq_length=args.max_seq,
        args=TrainingArguments(**training_args_kwargs),
    )

    trainer.train()
    model.save_pretrained(str(output_dir / "adapter"))
    tokenizer.save_pretrained(str(output_dir / "adapter"))

    print(f"Done. Adapter saved to: {output_dir}/adapter")


if __name__ == "__main__":
    main()
