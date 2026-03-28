"""Tests for Stage 10 preflight confirmation and platinum overlap counts."""

from __future__ import annotations

import io
import unittest
from pathlib import Path
from unittest.mock import patch

from training.train.evaluate import _platinum_counts_for_rows, run_preflight_confirm


class _FakeLog:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def info(self, msg: str) -> None:
        self.lines.append(msg)


class TestPlatinumCounts(unittest.TestCase):
    def test_overlap_counts(self) -> None:
        rows = [
            {"ticket_id": 1},
            {"ticket_id": 2},
            {"ticket_id": 3},
        ]
        platinum = {1: object(), 3: object()}
        pg, sf = _platinum_counts_for_rows(rows, platinum)
        self.assertEqual(pg, 2)
        self.assertEqual(sf, 1)

    def test_empty_platinum_all_sft(self) -> None:
        rows = [{"ticket_id": 1}, {"ticket_id": 2}]
        pg, sf = _platinum_counts_for_rows(rows, {})
        self.assertEqual(pg, 0)
        self.assertEqual(sf, 2)


class TestPreflightConfirm(unittest.TestCase):
    def test_auto_yes_skips_input(self) -> None:
        log = _FakeLog()

        def _boom(_prompt: str = "") -> str:
            raise AssertionError("input() should not be called when auto_yes=True")

        with patch("builtins.input", _boom):
            run_preflight_confirm(
                log=log,
                platinum_path=Path("/tmp/platinum.jsonl"),
                platinum={1: object()},
                ds_def=[
                    ("ds_a", [{"ticket_id": 1}, {"ticket_id": 2}]),
                ],
                dataset_dir=Path("/data/ds"),
                exp_name="exp",
                auto_yes=True,
            )

    def test_no_confirmation_without_yes_exits(self) -> None:
        log = _FakeLog()
        stdin = io.StringIO("n\n")
        with patch("builtins.input", lambda _p="": stdin.readline().strip()):
            with self.assertRaises(SystemExit):
                run_preflight_confirm(
                    log=log,
                    platinum_path=Path("/p.jsonl"),
                    platinum={},
                    ds_def=[("x", [])],
                    dataset_dir=Path("/d"),
                    exp_name="e",
                    auto_yes=False,
                )

    def test_yes_continues(self) -> None:
        log = _FakeLog()
        stdin = io.StringIO("yes\n")
        with patch("builtins.input", lambda _p="": stdin.readline().strip()):
            run_preflight_confirm(
                log=log,
                platinum_path=Path("/p.jsonl"),
                platinum={},
                ds_def=[("x", [])],
                dataset_dir=Path("/d"),
                exp_name="e",
                auto_yes=False,
            )


if __name__ == "__main__":
    unittest.main()
