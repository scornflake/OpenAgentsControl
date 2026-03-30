"""JSON Schema for question quality grading (Phase 2).

Every ticket's normalized ``comment[0]`` is graded for question quality
regardless of approach.  The LLM returns a JSON object validated by
``QUALITY_JSON_SCHEMA``.

Fields
------
question_quality : "high" | "med" | "low"
    Three-tier quality rating for the customer's question.
question_quality_confidence : "high" | "low"
    Confidence in the quality rating.  Used to down-weight uncertain highs
    during training-set filtering (Phase 3).
reasoning : str
    One-sentence justification (not stored in final ShareGPT row but
    useful for audit/debugging).

``question_quality`` and ``question_quality_confidence`` are emitted as top-level
keys in every ``sharegpt.jsonl`` row, together with ``ticket_id``, ``comment_idx``,
and ``answered``.
"""

from __future__ import annotations

import json
from typing import Any

QUALITY_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "question_quality": {
            "type": "string",
            "enum": ["high", "med", "low"],
            "description": (
                "Quality rating of the customer's question in comment[0]. "
                "high = well-formed, specific, actionable; "
                "med = understandable but vague or missing context; "
                "low = very short, unclear, or unparseable."
            ),
        },
        "question_quality_confidence": {
            "type": "string",
            "enum": ["high", "low"],
            "description": (
                "Confidence in the quality rating. "
                "low = the question is borderline between tiers."
            ),
        },
        "reasoning": {
            "type": "string",
            "description": "One sentence justification for the quality rating.",
        },
    },
    "required": ["question_quality", "question_quality_confidence", "reasoning"],
    "additionalProperties": False,
}


def parse_quality_json(text: str) -> dict[str, Any] | None:
    """Parse and validate the LLM quality-grading JSON output.

    Returns the parsed dict if valid, or ``None`` on any parse/validation failure.
    Strips optional ```json ... ``` markdown fences before parsing.
    """
    try:
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import ValidationError
    except ImportError:
        raise SystemExit("quality-schema: the 'jsonschema' package is required.")

    # Strip optional markdown fences (same helper as select_answer_schema)
    t = text.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]
        while lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        t = "\n".join(lines).strip()

    try:
        obj = json.loads(t)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    try:
        Draft202012Validator(QUALITY_JSON_SCHEMA).validate(obj)
    except ValidationError:
        return None
    return obj
