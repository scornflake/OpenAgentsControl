"""LLM provider abstraction for Stage 3 answer selection.

Each provider implements `LlmProvider` (probe + query).
Use `get_provider(cfg)` to resolve the configured provider by name.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class LlmProvider(Protocol):
    """Minimal interface every LLM backend must satisfy."""

    @property
    def model_display_name(self) -> str:
        """Short identifier for the model (used in answers.jsonl and summaries)."""
        ...

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        """Run a tiny inference to verify the backend is functional.

        Raise ``RuntimeError`` on failure.
        """
        ...

    def query(self, prompt: str, gen_cfg: dict[str, Any]) -> str:
        """Run a completion and return the response text."""
        ...


def get_provider(
    cfg: dict[str, Any],
    *,
    allow_cpu: bool = False,
) -> LlmProvider:
    """Resolve the ``provider`` field in *cfg* to a concrete ``LlmProvider``."""
    name = cfg.get("provider", "")
    if name == "llama_cpp":
        from training.data.providers.llama_cpp_provider import LlamaCppProvider

        return LlamaCppProvider(cfg, allow_cpu=allow_cpu)
    if name == "openai_compat":
        from training.data.providers.openai_compat_provider import OpenAICompatProvider

        return OpenAICompatProvider(cfg)
    raise SystemExit(
        f"select-answers: unknown provider '{name}' "
        "(expected 'llama_cpp' or 'openai_compat')"
    )
