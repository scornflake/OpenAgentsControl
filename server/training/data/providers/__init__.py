"""LLM provider abstraction for Stage 4 answer selection.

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

    @property
    def max_parallel_requests(self) -> int:
        """Maximum in-flight requests this provider recommends."""
        ...

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        """Run a tiny inference to verify the backend is functional.

        Raise ``RuntimeError`` on failure.
        """
        ...

    def query(self, system: str, user: str, gen_cfg: dict[str, Any]) -> str:
        """Run a completion and return the response text (JSON for select-answers)."""
        ...


def get_provider(cfg: dict[str, Any]) -> LlmProvider:
    """Resolve the ``provider`` field in *cfg* to a concrete ``LlmProvider``."""
    name = cfg.get("provider", "")
    if name == "openai_compat":
        from training.data.providers.openai_compat_provider import OpenAICompatProvider

        return OpenAICompatProvider(cfg)
    if name == "anthropic":
        from training.data.providers.anthropic_provider import AnthropicProvider

        return AnthropicProvider(cfg)
    raise SystemExit(
        f"select-answers: unknown provider '{name}' "
        "(expected 'openai_compat' or 'anthropic')"
    )
