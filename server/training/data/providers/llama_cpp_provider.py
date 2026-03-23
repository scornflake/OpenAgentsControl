"""llama-cpp-python provider for local GGUF inference."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


def _check_gpu_support() -> bool:
    """Return True if the installed llama-cpp-python was built with GPU offload."""
    try:
        from llama_cpp import llama_supports_gpu_offload

        return bool(llama_supports_gpu_offload())
    except ImportError:
        pass
    try:
        from llama_cpp.llama_cpp import _load_shared_library

        lib = _load_shared_library("llama")
        return bool(lib.llama_supports_gpu_offload())
    except Exception:
        return False


class LlamaCppProvider:
    """Load a GGUF model via llama-cpp-python and run completions locally."""

    def __init__(self, cfg: dict[str, Any], *, allow_cpu: bool = False) -> None:
        from llama_cpp import Llama

        llama_cfg = cfg.get("llama_cpp", {})
        model_path = llama_cfg.get("model_path")
        if not model_path or not Path(model_path).is_file():
            raise SystemExit(
                f"select-answers: model file not found: {model_path}\n"
                "  Set llama_cpp.model_path in the config to a valid .gguf file."
            )

        n_gpu_layers = llama_cfg.get("n_gpu_layers", -1)

        if n_gpu_layers != 0 and not allow_cpu:
            if not _check_gpu_support():
                print(
                    "select-answers: GPU offload requested (n_gpu_layers != 0) "
                    "but the installed llama-cpp-python has no GPU support.\n"
                    "  Either:\n"
                    "    - Install a CUDA-enabled llama-cpp-python build\n"
                    "    - Set n_gpu_layers: 0 in the config to run on CPU\n"
                    "    - Pass --allow-cpu to bypass this check\n"
                    "    - Use provider: openai_compat with LM Studio or similar",
                    file=sys.stderr,
                )
                raise SystemExit(1)

        self._llm = Llama(
            model_path=str(model_path),
            n_gpu_layers=n_gpu_layers,
            n_ctx=llama_cfg.get("n_ctx", 8192),
            verbose=llama_cfg.get("verbose", True),
        )
        self._model_display = Path(model_path).stem

    @property
    def model_display_name(self) -> str:
        return self._model_display

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        try:
            output = self._llm(
                "Reply with the single word OK.\n",
                max_tokens=min(32, gen_cfg.get("max_tokens", 512)),
                temperature=0.0,
                stop=["\n\n", "\n"],
            )
        except Exception as e:
            raise RuntimeError(f"LLM inference raised an exception: {e}") from e

        choices = output.get("choices")
        if not isinstance(choices, list) or len(choices) == 0:
            raise RuntimeError(f"LLM returned no choices: {output!r}")
        first = choices[0]
        if not isinstance(first, dict) or "text" not in first:
            raise RuntimeError(f"LLM choice has unexpected shape: {first!r}")

    def query(self, prompt: str, gen_cfg: dict[str, Any]) -> str:
        # Do not use stop sequences that match blank lines inside the four-line
        # ANSWERED/BEST/CONFIDENCE/REASON contract — that truncates completions.
        output = self._llm(
            prompt,
            max_tokens=gen_cfg.get("max_tokens", 512),
            temperature=gen_cfg.get("temperature", 0.1),
        )
        return output["choices"][0]["text"].strip()
