"""Interactive chat with a model under ``data/experiments/<exp>/artifacts/``.

Prefers ``merged-hf/``, then ``hf-sharded/``, then ``gguf/*.gguf`` (delegates to ``llama-cli`` when available).

CLI: ``python -m training.train chat --experiment <name>``
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Any


def _here() -> Path:
    return Path(__file__).resolve().parents[2]


def resolve_artifacts_dir(experiment: str) -> Path:
    """Return ``.../data/experiments/<exp>/artifacts`` (or an explicit artifacts path)."""
    here = _here()
    raw = Path(experiment)
    if not raw.is_absolute():
        raw = (here / experiment).resolve()
    else:
        raw = raw.resolve()

    if raw.name == "artifacts" and raw.is_dir():
        return raw
    if (raw / "artifacts").is_dir():
        return raw / "artifacts"
    if (raw / "merged-hf" / "config.json").is_file() or (raw / "hf-sharded" / "config.json").is_file():
        return raw
    if "/" not in experiment.replace("\\", "/") and not experiment.startswith("data/"):
        cand = here / "data" / "experiments" / experiment / "artifacts"
        if cand.is_dir():
            return cand
    raise SystemExit(
        f"chat: no artifacts directory found for {experiment!r}. "
        "Use an experiment name (e.g. baseline-qwen35-s) or a path to data/experiments/<exp>/artifacts"
    )


def pick_inference_target(artifacts: Path) -> tuple[Path, str]:
    merged = artifacts / "merged-hf"
    if (merged / "config.json").is_file():
        return merged, "hf"
    hs = artifacts / "hf-sharded"
    if (hs / "config.json").is_file():
        return hs, "hf"
    gguf_dir = artifacts / "gguf"
    if gguf_dir.is_dir():
        ggufs = sorted(gguf_dir.glob("*.gguf"))
        if ggufs:
            return ggufs[0], "gguf"
    raise SystemExit(
        f"chat: under {artifacts} expected one of: merged-hf/, hf-sharded/ (config.json), or gguf/*.gguf"
    )


def _run_gguf_chat(gguf_path: Path, extra_llama_args: list[str]) -> None:
    for bin_name in ("llama-cli", "llama-cpp-cli"):
        llama = shutil.which(bin_name)
        if llama:
            argv = [llama, "-m", str(gguf_path), "-cnv"] + extra_llama_args
            print(f"chat: exec {bin_name} (quit with Ctrl+C or the tool’s exit command)", file=sys.stderr)
            os.execvp(llama, argv)
    raise SystemExit(
        "chat: found a .gguf file but no llama-cli on PATH. "
        "Install llama.cpp and ensure `llama-cli` is available, or chat from merged-hf/hf-sharded via this script."
    )


def _run_hf_chat(model_dir: Path, max_new_tokens: int, temperature: float) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"chat: loading {model_dir} …", file=sys.stderr)
    tok = AutoTokenizer.from_pretrained(str(model_dir), trust_remote_code=True)
    try:
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            load_in_4bit=True,
            device_map="auto",
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"chat: 4-bit load failed ({e}); trying bfloat16 without quantisation …", file=sys.stderr)
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )

    if getattr(tok, "pad_token", None) is None:
        tok.pad_token = tok.eos_token

    messages: list[dict[str, str]] = []

    print("chat: type a message, or /quit /exit to leave.\n", file=sys.stderr)
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user.lower() in ("/quit", "/exit", "/q"):
            break

        messages.append({"role": "user", "content": user})
        prompt = tok.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        inputs = tok(prompt, return_tensors="pt")
        dev = next(model.parameters()).device
        inputs = {k: v.to(dev) for k, v in inputs.items()}
        prompt_len = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            out_ids = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=temperature,
                pad_token_id=tok.pad_token_id,
            )
        new_tokens = out_ids[0, prompt_len:]
        reply = tok.decode(new_tokens, skip_special_tokens=True).strip()
        print(f"Assistant: {reply}\n")
        messages.append({"role": "assistant", "content": reply})


def main() -> None:
    p = argparse.ArgumentParser(description="Interactive chat with an experiment’s exported model (WSL2 / local).")
    p.add_argument(
        "--experiment",
        required=True,
        type=str,
        metavar="NAME_OR_PATH",
        help="Experiment name (e.g. baseline-qwen35-s) or path under server/ to data/experiments/.../artifacts",
    )
    p.add_argument("--max-new-tokens", type=int, default=512)
    p.add_argument("--temperature", type=float, default=0.7)
    args, unknown = p.parse_known_args()

    artifacts = resolve_artifacts_dir(args.experiment)
    target, kind = pick_inference_target(artifacts)
    if kind == "gguf":
        extra = list(unknown)
        if extra and extra[0] == "--":
            extra = extra[1:]
        _run_gguf_chat(target, extra)
        return
    if unknown:
        raise SystemExit(f"chat: unknown arguments (HF path): {unknown}")
    _run_hf_chat(target, args.max_new_tokens, args.temperature)


if __name__ == "__main__":
    main()
