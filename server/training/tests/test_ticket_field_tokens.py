"""Tests for stage-2 per-field token limits."""

from __future__ import annotations

import unittest

import tiktoken

from training.zendesk.ticket_field_tokens import (
    DEFAULT_TIKTOKEN_ENCODING,
    field_token_count,
    skip_reason_oversized_fields,
)


class FieldTokenCountTests(unittest.TestCase):
    def setUp(self) -> None:
        self.enc = tiktoken.get_encoding(DEFAULT_TIKTOKEN_ENCODING)

    def test_empty_and_none(self) -> None:
        self.assertEqual(field_token_count(None, enc=self.enc), 0)
        self.assertEqual(field_token_count("", enc=self.enc), 0)

    def test_under_threshold_returns_none(self) -> None:
        obj = {
            "ticket": {"description": "hello world"},
            "comments": [{"body": "short"}],
        }
        self.assertIsNone(
            skip_reason_oversized_fields(
                obj, enc=self.enc, max_tokens=10_000
            )
        )

    def test_description_over_threshold(self) -> None:
        huge = "x" * 200_000
        obj = {"ticket": {"description": huge}, "comments": []}
        self.assertEqual(
            skip_reason_oversized_fields(obj, enc=self.enc, max_tokens=100),
            "oversized_description",
        )

    def test_comment_index_in_reason(self) -> None:
        huge = "y" * 200_000
        obj = {
            "ticket": {"description": "ok"},
            "comments": [
                {"body": "a"},
                {"body": huge},
            ],
        }
        self.assertEqual(
            skip_reason_oversized_fields(obj, enc=self.enc, max_tokens=100),
            "oversized_comment_1",
        )

    def test_max_tokens_zero_never_skips(self) -> None:
        obj = {"ticket": {"description": "x" * 500_000}, "comments": []}
        self.assertIsNone(
            skip_reason_oversized_fields(obj, enc=self.enc, max_tokens=0)
        )


if __name__ == "__main__":
    unittest.main()
