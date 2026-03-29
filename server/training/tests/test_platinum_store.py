"""Tests for platinum JSONL load/save and last-wins semantics."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.platinum_store import (
    PlatinumRow,
    default_platinum_path,
    is_platinum_excluded,
    load_platinum,
    platinum_ideal_for_ticket,
    remove_platinum,
    save_platinum,
    upsert_platinum,
)


class TestPlatinumStore(unittest.TestCase):
    def test_default_platinum_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = default_platinum_path(root)
            self.assertEqual(p, (root / "data" / "platinum" / "platinum.jsonl").resolve())

    def test_missing_file_returns_empty(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            self.assertEqual(load_platinum(p), {})

    def test_empty_file_returns_empty(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            p.write_text("", encoding="utf-8")
            self.assertEqual(load_platinum(p), {})

    def test_last_wins_same_ticket(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            p.write_text(
                json.dumps(
                    {
                        "ticket_id": 1,
                        "ideal_response": "first",
                        "rubric_points": [],
                        "updated_at": "2020-01-01T00:00:00Z",
                        "source": "manual",
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "ticket_id": 1,
                        "ideal_response": "second",
                        "rubric_points": [],
                        "updated_at": "2020-01-02T00:00:00Z",
                        "source": "manual",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            rows = load_platinum(p)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[1].ideal_response, "second")

    def test_save_roundtrip_and_remove(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            rows = {
                10: PlatinumRow(
                    ticket_id=10,
                    ideal_response="hello",
                    rubric_points=(),
                    updated_at="2024-01-01T12:00:00Z",
                    source="manual",
                    excluded=False,
                )
            }
            save_platinum(p, rows)
            loaded = load_platinum(p)
            self.assertEqual(loaded[10].ideal_response, "hello")
            self.assertTrue(remove_platinum(p, 10))
            self.assertEqual(load_platinum(p), {})
            self.assertFalse(remove_platinum(p, 10))

    def test_upsert(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            r = upsert_platinum(p, ticket_id=5, ideal_response="x", source="manual")
            self.assertEqual(r.ticket_id, 5)
            self.assertEqual(r.ideal_response, "x")
            loaded = load_platinum(p)
            self.assertEqual(loaded[5].ideal_response, "x")

    def test_excluded_row_parse_and_ideal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            p.write_text(
                json.dumps(
                    {
                        "ticket_id": 99,
                        "excluded": True,
                        "ideal_response": "",
                        "rubric_points": [],
                        "updated_at": "2025-01-01T00:00:00Z",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            rows = load_platinum(p)
            self.assertTrue(rows[99].excluded)
            self.assertEqual(platinum_ideal_for_ticket(rows, 99), None)
            self.assertTrue(is_platinum_excluded(rows, 99))

    def test_upsert_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "platinum.jsonl"
            upsert_platinum(p, ticket_id=7, ideal_response="", source="manual", excluded=True)
            loaded = load_platinum(p)
            self.assertTrue(loaded[7].excluded)


if __name__ == "__main__":
    unittest.main()
