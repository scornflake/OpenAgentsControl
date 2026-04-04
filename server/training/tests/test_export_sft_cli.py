"""CLI tests for export-sft (argparse defaults)."""

from __future__ import annotations

import unittest

from training.data.cli import build_parser


class TestExportSftCli(unittest.TestCase):
    def test_default_min_quality_med(self) -> None:
        p = build_parser()
        args = p.parse_args(["export-sft", "--dataset-dir", "data/datasets/x"])
        self.assertEqual(args.min_quality, "med")
        self.assertTrue(args.only_assistant)

    def test_no_only_assistant_disables_filter(self) -> None:
        p = build_parser()
        args = p.parse_args(["export-sft", "--dataset-dir", "d", "--no-only-assistant"])
        self.assertFalse(args.only_assistant)

    def test_min_quality_choices(self) -> None:
        p = build_parser()
        args = p.parse_args(["export-sft", "--dataset-dir", "d", "--min-quality", "high"])
        self.assertEqual(args.min_quality, "high")

    def test_invalid_min_quality_errors(self) -> None:
        p = build_parser()
        with self.assertRaises(SystemExit):
            p.parse_args(["export-sft", "--dataset-dir", "d", "--min-quality", "bogus"])


if __name__ == "__main__":
    unittest.main()
