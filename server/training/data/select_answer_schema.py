"""JSON Schema for Stage 3 LLM answer selection (single source of truth)."""

from __future__ import annotations

import json
from typing import Any

# OpenAI / strict json_schema: all keys required, no extras.
SELECT_ANSWER_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "answered": {
            "type": "boolean",
            "description": (
                "True if some comment in the thread is definitive gold training text "
                "(prefer a qualifying agent reply when one exists; otherwise a customer "
                "self-resolution may qualify). False if none qualify."
            ),
        },
        "comment_idx": {
            "type": "integer",
            "description": (
                "Global comment index (0-based) pointing at the chosen gold comment; "
                "must be in range for the thread (0 through last index). May refer to "
                "an agent or a customer comment."
            ),
        },
        "confidence": {
            "type": "string",
            "enum": ["high", "medium", "low"],
            "description": "Confidence in the answered / comment_idx judgment.",
        },
        "reasoning": {
            "type": "string",
            "description": "One sentence explanation.",
        },
        "ticket_summary": {
            "type": "string",
            "description": (
                "Summary of the ticket description written in the customer's voice (first-person). "
                "State the core question(s) and what steps the user has tried so far, along with any observations they have made. Distinct from the comment thread."
            ),
        },
        "comments_summary": {
            "type": "string",
            "description": (
                "Substantive thread text after comment 0 (omit the opening question; "
                "it belongs in ticket_summary). Use only comments 1 through comment_idx "
                "inclusive when answered is true. When answered is true and gold is staff: "
                "for procedural gold, imperative or direct explanation, not meta narration "
                "('I suggested…'); for confirmation/billing/policy gold, customer-facing "
                "statements ('Your subscription is cancelled.'), not observer narration "
                "('The agent confirmed that…'); when gold is mainly refund confirmation, "
                "summarize the refund only, without extra bundled steps or unrelated outcomes. "
                "When gold is customer, prefer outcome-first "
                "or resolution-first wording, not leading with 'The customer…'. When "
                "answered is false, short factual recap; third-person or first-person agent "
                "is acceptable."
            ),
        },
    },
    "required": [
        "answered",
        "comment_idx",
        "confidence",
        "reasoning",
        "ticket_summary",
        "comments_summary",
    ],
    "additionalProperties": False,
}


def strip_json_markdown_fences(text: str) -> str:
    """Remove optional ```json ... ``` wrapper and outer whitespace."""
    t = text.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]
        while lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        t = "\n".join(lines).strip()
    return t


def parse_select_answer_json(text: str) -> dict[str, Any] | None:
    """Parse and validate LLM JSON output. Returns None on failure."""
    try:
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import ValidationError
    except ImportError:
        raise SystemExit(
            "select-answers: the 'jsonschema' package is required.\n"
            "  Install it with:  pip install jsonschema"
        )

    raw = strip_json_markdown_fences(text)
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    try:
        Draft202012Validator(SELECT_ANSWER_JSON_SCHEMA).validate(obj)
    except ValidationError:
        return None
    return obj
