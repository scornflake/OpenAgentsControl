"""Tests for training.ingest.llm_steps — LLM step orchestration.

All LLM calls are stubbed via mock providers; no actual inference is required.
"""

from __future__ import annotations

import json
import unittest
from unittest.mock import MagicMock

from training.data.providers import StructuredOutputKind
from training.ingest.llm_steps import (
    build_quality_user_prompt,
    run_quality_grading,
)


def _quality_response(
    quality: str = "high",
    confidence: str = "high",
    reasoning: str = "Clear question.",
) -> str:
    return json.dumps(
        {
            "question_quality": quality,
            "question_quality_confidence": confidence,
            "reasoning": reasoning,
        }
    )


class BuildQualityUserPromptTests(unittest.TestCase):
    def test_fills_question_text(self) -> None:
        tmpl = "Grade this question:\n\n=== QUESTION ===\n{question_text}\n"
        out = build_quality_user_prompt(tmpl, "I cannot log in.")
        self.assertIn("I cannot log in.", out)
        self.assertNotIn("{question_text}", out)


class RunQualityGradingTests(unittest.TestCase):
    def _provider(self, response: str) -> MagicMock:
        p = MagicMock()
        p.query.return_value = response
        return p

    def test_returns_parsed_dict_on_success(self) -> None:
        provider = self._provider(_quality_response("high", "high"))
        result = run_quality_grading(
            "I cannot log in since yesterday.",
            quality_system_template="sys",
            quality_user_template="Grade: {question_text}",
            gen_cfg={},
            provider=provider,
        )
        assert result is not None
        self.assertEqual(result["question_quality"], "high")
        self.assertEqual(result["question_quality_confidence"], "high")
        provider.query.assert_called_once()
        self.assertEqual(
            provider.query.call_args[0][3],
            StructuredOutputKind.QUESTION_QUALITY,
        )

    def test_returns_none_on_invalid_json(self) -> None:
        provider = self._provider("not json at all")
        result = run_quality_grading(
            "Some question.",
            quality_system_template="sys",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
        )
        self.assertIsNone(result)

    def test_returns_none_on_empty_question(self) -> None:
        provider = self._provider(_quality_response())
        result = run_quality_grading(
            "",
            quality_system_template="sys",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
        )
        self.assertIsNone(result)
        provider.query.assert_not_called()

    def test_returns_none_on_provider_exception(self) -> None:
        provider = MagicMock()
        provider.query.side_effect = RuntimeError("connection refused")
        result = run_quality_grading(
            "Question text.",
            quality_system_template="sys",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
        )
        self.assertIsNone(result)

    def test_all_quality_values(self) -> None:
        for qv in ("high", "med", "low"):
            with self.subTest(quality=qv):
                provider = self._provider(_quality_response(qv, "high"))
                result = run_quality_grading(
                    "Question",
                    quality_system_template="sys",
                    quality_user_template="{question_text}",
                    gen_cfg={},
                    provider=provider,
                )
                assert result is not None
                self.assertEqual(result["question_quality"], qv)


if __name__ == "__main__":
    unittest.main()
