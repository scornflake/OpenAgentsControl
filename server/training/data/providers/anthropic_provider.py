"""Anthropic Messages API with forced tool use for schema-constrained JSON."""

from __future__ import annotations

import json
from typing import Any

from training.data.select_answer_schema import SELECT_ANSWER_JSON_SCHEMA

_TOOL_NAME = "select_answer"


class AnthropicProvider:
    """Claude via ``anthropic`` SDK; emits structured ``select_answer`` tool calls."""

    def __init__(self, cfg: dict[str, Any]) -> None:
        try:
            import anthropic
        except ImportError:
            raise SystemExit(
                "select-answers: the 'anthropic' package is required for "
                "provider: anthropic.\n"
                "  Install it with:  pip install anthropic"
            )

        ac = cfg.get("anthropic", {})
        api_key = ac.get("api_key")
        if not api_key:
            raise SystemExit(
                "select-answers: anthropic.api_key is required "
                "(or set ANTHROPIC_API_KEY in the environment and reference it in config)."
            )

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model: str = ac.get("model", "claude-sonnet-4-20250514")
        self._model_display = self._model
        self._max_tokens = int(ac.get("max_tokens", 4096))

    @property
    def model_display_name(self) -> str:
        return self._model_display

    @property
    def max_parallel_requests(self) -> int:
        return 1

    def _tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": _TOOL_NAME,
                "description": (
                    "Submit the ticket evaluation: gold vs not gold, best allowlisted "
                    "comment index, confidence, reasoning, ticket_summary, comments_summary, product."
                ),
                "input_schema": SELECT_ANSWER_JSON_SCHEMA,
            }
        ]

    def _run(
        self,
        system: str,
        user_prompt: str,
        *,
        max_tokens: int,
        temperature: float,
    ) -> str:
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            tools=self._tools(),
            tool_choice={"type": "tool", "name": _TOOL_NAME},
            messages=[{"role": "user", "content": user_prompt}],
        )
        for block in msg.content:
            if block.type == "tool_use" and block.name == _TOOL_NAME:
                return json.dumps(block.input, ensure_ascii=False)
        raise RuntimeError(f"Anthropic returned no { _TOOL_NAME!r} tool_use: {msg!r}")

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        system = "Connectivity probe for tool use."
        user = (
            "Call select_answer with answered=false, comment_idx=0, "
            "confidence=low, reasoning=probe, ticket_summary=probe, comments_summary=probe, product=null."
        )
        try:
            self._run(
                system,
                user,
                max_tokens=min(256, gen_cfg.get("max_tokens", 512)),
                temperature=0.0,
            )
        except Exception as e:
            raise RuntimeError(f"Anthropic probe failed: {e}") from e

    def query(self, system: str, user: str, gen_cfg: dict[str, Any]) -> str:
        return self._run(
            system,
            user,
            max_tokens=min(self._max_tokens, gen_cfg.get("max_tokens", 512)),
            temperature=float(gen_cfg.get("temperature", 0.1)),
        )
