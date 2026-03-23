"""Tests for answer-selection helpers."""

from __future__ import annotations

import unittest

from training.data.select_answers import build_prompt, parse_llm_response


class ParseLlmResponseTests(unittest.TestCase):
    def test_plain_best_line(self) -> None:
        text = """BEST: 3
CONFIDENCE: high
REASON: Clear and complete."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertEqual(got["comment_idx"], 3)
        self.assertEqual(got["confidence"], "high")
        self.assertEqual(got["reasoning"], "Clear and complete.")

    def test_best_comment_prefix(self) -> None:
        text = """BEST: Comment 1
CONFIDENCE: medium
REASON: Asks for the right details."""
        got = parse_llm_response(text)
        assert got is not None
        self.assertEqual(got["comment_idx"], 1)
        self.assertEqual(got["confidence"], "medium")

    def test_duplicate_block_uses_first_best(self) -> None:
        text = (
            "BEST: Comment 3\nCONFIDENCE: high\nREASON: First.\n"
            "BEST: Comment 3\nCONFIDENCE: high\nREASON: Second copy."
        )
        got = parse_llm_response(text)
        assert got is not None
        self.assertEqual(got["comment_idx"], 3)
        self.assertEqual(got["reasoning"], "First.")

    def test_markdown_fences_stripped(self) -> None:
        text = """```json
BEST: 2
CONFIDENCE: low
REASON: Weak thread.
```"""
        got = parse_llm_response(text)
        assert got is not None
        self.assertEqual(got["comment_idx"], 2)
        self.assertEqual(got["confidence"], "low")

    def test_plaintext_fence_stripped(self) -> None:
        text = """```plaintext
BEST: Comment 0
CONFIDENCE: high
REASON: Only agent reply.
```"""
        got = parse_llm_response(text)
        assert got is not None
        self.assertEqual(got["comment_idx"], 0)

    def test_missing_best_returns_none(self) -> None:
        self.assertIsNone(parse_llm_response("CONFIDENCE: high\nREASON: x"))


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
