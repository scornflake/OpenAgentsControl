"""Tests for --write-chatml-audit audit JSONL and resolution defaults."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from datasets import Dataset

from training.train.sft import (
    _resolve_write_chatml_audit,
    _write_chatml_audit_jsonl,
)


class TestResolveWriteChatmlAudit(unittest.TestCase):
    def test_default_c_on(self) -> None:
        self.assertTrue(
            _resolve_write_chatml_audit(
                approach="C", write_chatml_audit=False, no_write_chatml_audit=False
            )
        )

    def test_default_multi_turn_on(self) -> None:
        self.assertTrue(
            _resolve_write_chatml_audit(
                approach="multi-turn", write_chatml_audit=False, no_write_chatml_audit=False
            )
        )

    def test_default_d_on(self) -> None:
        self.assertTrue(
            _resolve_write_chatml_audit(
                approach="D", write_chatml_audit=False, no_write_chatml_audit=False
            )
        )

    def test_default_summarize_on(self) -> None:
        self.assertTrue(
            _resolve_write_chatml_audit(
                approach="summarize", write_chatml_audit=False, no_write_chatml_audit=False
            )
        )

    def test_no_write_overrides_c(self) -> None:
        self.assertFalse(
            _resolve_write_chatml_audit(
                approach="C", write_chatml_audit=False, no_write_chatml_audit=True
            )
        )


class TestWriteChatmlAuditJsonl(unittest.TestCase):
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
            p = Path(td) / "chatml-audit-train.jsonl"
            _write_chatml_audit_jsonl(ds, p, approach="multi-turn")
            line = p.read_text(encoding="utf-8").strip()
            obj = json.loads(line)
            self.assertEqual(obj["approach"], "multi-turn")
            self.assertEqual(obj["ticket_id"], 42)
            self.assertEqual(obj["comment_idx"], 1)
            self.assertTrue(obj["answered"])
            self.assertEqual(len(obj["messages"]), 3)


if __name__ == "__main__":
    unittest.main()
