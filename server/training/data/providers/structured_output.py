"""Structured JSON output contracts for ``LlmProvider.query`` (Phase 2).

Each kind maps 1:1 to a JSON Schema used by OpenAI ``response_format`` and
Anthropic tool ``input_schema``, and to the matching Python parser
(``parse_select_answer_json`` vs ``parse_quality_json``).
"""

from __future__ import annotations

from enum import Enum


class StructuredOutputKind(str, Enum):
    """Which JSON schema the backend must enforce for the completion."""

    SELECT_ANSWER = "select_answer"
    QUESTION_QUALITY = "question_quality"
