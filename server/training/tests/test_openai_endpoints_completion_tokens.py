"""Tests for completion_tokens_param / completion_token_limit_kwargs."""

from __future__ import annotations

import unittest

from training.openai_endpoints import completion_token_limit_kwargs


class TestCompletionTokenLimitKwargs(unittest.TestCase):
    def test_max_tokens(self) -> None:
        self.assertEqual(completion_token_limit_kwargs(1024, "max_tokens"), {"max_tokens": 1024})

    def test_max_completion_tokens(self) -> None:
        self.assertEqual(
            completion_token_limit_kwargs(1024, "max_completion_tokens"),
            {"max_completion_tokens": 1024},
        )

    def test_invalid_raises(self) -> None:
        with self.assertRaises(ValueError):
            completion_token_limit_kwargs(10, "other")


if __name__ == "__main__":
    unittest.main()
