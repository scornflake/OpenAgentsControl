"""Tests for analyze_sft_noise module."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import tiktoken

from training.data.analyze_sft_noise import (
    _analyze_row,
    _aggregate_stats,
    _compute_percentile,
    _count_tokens,
    _detect_noise_dumps,
    _extract_last_agent_content,
    _extract_user_turns,
    _format_report,
    analyze_file,
    NoiseFinding,
    RowMetrics,
)


class TokenCountingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.enc = tiktoken.get_encoding("o200k_base")

    def test_basic_token_count(self) -> None:
        text = "Hello world"
        count = _count_tokens(text, self.enc)
        self.assertIsInstance(count, int)
        self.assertGreater(count, 0)

    def test_empty_string(self) -> None:
        count = _count_tokens("", self.enc)
        self.assertEqual(count, 0)


class ExtractTurnsTests(unittest.TestCase):
    def test_extract_user_turns(self) -> None:
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there"},
            {"role": "user", "content": "How are you?"},
        ]
        turns = _extract_user_turns(messages)
        self.assertEqual(turns, ["Hello", "How are you?"])

    def test_extract_last_agent_content(self) -> None:
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "First response"},
            {"role": "assistant", "content": "Last response"},
        ]
        content = _extract_last_agent_content(messages)
        self.assertEqual(content, "Last response")

    def test_no_agent_content(self) -> None:
        messages = [{"role": "user", "content": "Hello"}]
        content = _extract_last_agent_content(messages)
        self.assertEqual(content, "")


class NoiseDumpDetectionTests(unittest.TestCase):
    def test_machine_info_dump_detected(self) -> None:
        """Massive machine info dump should be detected."""
        text = (
            """
        Machine Info
        ====================================
        Software:

          System Software Overview:

            System Version: macOS 13.5.2 (22G91)
            Kernel Version: Darwin 22.6.0
            Boot Volume: Macintosh HD
            Boot Mode: Normal
            Computer Name: testMacBook Pro
            User Name: test (test)
            Secure Virtual Memory: Enabled
            System Integrity Protection: Enabled
            Time since boot: 8 hours, 33 minutes

        Accessibility:

          Accessibility Information:

            Cursor Magnification: Off
            Display: Black on White
        """
            * 5
        )  # Make it substantial
        findings = _detect_noise_dumps(text)
        self.assertTrue(len(findings) > 0, "Should detect machine_info dump")
        kinds = [f.kind for f in findings]
        self.assertTrue(
            any("machine_info" in k or "system_software" in k for k in kinds)
        )

    def test_short_mention_not_detected(self) -> None:
        """Short mention of Machine Info should NOT be detected."""
        text = "Can you help me with Machine Info on my Mac?"
        findings = _detect_noise_dumps(text)
        machine_findings = [
            f
            for f in findings
            if "machine_info" in f.kind or "system_software" in f.kind
        ]
        self.assertEqual(len(machine_findings), 0, "Short mention should not be a dump")

    def test_paddle_reseller_detected(self) -> None:
        """Paddle reseller handoff should be detected."""
        text = (
            """
        From: "shinywhitebox ltd (via Paddle.com)" 

        Subject: Your iShowU Instant order
        
        iShowU Instant
        shinywhitebox ltd

        Download 

        License key
        862B047A-B66173E4-6A4A2435-F328E5F0-6BF509C7
        """
            * 3
        )  # Make it substantial
        findings = _detect_noise_dumps(text)
        self.assertTrue(len(findings) > 0, "Should detect paddle reseller dump")
        kinds = [f.kind for f in findings]
        self.assertTrue(any("paddle" in k for k in kinds))

    def test_paddle_bot_detected(self) -> None:
        """Paddle Bot messages should be detected - 3+ consecutive Paddle Bot lines."""
        # Real Paddle Bot messages have 3+ consecutive Paddle Bot lines before Buyer:
        text = (
            """
Paddle Bot: Hi, I'm Kino, your virtual assistant
Paddle Bot: [Button]Why do I have a charge from Paddle?
Paddle Bot: Find my transaction details
Paddle Bot: Have a different question? Just ask.
Buyer: I want to make refund
"""
            * 5
        )
        findings = _detect_noise_dumps(text)
        self.assertTrue(len(findings) > 0, "Should detect paddle bot dump")

    def test_swb_banner_detected(self) -> None:
        """SWB license banners should be detected."""
        text = (
            """
        ====================================
        APP AND LICENSING DETAILS
        ====================================

        -- APP --------------------------------------------
        Build number: 1
        """
            * 10
        )
        findings = _detect_noise_dumps(text)
        kinds = [f.kind for f in findings]
        self.assertTrue(any("swb_app_licensing" in k for k in kinds))


class AnalyzeRowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.enc = tiktoken.get_encoding("o200k_base")

    def test_basic_row(self) -> None:
        row = {
            "ticket_id": 123,
            "messages": [
                {"role": "user", "content": "Hello world"},
                {"role": "assistant", "content": "Hi there"},
            ],
        }
        metrics = _analyze_row(row, self.enc)
        self.assertEqual(metrics.ticket_id, 123)
        self.assertGreater(metrics.token_count, 0)
        self.assertEqual(len(metrics.findings), 0)

    def test_noise_dump_row(self) -> None:
        machine_dump = (
            """
        Machine Info
        ====================================
        Software:
          System Software Overview:
            System Version: macOS 13.5.2
            Kernel Version: Darwin 22.6.0
            Boot Volume: Macintosh HD
            Boot Mode: Normal
            Computer Name: testMacBookPro
            User Name: test (test)
            Secure Virtual Memory: Enabled
            System Integrity Protection: Enabled
            Time since boot: 8 hours, 33 minutes
        Accessibility:
          Accessibility Information:
            Cursor Magnification: Off
            Display: Black on White
        """
            * 8
        )  # Make it big enough
        row = {
            "ticket_id": 456,
            "messages": [
                {"role": "user", "content": machine_dump},
                {"role": "assistant", "content": "Got it"},
            ],
        }
        metrics = _analyze_row(row, self.enc)
        self.assertGreater(len(metrics.findings), 0, "Should detect noise dump")
        self.assertTrue(
            any(
                "machine_info" in f.kind or "system_software" in f.kind
                for f in metrics.findings
            )
        )

    def test_quoted_content(self) -> None:
        row = {
            "ticket_id": 789,
            "messages": [
                {"role": "user", "content": "> quoted line\n> another"},
                {"role": "assistant", "content": "Response"},
            ],
        }
        metrics = _analyze_row(row, self.enc)
        self.assertEqual(metrics.quote_lines, 2)
        self.assertGreater(metrics.quote_ratio, 0)

    def test_paddle_dump(self) -> None:
        paddle_dump = (
            """
        From: "shinywhitebox ltd (via Paddle.com)" 
        Subject: Your iShowU Instant order
        iShowU Instant
        shinywhitebox ltd
        Download 
        License key
        862B047A-B66173E4-6A4A2435-F328E5F0-6BF509C7
        """
            * 8
        )
        row = {
            "ticket_id": 101,
            "messages": [
                {"role": "user", "content": paddle_dump},
                {"role": "assistant", "content": "I see"},
            ],
        }
        metrics = _analyze_row(row, self.enc)
        self.assertGreater(len(metrics.findings), 0, "Should detect paddle dump")


class PercentileTests(unittest.TestCase):
    def test_basic_percentile(self) -> None:
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        # Index is floor(len * p), clamped to last element
        self.assertEqual(
            _compute_percentile(values, 0.5), 6
        )  # floor(10 * 0.5) = index 5 = 6th element
        self.assertEqual(
            _compute_percentile(values, 0.95), 10
        )  # floor(10 * 0.95) = 9, clamped to 9

    def test_empty_list(self) -> None:
        self.assertEqual(_compute_percentile([], 0.5), 0)

    def test_single_value(self) -> None:
        self.assertEqual(_compute_percentile([42], 0.5), 42)


class AggregateStatsTests(unittest.TestCase):
    def test_empty(self) -> None:
        from training.data.analyze_sft_noise import AggregateStats

        stats = AggregateStats()
        self.assertEqual(stats.total_rows, 0)

    def test_aggregate_noise_findings(self) -> None:
        rows = [
            RowMetrics(
                ticket_id=1,
                token_count=100,
                quote_lines=0,
                total_lines=10,
                quote_ratio=0.0,
                user_content_chars=1000,
                findings=[
                    NoiseFinding(
                        kind="machine_info_dump",
                        magnitude=800,
                        density=0.8,
                        ticket_id=1,
                    )
                ],
                agent_hash=None,
            ),
            RowMetrics(
                ticket_id=2,
                token_count=200,
                quote_lines=0,
                total_lines=10,
                quote_ratio=0.0,
                user_content_chars=1000,
                findings=[
                    NoiseFinding(
                        kind="machine_info_dump",
                        magnitude=600,
                        density=0.6,
                        ticket_id=2,
                    )
                ],
                agent_hash=None,
            ),
        ]
        stats = _aggregate_stats(rows)
        self.assertEqual(stats.total_rows, 2)
        self.assertEqual(stats.noise_findings.get("machine_info_dump"), 2)
        self.assertEqual(stats.noise_char_totals.get("machine_info_dump"), 800 + 600)


class FormatReportTests(unittest.TestCase):
    def test_format_empty_report(self) -> None:
        from training.data.analyze_sft_noise import AggregateStats

        stats = AggregateStats()
        stats.total_rows = 0
        report = _format_report(stats)
        self.assertEqual(report["total_rows"], 0)
        self.assertEqual(report["token_stats"]["mean"], 0)
        self.assertEqual(report["noise_dumps"], {})


class AnalyzeFileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.enc = tiktoken.get_encoding("o200k_base")

    def test_analyze_chatml_jsonl(self) -> None:
        rows = [
            {
                "ticket_id": 1,
                "messages": [
                    {"role": "user", "content": "Hello"},
                    {"role": "assistant", "content": "Hi"},
                ],
            },
            {
                "ticket_id": 2,
                "messages": [
                    {"role": "user", "content": "How are you?"},
                    {"role": "assistant", "content": "Fine"},
                ],
            },
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as fh:
            for row in rows:
                fh.write(json.dumps(row) + "\n")
            tmp_path = Path(fh.name)

        try:
            metrics, report = analyze_file(tmp_path, self.enc)
            self.assertEqual(report["total_rows"], 2)
            self.assertGreater(report["token_stats"]["mean"], 0)
        finally:
            tmp_path.unlink()

    def test_bad_json_skipped(self) -> None:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as fh:
            fh.write('{"ticket_id": 1, "messages": []}\n')
            fh.write("not valid json\n")
            fh.write('{"ticket_id": 2, "messages": []}\n')
            tmp_path = Path(fh.name)

        try:
            metrics, report = analyze_file(tmp_path, self.enc)
            self.assertEqual(report["total_rows"], 2)
        finally:
            tmp_path.unlink()


if __name__ == "__main__":
    unittest.main()
