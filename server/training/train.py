# training/train.py
import argparse
from pathlib import Path

from unsloth import FastLanguageModel  # on M4 Pro → from unsloth_mlx import FastLanguageModel
from datasets import load_dataset
from trl import SFTTrainer
from transformers import TrainingArguments

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="meta-llama/Llama-3.1-8B-Instruct", type=str)
    parser.add_argument("--data", default="data/train.jsonl", type=str)
    parser.add_argument("--output", default="experiments/llama3.1-8b-run1", type=str)
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--epochs", default=1, type=int)
    parser.add_argument("--lr", default=2e-4, type=float)
    parser.add_argument("--batch", default=4, type=int)
    parser.add_argument("--max-seq", default=8192, type=int)
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading model: {args.model}")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq,
        dtype=None,                # auto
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

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="messages",           # expects list of {"role","content"}
        max_seq_length=args.max_seq,
        args=TrainingArguments(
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
        ),
    )

    trainer.train()
    model.save_pretrained(str(output_dir / "adapter"))
    tokenizer.save_pretrained(str(output_dir / "adapter"))

    print(f"Done. Adapter saved to: {output_dir}/adapter")

if __name__ == "__main__":
    main()