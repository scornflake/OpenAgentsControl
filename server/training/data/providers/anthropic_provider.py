"""Anthropic Messages API with forced tool use for schema-constrained JSON."""

from __future__ import annotations

import json
from typing import Any

from training.data.quality_schema import QUALITY_JSON_SCHEMA
from training.data.providers.structured_output import StructuredOutputKind
from training.data.select_answer_schema import SELECT_ANSWER_JSON_SCHEMA

_TOOL_SELECT = "select_answer"
_TOOL_QUALITY = "question_quality"


class AnthropicProvider:
    """Claude via ``anthropic`` SDK; emits structured tool calls per ``StructuredOutputKind``."""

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

    def _tool_definition(self, output_kind: StructuredOutputKind) -> tuple[str, dict[str, Any]]:
        if output_kind is StructuredOutputKind.SELECT_ANSWER:
            return (
                _TOOL_SELECT,
                {
                    "name": _TOOL_SELECT,
                    "description": (
                        "Submit the ticket evaluation: gold vs not gold, best allowlisted "
                        "comment index, confidence, reasoning, ticket_summary, comments_summary."
                    ),
                    "input_schema": SELECT_ANSWER_JSON_SCHEMA,
                },
            )
        if output_kind is StructuredOutputKind.QUESTION_QUALITY:
            return (
                _TOOL_QUALITY,
                {
                    "name": _TOOL_QUALITY,
                    "description": (
                        "Submit question quality: question_quality, question_quality_confidence, reasoning."
                    ),
                    "input_schema": QUALITY_JSON_SCHEMA,
                },
            )
        raise ValueError(f"unknown StructuredOutputKind: {output_kind!r}")

    def _run(
        self,
        system: str,
        user_prompt: str,
        *,
        output_kind: StructuredOutputKind,
        max_tokens: int,
        temperature: float,
    ) -> str:
        tool_name, tool_def = self._tool_definition(output_kind)
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            tools=[tool_def],
            tool_choice={"type": "tool", "name": tool_name},
            messages=[{"role": "user", "content": user_prompt}],
        )
        for block in msg.content:
            if block.type == "tool_use" and block.name == tool_name:
                return json.dumps(block.input, ensure_ascii=False)
        raise RuntimeError(f"Anthropic returned no {tool_name!r} tool_use: {msg!r}")

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        system = "Connectivity probe for tool use."
        user = (
            "Call select_answer with answered=false, comment_idx=0, "
            "confidence=low, reasoning=probe, ticket_summary=probe, comments_summary=probe."
        )
        try:
            self._run(
                system,
                user,
                output_kind=StructuredOutputKind.SELECT_ANSWER,
                max_tokens=min(256, gen_cfg.get("max_tokens", 512)),
                temperature=0.0,
            )
        except Exception as e:
            raise RuntimeError(f"Anthropic probe failed: {e}") from e

    def query(
        self,
        system: str,
        user: str,
        gen_cfg: dict[str, Any],
        output_kind: StructuredOutputKind,
    ) -> str:
        return self._run(
            system,
            user,
            output_kind=output_kind,
            max_tokens=min(self._max_tokens, gen_cfg.get("max_tokens", 512)),
            temperature=float(gen_cfg.get("temperature", 0.1)),
        )
