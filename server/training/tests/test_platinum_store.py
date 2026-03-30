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
    platinum_path_for_approach,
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


class DualPlatinumStoreTests(unittest.TestCase):
    """Two-store resolution: each approach uses its own JSONL file."""

    def test_multi_turn_path_distinct_from_summarize(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p_mt = platinum_path_for_approach(root, "multi-turn")
            p_su = platinum_path_for_approach(root, "summarize")
            self.assertNotEqual(p_mt, p_su)

    def test_multi_turn_path_name(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = platinum_path_for_approach(Path(td), "multi-turn")
            self.assertEqual(p.name, "platinum_multi_turn.jsonl")

    def test_summarize_path_name(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = platinum_path_for_approach(Path(td), "summarize")
            self.assertEqual(p.name, "platinum_summarize.jsonl")

    def test_approach_does_not_read_other_store(self) -> None:
        """Data written to the multi-turn store must not appear in summarize store."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p_mt = platinum_path_for_approach(root, "multi-turn")
            p_su = platinum_path_for_approach(root, "summarize")

            upsert_platinum(p_mt, ticket_id=100, ideal_response="multi-turn ideal", source="test")
            upsert_platinum(p_su, ticket_id=200, ideal_response="summarize ideal", source="test")

            mt_rows = load_platinum(p_mt)
            su_rows = load_platinum(p_su)

            self.assertIn(100, mt_rows)
            self.assertNotIn(200, mt_rows)

            self.assertIn(200, su_rows)
            self.assertNotIn(100, su_rows)

    def test_platinum_path_for_approach_under_data_platinum(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = platinum_path_for_approach(root, "multi-turn")
            self.assertEqual(p.parent.name, "platinum")
            self.assertEqual(p.parent.parent.name, "data")

    def test_unknown_approach_normalised(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = platinum_path_for_approach(Path(td), "my-custom-approach")
            self.assertEqual(p.name, "platinum_my_custom_approach.jsonl")


if __name__ == "__main__":
    unittest.main()
