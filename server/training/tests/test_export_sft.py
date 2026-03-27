"""Tests for SFT export helpers (temporal split, as-of parsing)."""

from __future__ import annotations

import inspect
import unittest
from datetime import datetime, timezone

from training.data.export_sft import assign_temporal_split, parse_as_of_cli, run_export_sft


class TestExportSft(unittest.TestCase):
    def test_run_export_sft_no_approach_parameter(self) -> None:
        sig = inspect.signature(run_export_sft)
        self.assertNotIn("approach", sig.parameters)

    def test_assign_temporal_split_ordering(self) -> None:
        a = {"ticket_id": 1, "__ts__": datetime(2020, 1, 1, tzinfo=timezone.utc)}
        b = {"ticket_id": 2, "__ts__": datetime(2021, 1, 1, tzinfo=timezone.utc)}
        c = {"ticket_id": 3, "__ts__": datetime(2022, 1, 1, tzinfo=timezone.utc)}
        pairs = assign_temporal_split([c, a, b], train_ratio=0.34, val_ratio=0.34, test_ratio=0.32)
        self.assertEqual([p[0]["ticket_id"] for p in pairs], [1, 2, 3])
        self.assertEqual([p[1] for p in pairs], ["train", "val", "test"])

    def test_parse_as_of_date_only(self) -> None:
        dt = parse_as_of_cli("2024-06-15")
        self.assertIsNotNone(dt)
        assert dt is not None
        self.assertEqual(dt.year, 2024)
        self.assertEqual(dt.month, 6)
        self.assertEqual(dt.day, 15)
        self.assertEqual(dt.hour, 23)

    def test_parse_as_of_none(self) -> None:
        self.assertIsNone(parse_as_of_cli(None))
        self.assertIsNone(parse_as_of_cli(""))


if __name__ == "__main__":
    unittest.main()
