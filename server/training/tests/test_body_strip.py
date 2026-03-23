"""Tests for stage-2 body / signature / trailer stripping."""

from __future__ import annotations

import unittest
from pathlib import Path

from training.zendesk.body_strip import (
    BodyStripConfig,
    SignatureStripConfig,
    TrailerStripConfig,
    load_body_strip_config,
    strip_one_text,
)
from training.zendesk.fields_config import ProjectionError


_DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml"


class LoadConfigTests(unittest.TestCase):
    def test_load_default_yaml(self) -> None:
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        self.assertIsInstance(cfg, BodyStripConfig)
        self.assertTrue(cfg.enabled)
        self.assertTrue(cfg.signature.enabled)
        self.assertIn("shinywhitebox", cfg.signature.company_line_substrings)


class SignatureStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_standard_email_sig_with_crlf(self) -> None:
        text = (
            "Hi,\n\nWe will fix this soon.\n\n"
            "--\r\nRobert Bullen\r\nshinywhitebox ltd\r\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertEqual(got, "Hi,\n\nWe will fix this soon.")
        self.assertNotIn("Robert", got)

    def test_no_strip_long_dash_separator(self) -> None:
        text = (
            "Problem Description: Hi,\n\nThanks.\n"
            "--------------------------------------------\n"
            "Model Name: MacBook Pro\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("--------------------------------------------", got)

    def test_no_strip_when_delimiter_too_early(self) -> None:
        lines = ["--", "Robert Bullen", "shinywhitebox ltd"]
        lines.extend([f"paragraph {i} with enough chars xx" for i in range(25)])
        text = "\n".join(lines)
        got = strip_one_text(text, self.cfg)
        self.assertIn("--", got)
        self.assertIn("paragraph 24", got)

    def test_no_strip_lone_company_line_without_comma_or_prior_name(self) -> None:
        body = "Hi\n\n" + "".join(f"line {i}\n" for i in range(12)) + "--\nshinywhitebox ltd\n"
        got = strip_one_text(body, self.cfg)
        self.assertIn("--", got)
        self.assertIn("shinywhitebox", got)

    def test_no_strip_without_company_allowlist_match(self) -> None:
        text = (
            "Hello,\n\nThanks.\n\n"
            "--\n"
            "Jane Doe\n"
            "Other Company Inc\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Other Company", got)
        self.assertIn("--", got)

    def test_empty_company_substrings_does_not_strip_on_delimiter(self) -> None:
        cfg = BodyStripConfig(
            schema_version=1,
            enabled=True,
            signature=SignatureStripConfig(
                enabled=True,
                delimiter_line="--",
                min_prefix_chars=5,
                delimiter_in_last_line_fraction=0.4,
                max_lines_after_delimiter=40,
                company_line_substrings=(),
            ),
            trailer=TrailerStripConfig(
                enabled=False,
                markers=(),
                marker_in_last_chars_fraction=0.35,
                line_start_markers=(),
                line_start_in_last_n_lines=6,
            ),
        )
        body = "Hi\n\n" + "".join(f"line {i} padding text\n" for i in range(12)) + "--\nJane\nAcme\n"
        got = strip_one_text(body, cfg)
        self.assertIn("--", got)
        self.assertIn("Jane", got)

    def test_strips_after_company_even_with_long_footer(self) -> None:
        """Like ticket 31097: -- / name / shinywhitebox / blanks / Follow Us / long line."""
        long_icons = (
            "[![shinywhitebox Facebook](http://static.example/f.png)]"
            "(https://www.facebook.com/pages/Shinywhitebox/519887758057070)"
        )
        # Enough lines before "--" so delimiter sits in the last 40% of lines (see delimiter_in_last_line_fraction).
        preamble = "Hi Colin,\n\n" + "".join(f"Body paragraph {i} with some text.\n" for i in range(12))
        text = (
            f"{preamble}\nSorry for the inconvenience.\n\n\n"
            "--\n"
            "Robert Bullen\n"
            "shinywhitebox ltd\n\n\n"
            "**Follow Us:**\n"
            f"{long_icons}\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Hi Colin", got)
        self.assertIn("Body paragraph 0", got)
        self.assertNotIn("Robert", got)
        self.assertNotIn("Follow Us", got)
        self.assertNotIn("facebook.com", got)

    def test_master_disabled_returns_unchanged(self) -> None:
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        cfg_disabled = BodyStripConfig(
            schema_version=cfg.schema_version,
            enabled=False,
            signature=cfg.signature,
            trailer=cfg.trailer,
        )
        text = "a\r\n--\r\nb\r\nshinywhitebox\r\n"
        got = strip_one_text(text, cfg_disabled)
        self.assertEqual(got, text)


class TrailerStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_follow_us_in_trailing_fraction(self) -> None:
        preamble = "Word " * 40 + "\n\n"
        text = preamble + "**Follow Us:**\n[![fb]]"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Follow Us", got)
        self.assertTrue(got.strip().startswith("Word"))

    def test_no_strip_when_marker_only_in_first_part(self) -> None:
        short = "x" * 12 + " **Follow Us:** more"
        got = strip_one_text(short, self.cfg)
        self.assertIn("Follow Us", got)

    def test_discord_footer_short_message_uses_line_start_rule(self) -> None:
        text = (
            "Regards,\n"
            "Neil Clayton, shinywhitebox ltd\n"
            "\n"
            "Join our community on Discord: https://discord.gg/3WkMmFwH7h\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertEqual(got, "Regards,\nNeil Clayton, shinywhitebox ltd")
        self.assertNotIn("Discord", got)

    def test_no_strip_discord_line_not_in_last_n_lines(self) -> None:
        filler = "\n".join(f"paragraph {i} about something else" for i in range(20))
        text = (
            "Join our community on Discord: https://x.test\n\n"
            f"{filler}\n\n"
            "Final line without discord.\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Join our community", got)


class ProjectionErrorTests(unittest.TestCase):
    def test_invalid_fraction(self) -> None:
        import tempfile

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".yaml",
            delete=False,
            encoding="utf-8",
        ) as f:
            f.write(
                "schema_version: 1\nenabled: true\n"
                "signature:\n  enabled: false\n"
                "trailers:\n  enabled: true\n  markers: [x]\n"
                "  marker_must_be_in_last_chars_fraction: 0\n"
            )
            path = Path(f.name)
        try:
            with self.assertRaises(ProjectionError):
                load_body_strip_config(path)
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
