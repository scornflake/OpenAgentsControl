# training/continue_train.py
# Almost identical to train.py — just different defaults + resume logic

import argparse
from pathlib import Path

from unsloth import FastLanguageModel
from datasets import load_dataset, concatenate_datasets
from trl import SFTTrainer
from transformers import TrainingArguments

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-model", default="meta-llama/Llama-3.1-8B-Instruct", type=str)
    parser.add_argument("--prev-adapter", required=True, type=str, help="Path to previous adapter folder")
    parser.add_argument("--new-data", default="data/train.jsonl", type=str)
    parser.add_argument("--replay", default="data/replay_buffer.jsonl", type=str)
    parser.add_argument("--output", required=True, type=str)
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--epochs", default=1, type=int)
    parser.add_argument("--lr", default=5e-5, type=float)   # lower for continued training
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=8192,
        dtype=None,
        load_in_4bit=True,
    )

    # Load previous LoRA
    model = FastLanguageModel.from_pretrained(
        model_name=str(Path(args.prev_adapter)),
        max_seq_length=8192,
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

    ds_new = load_dataset("json", data_files=args.new_data, split="train")
    ds_replay = load_dataset("json", data_files=args.replay, split="train") if Path(args.replay).exists() else None

    if ds_replay:
        dataset = concatenate_datasets([ds_new, ds_replay]).shuffle(seed=42)
    else:
        dataset = ds_new

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="messages",
        max_seq_length=8192,
        args=TrainingArguments(
            per_device_train_batch_size=4,
            gradient_accumulation_steps=2,
            warmup_steps=5,
            num_train_epochs=args.epochs,
            learning_rate=args.lr,
            fp16=not model.config.use_bfloat16,
            bf16=model.config.use_bfloat16,
            logging_steps=10,
            optim="adamw_8bit",
            output_dir=str(output_dir / "checkpoints"),
            save_strategy="epoch",
            report_to="none",
        ),
    )

    trainer.train(resume_from_checkpoint=True)  # tries to resume if checkpoint exists
    model.save_pretrained(str(output_dir / "adapter"))
    tokenizer.save_pretrained(str(output_dir / "adapter"))

    print(f"Continued training saved to: {output_dir}/adapter")

if __name__ == "__main__":
    main()