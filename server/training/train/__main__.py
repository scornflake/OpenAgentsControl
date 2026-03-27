"""``python -m training.train <subcommand>`` — sft, continue-sft, eval, export, and chat tools."""

from __future__ import annotations

import importlib
import sys

# Lazy-loaded subcommand modules (module path -> main).
_COMMANDS: dict[str, str] = {
    "sft": "training.train.sft",
    "continue-sft": "training.train.sft",
    "openai-finetune": "training.train.openai_finetune",
    "generate-batch": "training.train.generate_batch",
    "judge": "training.train.judge",
    "evaluate": "training.train.evaluate",
    "compare-evals": "training.train.compare_evals",
    "training-report": "training.train.training_report_html",
    "export-gguf": "training.train.export_gguf",
    "export-merged-hf": "training.train.export_merged_hf",
    "chat": "training.train.chat_local",
}


def main(argv: list[str] | None = None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    if not argv:
        print(
            "usage: python -m training.train {sft|continue-sft|openai-finetune|generate-batch|judge|evaluate|compare-evals|training-report|export-gguf|export-merged-hf|chat} ...\n"
            "  sft               LoRA SFT (messages JSONL)\n"
            "  continue-sft    Continue from previous adapter (--prev-adapter, --new-data)\n"
            "  openai-finetune OpenAI API supervised fine-tuning (experiment dir)\n"
            "  generate-batch  OpenAI-compatible batch inference\n"
            "  judge           LLM-as-judge over generations\n"
            "  evaluate        Stage 10 run: build eval sets, generate, judge, and report\n"
            "  compare-evals   Stage 10 A/B/TIE comparison between two evaluation runs\n"
            "  training-report Build training.html from a run dir (checkpoints + training_run.json)\n"
            "  export-gguf     Merge LoRA adapter and export to GGUF (for LM Studio / llama.cpp)\n"
            "  export-merged-hf Merge LoRA adapter and save full HF model dir (merged-hf)\n"
            "  chat            Interactive local chat (merged-hf / hf-sharded / gguf + llama-cli)",
            file=sys.stderr,
        )
        return 2
    cmd = argv[0]
    rest = argv[1:]
    sys.argv = [f"training.train {cmd}"] + rest
    mod_path = _COMMANDS.get(cmd)
    if mod_path is None:
        print(f"unknown subcommand: {cmd!r}", file=sys.stderr)
        return 2
    mod = importlib.import_module(mod_path)
    getattr(mod, "main")()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
