"""Merge LoRA adapter into base weights and save a full Hugging Face model directory.

CLI: ``python -m training.train export-merged-hf --adapter <path> --output <dir>``
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from training.train.unsloth_compat import fast_language_model


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge LoRA adapter into base model and save as a full HF model directory.",
    )
    parser.add_argument(
        "--adapter",
        required=True,
        type=str,
        help="Path to the adapter directory (must contain adapter_config.json).",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=str,
        help="Output directory (e.g. .../artifacts/merged-hf).",
    )
    parser.add_argument(
        "--max-seq",
        default=None,
        type=int,
        help="Max sequence length for model loading (default: read from training_run.json, else 2048).",
    )
    args = parser.parse_args()

    adapter_path = Path(args.adapter).resolve()
    if not (adapter_path / "adapter_config.json").is_file():
        print(
            f"export-merged-hf: adapter_config.json not found in: {adapter_path}",
            file=sys.stderr,
        )
        sys.exit(1)

    max_seq = args.max_seq
    if max_seq is None:
        run_json = adapter_path.parent / "training_run.json"
        if run_json.is_file():
            try:
                max_seq = int(json.loads(run_json.read_text(encoding="utf-8")).get("max_seq", 2048))
            except Exception:
                max_seq = 2048
        else:
            max_seq = 2048

    output_dir = Path(args.output).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    FastLanguageModel = fast_language_model()

    print(f"Loading adapter: {adapter_path}  (max_seq={max_seq})")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=str(adapter_path),
        max_seq_length=max_seq,
        dtype=None,
        load_in_4bit=True,
    )

    # Prefer Unsloth merged export when available.
    save_merged = getattr(model, "save_pretrained_merged", None)
    if callable(save_merged):
        print(f"export-merged-hf: save_pretrained_merged → {output_dir}")
        save_merged(str(output_dir), tokenizer, save_method="merged_16bit")
    else:
        from peft import PeftModel

        if isinstance(model, PeftModel):
            print("export-merged-hf: merge_and_unload + save_pretrained")
            model = model.merge_and_unload()
        else:
            mu = getattr(model, "merge_and_unload", None)
            if callable(mu):
                model = mu()
        model.save_pretrained(str(output_dir))
        tokenizer.save_pretrained(str(output_dir))

    print(f"Done. Merged HF model: {output_dir}")


if __name__ == "__main__":
    main()
