"""``python -m training.train <subcommand>`` — sft, continue-sft, generate-batch, judge, export-gguf, export-merged-hf, chat."""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    if not argv:
        print(
            "usage: python -m training.train {sft|continue-sft|generate-batch|judge|training-report|export-gguf|export-merged-hf|chat} ...\n"
            "  sft               LoRA SFT (messages JSONL)\n"
            "  continue-sft    Resume from adapter\n"
            "  generate-batch  OpenAI-compatible batch inference\n"
            "  judge           LLM-as-judge over generations\n"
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
    if cmd == "sft":
        from training.train.sft import main as run

        run()
        return 0
    if cmd == "continue-sft":
        from training.train.continue_sft import main as run

        run()
        return 0
    if cmd == "generate-batch":
        from training.train.generate_batch import main as run

        run()
        return 0
    if cmd == "judge":
        from training.train.judge import main as run

        run()
        return 0
    if cmd == "training-report":
        from training.train.training_report_html import main as run

        run()
        return 0
    if cmd == "export-gguf":
        from training.train.export_gguf import main as run

        run()
        return 0
    if cmd == "export-merged-hf":
        from training.train.export_merged_hf import main as run

        run()
        return 0
    if cmd == "chat":
        from training.train.chat_local import main as run

        run()
        return 0
    print(f"unknown subcommand: {cmd!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
