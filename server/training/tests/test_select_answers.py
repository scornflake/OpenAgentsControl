"""Tests for answer-selection helpers."""

from __future__ import annotations

import unittest

from training.data.select_answers import (
    answer_row_is_valid_mapping,
    build_prompt,
    parse_llm_response,
    ticket_ids_with_valid_mapping,
)


class ParseLlmResponseTests(unittest.TestCase):
    def test_answered_true_plain_best(self) -> None:
        text = """ANSWERED: true
BEST: 3
CONFIDENCE: high
REASON: Clear and complete."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 3)
        self.assertEqual(got["confidence"], "high")
        self.assertEqual(got["reasoning"], "Clear and complete.")

    def test_answered_true_best_comment_prefix(self) -> None:
        text = """ANSWERED: true
BEST: Comment 1
CONFIDENCE: medium
REASON: Asks for the right details."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 1)
        self.assertEqual(got["confidence"], "medium")

    def test_duplicate_block_uses_first_answered_and_best(self) -> None:
        text = (
            "ANSWERED: true\nBEST: Comment 3\nCONFIDENCE: high\nREASON: First.\n"
            "ANSWERED: true\nBEST: Comment 5\nCONFIDENCE: high\nREASON: Second copy."
        )
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 3)
        self.assertEqual(got["reasoning"], "First.")

    def test_markdown_fences_stripped(self) -> None:
        text = """```json
ANSWERED: true
BEST: 2
CONFIDENCE: low
REASON: Weak thread.
```"""
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 2)
        self.assertEqual(got["confidence"], "low")

    def test_plaintext_fence_stripped(self) -> None:
        text = """```plaintext
ANSWERED: true
BEST: Comment 0
CONFIDENCE: high
REASON: Only agent reply.
```"""
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 0)

    def test_missing_answered_returns_none(self) -> None:
        self.assertIsNone(parse_llm_response("BEST: 1\nCONFIDENCE: high\nREASON: x"))

    def test_answered_false(self) -> None:
        text = """ANSWERED: false
BEST: 1
CONFIDENCE: high
REASON: Only clarifying questions."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertFalse(got["answered"])
        self.assertEqual(got["comment_idx"], 1)
        self.assertEqual(got["confidence"], "high")
        self.assertEqual(got["reasoning"], "Only clarifying questions.")

    def test_answered_false_uppercase(self) -> None:
        text = """ANSWERED: FALSE
BEST: 2
CONFIDENCE: medium
REASON: x."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertFalse(got["answered"])
        self.assertEqual(got["comment_idx"], 2)

    def test_answered_false_numeric_best_parsed(self) -> None:
        """BEST is always parsed; ANSWERED distinguishes gold vs best-effort."""
        text = """ANSWERED: false
BEST: 1
CONFIDENCE: low
REASON: No gold; index 1 is the most useful allowlisted reply."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertFalse(got["answered"])
        self.assertEqual(got["comment_idx"], 1)

    def test_answered_false_best_none_returns_none(self) -> None:
        text = """ANSWERED: false
BEST: none
CONFIDENCE: high
REASON: Legacy shape."""
        self.assertIsNone(parse_llm_response(text))

    def test_answered_true_without_integer_best_returns_none(self) -> None:
        text = """ANSWERED: true
BEST: none
CONFIDENCE: high
REASON: Inconsistent output."""
        self.assertIsNone(parse_llm_response(text))


class AnswerRowValidMappingTests(unittest.TestCase):
    def test_llm_parse_fail_stub_not_valid(self) -> None:
        self.assertFalse(
            answer_row_is_valid_mapping(
                {"ticket_id": 1, "source": "llm_parse_fail", "parse_failed": True}
            )
        )

    def test_source_llm_parse_fail_without_flag(self) -> None:
        self.assertFalse(answer_row_is_valid_mapping({"ticket_id": 1, "source": "llm_parse_fail"}))

    def test_llm_and_auto_valid(self) -> None:
        self.assertTrue(answer_row_is_valid_mapping({"ticket_id": 1, "source": "llm"}))
        self.assertTrue(answer_row_is_valid_mapping({"ticket_id": 1, "source": "auto"}))

    def test_ticket_ids_with_valid_mapping_filters_stubs(self) -> None:
        by_t = {
            10: {"ticket_id": 10, "source": "llm"},
            20: {"ticket_id": 20, "source": "llm_parse_fail", "parse_failed": True},
        }
        self.assertEqual(ticket_ids_with_valid_mapping(by_t), {10})


class BuildPromptTests(unittest.TestCase):
    def test_agent_comment_indices_substituted(self) -> None:
        template = (
            "Tags: {tags}\n{formatted_comments}\n"
            "Allowlist: {agent_comment_indices}\n"
            "Subj: {subject}\n"
        )
        ticket = {"subject": "S", "status": "open", "tags": ["a"]}
        out = build_prompt(
            template,
            ticket,
            "Comment 0 [Agent]: hi",
            "1, 3, 5",
        )
        self.assertIn("Allowlist: 1, 3, 5", out)
        self.assertIn("Comment 0 [Agent]: hi", out)
        self.assertIn("Tags: a", out)
        self.assertIn("Subj: S", out)


if __name__ == "__main__":
    unittest.main()
