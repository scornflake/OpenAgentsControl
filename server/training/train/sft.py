# training/train/sft.py — LoRA SFT via Unsloth + TRL (CUDA).
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def _is_continue_subcommand() -> bool:
    """True when invoked as ``python -m training.train continue-sft``."""
    a0 = sys.argv[0] if sys.argv else ""
    return "continue-sft" in a0


def _resolve_write_sharegpt(
    *,
    approach: str,
    write_sharegpt: bool,
    no_write_sharegpt: bool,
) -> bool:
    """multi-turn/summarize (and legacy C/D) default on for audit JSONL output. Explicit flags override."""
    if no_write_sharegpt:
        return False
    if write_sharegpt:
        return True
    return approach in ("multi-turn", "summarize", "C", "D")


def _json_safe_int(val: object) -> int | None:
    if val is None:
        return None
    if isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    try:
        return int(val)  # numpy int, etc.
    except (TypeError, ValueError):
        return None


def _write_sharegpt_audit_jsonl(
    dataset: object,
    path: Path,
    *,
    approach: str,
) -> None:
    """Write post-filter rows for manual audit (HF ``messages`` shape)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    n = len(dataset)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for i in range(n):
            ex = dataset[i]
            ans = ex.get("answered")
            if isinstance(ans, bool):
                answered_out = ans
            else:
                answered_out = bool(ans) if ans is not None else False
            row_obj: dict = {
                "approach": approach,
                "ticket_id": _json_safe_int(ex.get("ticket_id")),
                "comment_idx": _json_safe_int(ex.get("comment_idx")),
                "answered": answered_out,
                "messages": ex.get("messages"),
                "ticket_prompt": ex.get("ticket_prompt"),
            }
            fh.write(json.dumps(row_obj, ensure_ascii=False) + "\n")
    print(f"SFT: wrote {n} rows to {path}", file=sys.stderr)


def main() -> None:
    # Unsloth fused CE chunks using torch.cuda.mem_get_info() when UNSLOTH_CE_LOSS_TARGET_GB
    # is unset. A nearly full GPU (4bit + LoRA + long context) reports ~0 free and raises
    # "No or negligible GPU memory available for fused cross entropy." A fixed budget (GB)
    # skips that probe; unset/empty env → default. Override: UNSLOTH_CE_LOSS_TARGET_GB=1
    import os

    _ce_target = os.environ.get("UNSLOTH_CE_LOSS_TARGET_GB")
    if _ce_target is None or str(_ce_target).strip() == "":
        os.environ["UNSLOTH_CE_LOSS_TARGET_GB"] = "0.5"

    cont = _is_continue_subcommand()
    parser = argparse.ArgumentParser(
        description=(
            "Continue LoRA SFT from a previous adapter."
            if cont
            else "Supervised fine-tuning (LoRA) on SFT JSONL (HF messages or generic rows + approach)."
        ),
    )
    parser.add_argument("--model", default="meta-llama/Llama-3.1-8B-Instruct", type=str)
    parser.add_argument(
        "--base-model",
        default=None,
        type=str,
        help="Alias for --model (continue-sft compatibility).",
    )
    parser.add_argument(
        "--prev-adapter",
        default=None,
        type=str,
        help="Path to previous adapter folder; enables continue-SFT (load base then adapter).",
    )
    parser.add_argument(
        "--data",
        required=not cont,
        type=str,
        help="Training JSONL: HF messages from export-sft (sharegpt pipeline) or generic rows + --approach",
    )
    parser.add_argument(
        "--new-data",
        default=None,
        type=str,
        help="Alias for --data (continue-sft compatibility).",
    )
    parser.add_argument(
        "--approach",
        required=True,
        choices=("multi-turn", "summarize", "C", "D"),
        help=(
            "When rows lack prebuilt messages: generic row shape (ignored if messages present). "
            "Use multi-turn or summarize; C/D are legacy aliases for the same two shapes."
        ),
    )
    parser.add_argument(
        "--replay",
        default=None,
        type=str,
        help="Optional second JSONL concatenated with --data when this path exists (replay buffer).",
    )
    parser.add_argument(
        "--eval-data",
        default=None,
        type=str,
        help="Optional validation JSONL for eval loss / perplexity (same schema as --data)",
    )
    parser.add_argument(
        "--output",
        default=None,
        type=str,
        help="Run directory (adapter/, checkpoints/, training_run.json). Required for continue-sft.",
    )
    parser.add_argument("--rank", default=32, type=int)
    parser.add_argument("--lr", default=None, type=float)
    parser.add_argument("--epochs", default=1, type=int)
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
    parser.add_argument(
        "--eval-steps",
        default=None,
        type=int,
        help=(
            "Evaluate every N optimizer steps instead of once per epoch. "
            "Requires --eval-data. E.g. 50 gives ~4 snapshots per epoch with 193 steps/epoch."
        ),
    )
    parser.add_argument(
        "--max-seq",
        default=4096,
        type=int,
        help="Max sequence length after chat templating; longer examples are dropped (not truncated).",
    )
    parser.add_argument(
        "--enable-thinking",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Pass enable_thinking to chat template rendering when the tokenizer/template supports it.",
    )
    parser.add_argument(
        "--base-load",
        default=None,
        dest="base_load",
        choices=("4bit", "non_quantized"),
        metavar="MODE",
        help=(
            "Base weight load: 4bit = quantized base (QLoRA); non_quantized = non–4-bit float load "
            "(Unsloth load_in_16bit). This is not TrainingArguments bf16/fp16 AMP (see config_use_bfloat16). "
            "Omit to infer (Qwen3.5 → non_quantized; else 4bit; continue may use prior training_run.json)."
        ),
    )
    wg = parser.add_mutually_exclusive_group()
    wg.add_argument(
        "--write-sharegpt",
        action="store_true",
        help="Write sharegpt-train.jsonl and sharegpt-eval.jsonl under --output (post max_seq filter).",
    )
    wg.add_argument(
        "--no-write-sharegpt",
        action="store_true",
        help="Do not write audit JSONL (overrides default-on for multi-turn/summarize / C/D).",
    )
    args = parser.parse_args()

    if cont and not args.prev_adapter:
        parser.error("--prev-adapter is required for continue-sft")

    base_model = args.base_model if args.base_model else args.model
    data_path = args.new_data if args.new_data else args.data
    if not data_path:
        parser.error("--data (or --new-data) is required")
    if cont and args.output is None:
        parser.error("--output is required for continue-sft")
    output_dir = Path(args.output) if args.output else Path("data/experiments/my-exp/artifacts")

    do_write_sharegpt = _resolve_write_sharegpt(
        approach=args.approach,
        write_sharegpt=bool(args.write_sharegpt),
        no_write_sharegpt=bool(args.no_write_sharegpt),
    )

    lr = args.lr
    if lr is None:
        lr = 5e-5 if args.prev_adapter else 2e-4

    from datasets import concatenate_datasets, load_dataset

    from training.train.sft_common import SftScheduleConfig, train_and_save_adapter, training_args_kwargs
    from training.train.sft_large_drop import maybe_prompt_large_train_drop
    from training.train.trl_compat import filter_dataset_by_chat_token_length
    from training.prompts.ticket_user_prompt import (
        build_messages_from_generic_row,
        ticket_prompt_text_from_messages,
    )
    from training.train.unsloth_compat import (
        config_use_bfloat16,
        ensure_hf_tokenizer,
        fast_language_model,
        is_qwen35_model_id,
        resolve_base_load_mode,
        unsloth_load_kwargs,
    )

    if args.base_load == "4bit" and is_qwen35_model_id(base_model):
        parser.error(
            "Qwen3.5 does not support 4-bit base load; omit --base-load for the default non_quantized "
            "mode or pass --base-load non_quantized"
        )

    FastLanguageModel = fast_language_model()

    output_dir.mkdir(parents=True, exist_ok=True)
    prev = Path(args.prev_adapter).resolve() if args.prev_adapter else None

    try:
        base_load_mode = resolve_base_load_mode(
            args.base_load,
            base_model=base_model,
            prev_adapter_dir=prev,
        )
    except ValueError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(1) from e
    load_kw = unsloth_load_kwargs(base_load_mode)
    print(f"Base load mode: {base_load_mode} ({'explicit' if args.base_load else 'resolved'})")

    if prev is not None:
        print(f"Loading base model: {base_model}")
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=base_model,
            max_seq_length=args.max_seq,
            dtype=None,
            **load_kw,
        )
        print(f"Loading previous adapter: {prev}")
        model = FastLanguageModel.from_pretrained(
            model_name=str(prev),
            max_seq_length=args.max_seq,
            dtype=None,
            is_trainable=True,
            **load_kw,
        )
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.rank,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_alpha=args.rank,
            lora_dropout=0,
            bias="none",
        )
        model_name_for_tokenizer = base_model
        resume_from_checkpoint = True
        ds_new = load_dataset("json", data_files=data_path, split="train")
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
        schedule = SftScheduleConfig(warmup_steps=5, logging_steps=10)
    else:
        print(f"Loading model: {base_model}")
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=base_model,
            max_seq_length=args.max_seq,
            dtype=None,
            **load_kw,
        )
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.rank,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_alpha=args.rank,
            lora_dropout=0,
            bias="none",
            use_gradient_checkpointing="unsloth",
        )
        model_name_for_tokenizer = base_model
        resume_from_checkpoint = False
        dataset = load_dataset("json", data_files=data_path, split="train")

    eval_ds = None
    eval_path = args.eval_data
    if eval_path:
        ep = Path(eval_path)
        if ep.is_file():
            eval_ds = load_dataset("json", data_files=str(ep), split="train")
            print(f"Validation: {ep} ({eval_ds.num_rows} rows)")
        else:
            print(f"Warning: --eval-data not found, skipping eval: {ep}")

    hf_tok = ensure_hf_tokenizer(model_name_for_tokenizer, tokenizer)
    def _row_to_messages(example: dict[str, object]) -> dict[str, object]:
        prebuilt = example.get("messages")
        if isinstance(prebuilt, list) and len(prebuilt) > 0:
            msgs = prebuilt
        else:
            try:
                msgs = build_messages_from_generic_row(example, approach=args.approach)
            except ValueError as e:
                tid = example.get("ticket_id")
                cidx = example.get("comment_idx")
                raise SystemExit(
                    f"SFT: invalid generic row for approach {args.approach} "
                    f"(ticket_id={tid!r}, comment_idx={cidx!r}): {e}"
                ) from e
        tid = example.get("ticket_id")
        cidx = example.get("comment_idx")
        ans = example.get("answered")
        return {
            "messages": msgs,
            "ticket_prompt": ticket_prompt_text_from_messages(msgs),
            "ticket_id": tid if isinstance(tid, int) else None,
            "comment_idx": cidx if isinstance(cidx, int) else None,
            "answered": bool(ans) if ans is not None else False,
        }

    dataset = dataset.map(_row_to_messages, load_from_cache_file=False)
    if eval_ds is not None:
        eval_ds = eval_ds.map(_row_to_messages, load_from_cache_file=False)

    train_rows_before = len(dataset)
    dataset, skipped_train = filter_dataset_by_chat_token_length(
        dataset,
        tokenizer=hf_tok,
        field="messages",
        max_seq_length=args.max_seq,
        enable_thinking=bool(args.enable_thinking),
    )
    maybe_prompt_large_train_drop(
        skipped_train=skipped_train,
        train_rows_before=train_rows_before,
        max_seq=args.max_seq,
    )
    if len(dataset) == 0:
        print(
            "SFT: all training examples exceed max_seq; nothing to train.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    print(
        f"SFT: train {train_rows_before} -> {len(dataset)} rows "
        f"(dropped {skipped_train} longer than max_seq={args.max_seq} tokens)",
        file=sys.stderr,
    )

    if do_write_sharegpt:
        _write_sharegpt_audit_jsonl(
            dataset,
            output_dir / "sharegpt-train.jsonl",
            approach=args.approach,
        )

    skipped_eval = 0
    eval_rows_before = 0
    if eval_ds is not None:
        eval_rows_before = len(eval_ds)
        eval_ds, skipped_eval = filter_dataset_by_chat_token_length(
            eval_ds,
            tokenizer=hf_tok,
            field="messages",
            max_seq_length=args.max_seq,
            enable_thinking=bool(args.enable_thinking),
        )
        if len(eval_ds) == 0:
            print(
                "SFT: all validation examples exceed max_seq; nothing to eval.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        print(
            f"SFT: val {eval_rows_before} -> {len(eval_ds)} rows "
            f"(dropped {skipped_eval} longer than max_seq={args.max_seq} tokens)",
            file=sys.stderr,
        )
        if do_write_sharegpt:
            _write_sharegpt_audit_jsonl(
                eval_ds,
                output_dir / "sharegpt-eval.jsonl",
                approach=args.approach,
            )

    if prev is None:
        schedule = SftScheduleConfig(
            warmup_steps=10,
            logging_steps=20,
            weight_decay=0.01,
            lr_scheduler_type="linear",
            load_best_model_at_end=False if eval_ds is not None else None,
            eval_steps=args.eval_steps,
        )

    use_bf16 = config_use_bfloat16(model.config)
    ta = training_args_kwargs(
        batch=args.batch,
        grad_accum=args.grad_accum,
        epochs=args.epochs,
        lr=lr,
        use_bf16=use_bf16,
        checkpoints_dir=output_dir / "checkpoints",
        schedule=schedule,
        eval_ds=eval_ds,
        eval_batch=args.eval_batch,
    )

    train_and_save_adapter(
        model=model,
        tokenizer=tokenizer,
        model_name_for_tokenizer=model_name_for_tokenizer,
        train_dataset=dataset,
        eval_dataset=eval_ds,
        training_args_kwargs_dict=ta,
        max_seq_length=args.max_seq,
        output_dir=output_dir,
        enable_thinking=bool(args.enable_thinking),
        resume_from_checkpoint=resume_from_checkpoint,
    )

    manifest: dict = {
        "model": base_model,
        "approach": args.approach,
        "write_sharegpt": do_write_sharegpt,
        "base_load_mode": base_load_mode,
        "data": data_path,
        "eval_data": args.eval_data,
        "output": str(output_dir.resolve()),
        "epochs": args.epochs,
        "lr": lr,
        "batch": args.batch,
        "grad_accum": args.grad_accum,
        "eval_batch": args.eval_batch,
        "eval_steps": args.eval_steps,
        "rank": args.rank,
        "max_seq": args.max_seq,
        "enable_thinking": bool(args.enable_thinking),
        "train_rows_before": train_rows_before,
        "train_rows": len(dataset),
        "skipped_train": skipped_train,
        "skipped_eval": skipped_eval,
        "eval_rows_before": eval_rows_before,
        "eval_rows": len(eval_ds) if eval_ds is not None else 0,
        "finished_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if prev is not None:
        manifest["prev_adapter"] = str(prev)
        manifest["replay"] = args.replay
    (output_dir / "training_run.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    if prev is not None:
        print(f"Continued training saved to: {output_dir}/adapter")
    else:
        print(f"Done. Adapter saved to: {output_dir}/adapter")


if __name__ == "__main__":
    main()
