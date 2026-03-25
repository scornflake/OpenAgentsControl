# training/train/sft.py — LoRA SFT via Unsloth + TRL (CUDA).
import argparse
import json
from datetime import datetime, timezone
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
    parser.add_argument(
        "--output",
        default="data/experiments/my-exp/artifacts",
        type=str,
        help="Run directory (adapter/, checkpoints/, training_run.json). Use e.g. data/experiments/<exp>/artifacts.",
    )
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--epochs", default=1, type=int)
    parser.add_argument("--lr", default=2e-4, type=float)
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
        help="Microbatch size for validation only; defaults to --batch. Lower if eval OOMs.",
    )
    parser.add_argument("--max-seq", default=8192, type=int)
    args = parser.parse_args()

    from datasets import load_dataset

    from training.train.sft_common import SftScheduleConfig, train_and_save_adapter, training_args_kwargs
    from training.train.unsloth_compat import (
        config_use_bfloat16,
        ensure_hf_like_model_config,
        fast_language_model,
    )

    FastLanguageModel = fast_language_model()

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

    ensure_hf_like_model_config(model)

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

    use_bf16 = config_use_bfloat16(model.config)
    schedule = SftScheduleConfig(
        warmup_steps=10,
        logging_steps=20,
        weight_decay=0.01,
        lr_scheduler_type="linear",
        load_best_model_at_end=False if eval_ds is not None else None,
    )
    ta = training_args_kwargs(
        batch=args.batch,
        grad_accum=args.grad_accum,
        epochs=args.epochs,
        lr=args.lr,
        use_bf16=use_bf16,
        checkpoints_dir=output_dir / "checkpoints",
        schedule=schedule,
        eval_ds=eval_ds,
        eval_batch=args.eval_batch,
    )

    train_and_save_adapter(
        model=model,
        tokenizer=tokenizer,
        model_name_for_tokenizer=args.model,
        train_dataset=dataset,
        eval_dataset=eval_ds,
        training_args_kwargs_dict=ta,
        max_seq_length=args.max_seq,
        output_dir=output_dir,
        resume_from_checkpoint=False,
    )

    manifest = {
        "model": args.model,
        "data": args.data,
        "eval_data": args.eval_data,
        "output": str(output_dir.resolve()),
        "epochs": args.epochs,
        "lr": args.lr,
        "batch": args.batch,
        "grad_accum": args.grad_accum,
        "eval_batch": args.eval_batch,
        "rank": args.rank,
        "max_seq": args.max_seq,
        "finished_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    (output_dir / "training_run.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Done. Adapter saved to: {output_dir}/adapter")


if __name__ == "__main__":
    main()
