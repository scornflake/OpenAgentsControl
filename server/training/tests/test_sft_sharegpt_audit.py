"""Tests for --write-sharegpt audit JSONL and resolution defaults."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from datasets import Dataset

from training.train.sft import (
    _resolve_write_sharegpt,
    _write_sharegpt_audit_jsonl,
)


class TestResolveWriteSharegpt(unittest.TestCase):
    def test_default_c_on(self) -> None:
        self.assertTrue(
            _resolve_write_sharegpt(approach="C", write_sharegpt=False, no_write_sharegpt=False)
        )

    def test_default_d_on(self) -> None:
        self.assertTrue(
            _resolve_write_sharegpt(approach="D", write_sharegpt=False, no_write_sharegpt=False)
        )

    def test_default_a_off(self) -> None:
        self.assertFalse(
            _resolve_write_sharegpt(approach="A", write_sharegpt=False, no_write_sharegpt=False)
        )

    def test_default_b_off(self) -> None:
        self.assertFalse(
            _resolve_write_sharegpt(approach="B", write_sharegpt=False, no_write_sharegpt=False)
        )

    def test_explicit_write_for_a(self) -> None:
        self.assertTrue(
            _resolve_write_sharegpt(approach="A", write_sharegpt=True, no_write_sharegpt=False)
        )

    def test_no_write_overrides_c(self) -> None:
        self.assertFalse(
            _resolve_write_sharegpt(approach="C", write_sharegpt=False, no_write_sharegpt=True)
        )


class TestWriteSharegptAuditJsonl(unittest.TestCase):
    def test_writes_expected_keys(self) -> None:
        ds = Dataset.from_list(
            [
                {
                    "ticket_id": 42,
                    "comment_idx": 1,
                    "answered": True,
                    "messages": [
                        {"role": "system", "content": "s"},
                        {"role": "user", "content": "u"},
                        {"role": "assistant", "content": "a"},
                    ],
                    "ticket_prompt": "u",
                }
            ]
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sharegpt-train.jsonl"
            _write_sharegpt_audit_jsonl(ds, p, approach="C")
            line = p.read_text(encoding="utf-8").strip()
            obj = json.loads(line)
            self.assertEqual(obj["approach"], "C")
            self.assertEqual(obj["ticket_id"], 42)
            self.assertEqual(obj["comment_idx"], 1)
            self.assertTrue(obj["answered"])
            self.assertEqual(len(obj["messages"]), 3)


if __name__ == "__main__":
    unittest.main()
