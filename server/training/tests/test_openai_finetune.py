"""Tests for OpenAI fine-tune JSONL stripping and validation."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import tiktoken

from training.zendesk.ticket_field_tokens import DEFAULT_TIKTOKEN_ENCODING

from training.train.openai_finetune import (
    MIN_OPENAI_SFT_EXAMPLES,
    _format_job_failure_report,
    strip_jsonl_line_to_openai,
    validate_messages,
    write_stripped_openai_jsonl,
)


class FailureReportTests(unittest.TestCase):
    def test_format_includes_job_error_and_event_messages(self) -> None:
        report = _format_job_failure_report(
            {"code": "invalid_file_format", "message": "bad file"},
            [
                {"level": "error", "message": "Example 1001: no assistant tokens."},
                {"level": "info", "message": "ignored"},
            ],
        )
        self.assertIn("invalid_file_format", report)
        self.assertIn("bad file", report)
        self.assertIn("Example 1001", report)


class StripJsonlTests(unittest.TestCase):
    def test_strip_removes_extra_keys(self) -> None:
        row = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "yo"},
            ],
            "ticket_id": 42,
            "ticket_prompt": "x",
            "approach": "multi-turn",
        }
        out = strip_jsonl_line_to_openai(row, line_no=1)
        self.assertEqual(out, {"messages": row["messages"]})

    def test_validate_messages_rejects_bad_role(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            validate_messages(
                [{"role": "narrator", "content": "hello"}],
                line_no=3,
            )
        self.assertIn("unsupported role", str(ctx.exception).lower())

    def test_validate_messages_requires_non_empty(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            validate_messages([], line_no=1)
        self.assertIn("non-empty", str(ctx.exception).lower())

    def test_write_stripped_enforces_min_lines(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            src = tmp_path / "train.jsonl"
            one = {
                "messages": [
                    {"role": "user", "content": "u"},
                    {"role": "assistant", "content": "a"},
                ]
            }
            src.write_text(json.dumps(one) + "\n", encoding="utf-8")
            dst = tmp_path / "out.jsonl"
            with self.assertRaises(SystemExit) as ctx:
                write_stripped_openai_jsonl(
                    src, dst, min_lines=MIN_OPENAI_SFT_EXAMPLES, max_example_tokens=0
                )
            self.assertIn("at least", str(ctx.exception).lower())

    def test_write_stripped_ok_when_enough_lines(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            src = tmp_path / "train.jsonl"
            one = {
                "messages": [
                    {"role": "user", "content": "u"},
                    {"role": "assistant", "content": "a"},
                ]
            }
            lines = "\n".join(json.dumps(one) for _ in range(MIN_OPENAI_SFT_EXAMPLES))
            src.write_text(lines + "\n", encoding="utf-8")
            dst = tmp_path / "out.jsonl"
            n, skipped = write_stripped_openai_jsonl(
                src, dst, min_lines=MIN_OPENAI_SFT_EXAMPLES, max_example_tokens=0
            )
            self.assertEqual(skipped, 0)
            self.assertEqual(n, MIN_OPENAI_SFT_EXAMPLES)
            text = dst.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(text), MIN_OPENAI_SFT_EXAMPLES)
            for line in text:
                obj = json.loads(line)
                self.assertEqual(set(obj.keys()), {"messages"})

    def test_write_stripped_skips_example_over_max_total_tokens(self) -> None:
        enc = tiktoken.get_encoding(DEFAULT_TIKTOKEN_ENCODING)
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            src = tmp_path / "train.jsonl"
            huge_user = "x" * 50_000
            row_huge = {
                "messages": [
                    {"role": "user", "content": huge_user},
                    {"role": "assistant", "content": "ok"},
                ]
            }
            small = {
                "messages": [
                    {"role": "user", "content": "u"},
                    {"role": "assistant", "content": "a"},
                ]
            }
            lines = [json.dumps(small)] * MIN_OPENAI_SFT_EXAMPLES + [json.dumps(row_huge)]
            src.write_text("\n".join(lines) + "\n", encoding="utf-8")
            dst = tmp_path / "out.jsonl"
            n, skipped = write_stripped_openai_jsonl(
                src,
                dst,
                min_lines=MIN_OPENAI_SFT_EXAMPLES,
                enc=enc,
                max_example_tokens=1000,
            )
            self.assertEqual(skipped, 1)
            self.assertEqual(n, MIN_OPENAI_SFT_EXAMPLES)


if __name__ == "__main__":
    unittest.main()
