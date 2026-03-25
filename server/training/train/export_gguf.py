"""Merge a LoRA adapter into its base model and export (GGUF or HF sharded weights).
w
The runtime may write ``*.gguf`` files, or only Hugging Face–sharded weights. If the
output directory was named ``gguf`` but contains no ``*.gguf`` files, it is renamed to
``hf-sharded`` so paths match on-disk content.

CLI: ``python -m training.train export-gguf --adapter <path> --output <dir> [--quant q4_k_m]``
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_QUANT_CHOICES = ["q4_k_m", "q5_k_m", "q8_0", "f16", "bf16", "q2_k", "q3_k_m"]
_QUANT_DEFAULT = "q8_0"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge LoRA adapter into base model and export to GGUF."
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
        help="Output directory (e.g. .../artifacts/gguf). *.gguf and/or HF shards are written here.",
    )
    parser.add_argument(
        "--quant",
        default=_QUANT_DEFAULT,
        choices=_QUANT_CHOICES,
        help=f"Quantisation method (default: {_QUANT_DEFAULT}). "
        "q8_0 = high quality; q4_k_m = smaller, good quality.",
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
            f"export-gguf: adapter_config.json not found in: {adapter_path}",
            file=sys.stderr,
        )
        sys.exit(1)

    # Read max_seq from the adjacent training_run.json if not supplied explicitly.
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

    from training.train.unsloth_compat import fast_language_model

    FastLanguageModel = fast_language_model()

    print(f"Loading adapter: {adapter_path}  (max_seq={max_seq})")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=str(adapter_path),
        max_seq_length=max_seq,
        dtype=None,  # auto
        load_in_4bit=True,
    )

    print(f"Exporting GGUF  quant={args.quant}  →  {output_dir}")
    model.save_pretrained_gguf(str(output_dir), tokenizer, quantization_method=args.quant)

    # Report generated file(s).
    gguf_files = sorted(output_dir.glob("*.gguf"))
    if gguf_files:
        for gf in gguf_files:
            size_mb = gf.stat().st_size / 1024 / 1024
            print(f"Done. GGUF saved: {gf}  ({size_mb:.0f} MB)")
        print(
            "\nTo use in LM Studio: copy the .gguf file into your LM Studio models folder "
            "and load it normally."
        )
    else:
        # No GGUF on disk: likely HF-sharded export only — rename gguf/ → hf-sharded/
        if output_dir.name == "gguf":
            target = output_dir.parent / "hf-sharded"
            if target.exists():
                print(
                    f"export-gguf: no .gguf files in {output_dir} and {target} already exists; "
                    "leaving directory unchanged.",
                    file=sys.stderr,
                )
            else:
                old_path = output_dir
                old_path.rename(target)
                print(
                    f"No .gguf files; renamed {old_path} → {target} "
                    "(Hugging Face–sharded weights).",
                    file=sys.stderr,
                )
        else:
            print(f"Done. Output: {output_dir}")


if __name__ == "__main__":
    main()
