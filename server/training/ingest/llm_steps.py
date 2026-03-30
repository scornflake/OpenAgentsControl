"""LLM step orchestration for the ingest pipeline (Phase 2).

Two LLM-backed steps, called per ticket:

1. **Gold comment selection** (all approaches) — identifies which agent comment
   best answers the customer question.  Uses ``select_answer_schema.py``.

2. **Question quality grading** (all approaches) — grades the normalized
   ``comment[0]`` for training quality.  Uses ``quality_schema.py``.

Each step accepts a ``provider`` (any object with a
``query(system, user, gen_cfg, output_kind)`` method) and template strings
loaded from the configured prompt files.

Design notes
------------
- Functions are pure (no I/O, no state) so they are straightforward to mock.
- Callers are responsible for provider initialisation, retry, and logging.
"""

from __future__ import annotations

import logging
from typing import Any

from training.data.providers import StructuredOutputKind
from training.data.quality_schema import parse_quality_json

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Step 2: Question quality grading
# ---------------------------------------------------------------------------


def build_quality_user_prompt(template: str, question_text: str) -> str:
    """Fill the quality-grading user template with ``question_text``."""
    return template.format(question_text=question_text)


def run_quality_grading(
    question_text: str,
    *,
    quality_system_template: str,
    quality_user_template: str,
    gen_cfg: dict[str, Any],
    provider: Any,
    ticket_id: int | None = None,
) -> dict[str, Any] | None:
    """Call the LLM to grade the quality of *question_text*.

    Returns a dict with ``question_quality``, ``question_quality_confidence``,
    and ``reasoning`` on success.  Returns ``None`` if the LLM response cannot
    be parsed/validated.

    Does not raise — parse failures are returned as ``None`` so the caller can
    decide how to handle them (e.g. fall back to ``med`` quality).
    """
    if not question_text.strip():
        return None

    tid_msg = f"ticket_id={ticket_id} " if ticket_id is not None else ""
    user_prompt = build_quality_user_prompt(quality_user_template, question_text)
    try:
        raw = provider.query(
            quality_system_template,
            user_prompt,
            gen_cfg,
            StructuredOutputKind.QUESTION_QUALITY,
        )
    except Exception as e:
        logger.warning("quality grading %sLLM call failed: %s", tid_msg, e)
        return None

    parsed = parse_quality_json(raw)
    if parsed is None:
        logger.warning("quality grading %scould not parse LLM output: %r", tid_msg, raw)
    return parsed
