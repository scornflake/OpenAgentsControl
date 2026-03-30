"""Tests for training.data.quality_schema — question quality grading schema."""

from __future__ import annotations

import json
import unittest

from training.data.quality_schema import QUALITY_JSON_SCHEMA, parse_quality_json


def _q(
    question_quality: str = "high",
    question_quality_confidence: str = "high",
    reasoning: str = "Clear, specific question.",
) -> str:
    return json.dumps(
        {
            "question_quality": question_quality,
            "question_quality_confidence": question_quality_confidence,
            "reasoning": reasoning,
        }
    )


class QualitySchemaParseTests(unittest.TestCase):
    def test_high_high_accepted(self) -> None:
        got = parse_quality_json(_q("high", "high"))
        assert got is not None
        self.assertEqual(got["question_quality"], "high")
        self.assertEqual(got["question_quality_confidence"], "high")

    def test_med_high_accepted(self) -> None:
        got = parse_quality_json(_q("med", "high"))
        assert got is not None
        self.assertEqual(got["question_quality"], "med")

    def test_low_low_accepted(self) -> None:
        got = parse_quality_json(_q("low", "low"))
        assert got is not None
        self.assertEqual(got["question_quality"], "low")
        self.assertEqual(got["question_quality_confidence"], "low")

    def test_invalid_question_quality_rejected(self) -> None:
        self.assertIsNone(parse_quality_json(_q("medium", "high")))  # "medium" not in enum

    def test_invalid_confidence_rejected(self) -> None:
        self.assertIsNone(parse_quality_json(_q("high", "medium")))  # "medium" not in confidence enum

    def test_missing_question_quality_rejected(self) -> None:
        obj = {"question_quality_confidence": "high", "reasoning": "ok"}
        self.assertIsNone(parse_quality_json(json.dumps(obj)))

    def test_missing_reasoning_rejected(self) -> None:
        obj = {"question_quality": "high", "question_quality_confidence": "high"}
        self.assertIsNone(parse_quality_json(json.dumps(obj)))

    def test_extra_field_rejected(self) -> None:
        obj = {
            "question_quality": "high",
            "question_quality_confidence": "high",
            "reasoning": "ok",
            "extra_field": "bad",
        }
        self.assertIsNone(parse_quality_json(json.dumps(obj)))

    def test_markdown_fence_stripped(self) -> None:
        text = "```json\n" + _q("med", "low", "Borderline question.") + "\n```"
        got = parse_quality_json(text)
        assert got is not None
        self.assertEqual(got["question_quality"], "med")

    def test_not_json_returns_none(self) -> None:
        self.assertIsNone(parse_quality_json("This is not JSON at all."))

    def test_empty_string_returns_none(self) -> None:
        self.assertIsNone(parse_quality_json(""))

    def test_all_quality_values_accepted(self) -> None:
        for qv in ("high", "med", "low"):
            with self.subTest(quality=qv):
                got = parse_quality_json(_q(qv, "high"))
                self.assertIsNotNone(got)

    def test_all_confidence_values_accepted(self) -> None:
        for cv in ("high", "low"):
            with self.subTest(confidence=cv):
                got = parse_quality_json(_q("high", cv))
                self.assertIsNotNone(got)


class QualitySchemaStructureTests(unittest.TestCase):
    def test_required_keys_present_in_schema(self) -> None:
        required = QUALITY_JSON_SCHEMA.get("required", [])
        self.assertIn("question_quality", required)
        self.assertIn("question_quality_confidence", required)
        self.assertIn("reasoning", required)

    def test_no_additional_properties(self) -> None:
        self.assertFalse(QUALITY_JSON_SCHEMA.get("additionalProperties", True))


if __name__ == "__main__":
    unittest.main()
