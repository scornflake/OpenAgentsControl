"""Tests for stage-2 body / signature / trailer stripping."""

from __future__ import annotations

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from training.zendesk.body_strip import (
    BodyStripConfig,
    load_body_strip_config,
    strip_one_text,
)
from training.zendesk.fields_config import ProjectionError
from training.zendesk.strip_violations import violations_post_strip

_DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml"


class LoadConfigTests(unittest.TestCase):
    def test_load_default_yaml(self) -> None:
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        self.assertIsInstance(cfg, BodyStripConfig)
        self.assertEqual(cfg.schema_version, 2)
        self.assertTrue(cfg.enabled)
        self.assertTrue(cfg.signature.enabled)
        self.assertIn("shinywhitebox", cfg.signature.company_line_substrings)
        self.assertTrue(cfg.signature.tail_name_company_enabled)
        self.assertTrue(cfg.signature.tail_regards_comma_company_enabled)
        self.assertTrue(cfg.boilerplate.strip_followup_opener)
        self.assertTrue(cfg.boilerplate.strip_reply_above_delimiter)
        self.assertEqual(cfg.boilerplate.reply_above_max_lines_below, 12)
        self.assertTrue(cfg.diagnostics.strip_csat_subject)
        self.assertEqual(cfg.violations.footer_preserve_url_hosts, frozenset())
        self.assertTrue(cfg.forwarded_strip.enabled)
        self.assertEqual(cfg.forwarded_strip.max_rounds, 4)


class ForwardedMessageStripTests(unittest.TestCase):
    """Gmail ``Forwarded message`` routing strip + AVG footer (substring_markers)."""

    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_case_a_forward_only_avg_footer_stripped(self) -> None:
        """Ticket 100039 pattern: entire comment is forward + AVG; routing gone; AVG removed by pipeline."""
        text = (
            "---------- Forwarded message ---------\n"
            "From: Ivanna Zita <ivanna41@gmail.com>\n"
            "Date: Thu, Aug 3, 2023 at 3:05 PM\n"
            "Subject: .8.2023\n"
            "To: <zitaied@telus.net>\n\n"
            "Virus-free.www.avg.com (http://www.avg.com/email-signature?...)"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Subject: .8.2023", got)
        self.assertNotIn("Virus-free", got)
        self.assertNotIn("From:", got)
        self.assertNotIn("Date:", got)
        self.assertNotIn("To:", got)
        self.assertNotIn("Forwarded message", got)

    def test_case_b_customer_text_and_forwarded_body(self) -> None:
        """Ticket 106638 pattern: customer prose, then forward block with body."""
        text = (
            "Stop charging this credit card. It is closed.\n"
            "I do not remember purchasing from your company.\n\n"
            "---------- Forwarded message ---------\n"
            "From: shinywhitebox ltd <failed-payments@stripe.com>\n"
            "Date: Fri, 1 Jan 2021 at 10:00 AM\n"
            "Subject: Your payment of $XX was declined\n"
            "To: <customer@example.com>\n\n"
            "Your payment for subscription XYZ was declined."
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Stop charging this credit card", got)
        self.assertIn("Subject: Your payment of $XX was declined", got)
        self.assertIn("Your payment for subscription XYZ was declined.", got)
        self.assertNotIn("From:", got)
        self.assertNotIn("Date:", got)
        self.assertNotIn("To:", got)
        self.assertNotIn("Forwarded message", got)


class ZendeskBoilerplateStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_followup_opener_after_diagnostics(self) -> None:
        text = (
            'This is a follow-up to your previous request #77180 "Trying to upgrade..."\n\n'
            "Hello support\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("follow-up to your previous request", got)
        self.assertIn("Hello support", got)

    def test_strips_zendesk_reply_above_line1_and_cc_below(self) -> None:
        text = (
            "##- Please type your reply above this line -##\n\n"
            "You are registered as a CC on this request (123). Reply to this email to add a comment.\n"
            "----------------------------------------------\n\n"
            "## Agent replied, on Jan 1 @ 12:00 (GMT):\n\n"
            "Hello,\n\nThanks for contacting us.\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("reply above this line", got.lower())
        self.assertNotIn("registered as a CC", got)
        self.assertIn("Thanks for contacting us", got)
        self.assertIn("Hello,", got)

    def test_strips_merge_notice_then_dash_reply_above(self) -> None:
        text = (
            'Request #99999 "Re: example" was closed and merged into this request. Last comment in request #99999:\n\n'
            "-- Please reply above this line --\n\n"
            "-----------------------------------------------------------\n\n"
            "## Support replied, on Feb 2 @ 13:00 (GMT):\n\n"
            "We can help with that.\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("merged into this request", got)
        self.assertNotIn("reply above this line", got.lower())
        self.assertIn("We can help with that", got)

    def test_does_not_strip_when_reply_above_not_whole_line(self) -> None:
        """Phrase must be a delimiter line only (not mid-sentence on same line)."""
        text = (
            "Some prose Please type your reply above this line -## is not a valid strip.\n\n"
            "Real body here.\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Some prose Please type your reply", got)
        self.assertIn("Real body here", got)

    def test_strip_reply_above_disabled_keeps_delimiter(self) -> None:
        cfg = replace(self.cfg, boilerplate=replace(self.cfg.boilerplate, strip_reply_above_delimiter=False))
        text = "##- Please type your reply above this line -##\n\nHello from support.\n"
        got = strip_one_text(text, cfg)
        self.assertIn("Please type your reply above this line", got)
        self.assertIn("Hello from support", got)


class TailRegardsCommaStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_regards_and_comma_name_company_line(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}\nRegards,\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Regards", got)
        self.assertNotIn("Neil Clayton", got)
        self.assertNotIn("shinywhitebox", got)
        self.assertIn("Body line 0", got)

    def test_strips_blank_line_between_regards_and_comma_line(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}\nRegards,\n\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Regards", got)
        self.assertNotIn("Neil Clayton", got)

    def test_strips_html_br_regards_block_like_zendesk(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}<br><br>Regards,<br>Neil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Regards", got)
        self.assertNotIn("Neil Clayton", got)

    def test_strips_single_comma_line_without_regards(self) -> None:
        """Blank line before the comma line so single-line tail strip applies (see body_strip)."""
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Neil Clayton", got)
        self.assertNotIn("shinywhitebox", got)
        self.assertIn("line 0", got)

    def test_no_strip_when_penultimate_not_allowlisted_closing(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"line {i} padding here xx\n" for i in range(12))
        text = f"{preamble}\nSee below,\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertIn("See below", got)
        self.assertIn("Neil Clayton", got)

    def test_no_strip_single_line_without_company_substring(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Neil Clayton, OtherCo Ltd"
        got = strip_one_text(text, self.cfg)
        self.assertIn("OtherCo", got)

    def test_no_strip_prefix_too_short(self) -> None:
        text = "Hi\nRegards,\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertIn("Regards", got)

    def test_regards_comma_strip_idempotent(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}\nRegards,\nNeil Clayton, shinywhitebox ltd"
        once = strip_one_text(text, self.cfg)
        twice = strip_one_text(once, self.cfg)
        self.assertEqual(once, twice)

    def test_opt_out_disables_regards_comma_strip(self) -> None:
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        sig = replace(cfg.signature, tail_regards_comma_company_enabled=False)
        cfg2 = replace(cfg, signature=sig)
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}\nRegards,\nNeil Clayton, shinywhitebox ltd"
        got = strip_one_text(text, cfg2)
        self.assertIn("Neil Clayton", got)


class TailNameCompanyStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_name_and_company_without_double_dash_line(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}\nJane Doe\nshinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Jane Doe", got)
        self.assertNotIn("shinywhitebox", got)
        self.assertIn("Body line 0", got)

    def test_tail_strips_delimiter_line_before_name_when_first_sig_skipped(self) -> None:
        """`--` not in last line fraction: delimiter pass skips; tail removes name+company and `--`."""
        text = (
            "This is a long enough preamble here.\n"
            "--\n"
            "Jane Doe\n"
            "shinywhitebox ltd"
        )
        got = strip_one_text(text, self.cfg)
        self.assertEqual(got, "This is a long enough preamble here.")

    def test_tail_does_not_strip_when_penultimate_not_person_name(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"line {i} padding here xx\n" for i in range(12))
        text = f"{preamble}\nSupport team\nshinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertIn("Support team", got)

    def test_tail_does_not_strip_when_prefix_too_short(self) -> None:
        text = "Hi\nJane Doe\nshinywhitebox ltd"
        got = strip_one_text(text, self.cfg)
        self.assertIn("Jane Doe", got)

    def test_tail_strip_idempotent(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}\nJane Doe\nshinywhitebox ltd"
        once = strip_one_text(text, self.cfg)
        twice = strip_one_text(once, self.cfg)
        self.assertEqual(once, twice)

    def test_tail_opt_out_disables_tail_strip(self) -> None:
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        sig = replace(cfg.signature, tail_name_company_enabled=False)
        cfg2 = replace(cfg, signature=sig)
        text = "This is a long enough preamble here.\nJane Doe\nshinywhitebox ltd"
        got = strip_one_text(text, cfg2)
        self.assertIn("Jane Doe", got)
        self.assertIn("shinywhitebox", got)

    def test_long_body_early_delimiter_skipped_tail_still_strips_end(self) -> None:
        """`--` too early for delimiter pass; tail removes last two lines (name + company)."""
        lines = [f"para {i} with enough chars xx" for i in range(10)]
        lines.append("--")
        lines.extend([f"mid {i} padding text here" for i in range(87)])
        lines.append("Jane Doe")
        lines.append("shinywhitebox ltd")
        text = "\n".join(lines)
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Jane Doe", got)
        self.assertNotIn("shinywhitebox", got)
        self.assertIn("para 0", got)
        self.assertIn("--", got)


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
        base = load_body_strip_config(_DEFAULT_CONFIG)
        sig = replace(
            base.signature,
            company_line_substrings=(),
        )
        cfg = replace(base, signature=sig)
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
        cfg_disabled = replace(cfg, enabled=False)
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

    def test_jane_shiny_then_follow_us_substring_after_tail(self) -> None:
        """Substring trailers must run after tail_name_company so Follow Us is not cut first."""
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}\nJane Doe\nshinywhitebox ltd\n\n**Follow Us:**\n[![fb]]"
        got = strip_one_text(text, self.cfg)
        self.assertIn("Body line 0", got)
        self.assertNotIn("Jane Doe", got)
        self.assertNotIn("Follow Us", got)

    def test_marketing_star_cut_to_eof_even_when_early_in_body(self) -> None:
        """Schema v2: line-first ** marketing cut removes from the first bad line through EOF."""
        short = "**Follow Us:**" + "x" * 200
        got = strip_one_text(short, self.cfg)
        self.assertNotIn("Follow Us", got)
        self.assertEqual(got, "")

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

    def test_discord_after_regards_long_body_strips_signature(self) -> None:
        """Ticket 109222: Discord below signature; line-start cut first, then regards strip."""
        preamble = (
            "The current website doesn't hold my original products (iShowU HD).\n\n"
            "There are links to the old apps in the footer of every page on the site.\n\n"
            "It's replacement is iShowU V6.\n"
            "You can use the code V6_UPD_S to get 33% off (subscription) or V6_UPD "
            "to get the same off a perpetual lilcense.\n\n"
            "Both are in the current store.\n"
            "Hope that helps.\n\n"
        )
        text = (
            f"{preamble}"
            "Regards,\n"
            "Neil Clayton, shinywhitebox ltd\n\n"
            "Join our community on Discord: https://discord.gg/3WkMmFwH7h\n"
        )
        got = strip_one_text(text, self.cfg)
        self.assertIn("Hope that helps", got)
        self.assertNotIn("Regards", got)
        self.assertNotIn("Neil Clayton", got)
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


class SentFromMyStripTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_strips_plain_sent_from_my_iphone(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Please cancel.\n\nSent from my iPhone"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Sent from my", got)
        self.assertIn("Please cancel", got)

    def test_strips_sent_from_my_with_leading_dash(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Matt Silva\n-Sent from my iPhone"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Sent from my", got)
        self.assertIn("Matt Silva", got)

    def test_strips_lowercase_sent_from_my(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Mary\n\nsent from my iPhone\n703-946-2892"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("sent from my", got)
        self.assertIn("703-946-2892", got)
        self.assertIn("Mary", got)

    def test_strips_html_p_sent_from_my_block(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Hello\n\n<p dir=\"auto\">Sent from my iPhone</p>\n\nThanks"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("Sent from my", got)
        self.assertIn("Hello", got)

    def test_does_not_strip_sent_from_my_perspective(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Sent from my perspective this is wrong."
        got = strip_one_text(text, self.cfg)
        self.assertIn("Sent from my perspective", got)

    def test_sent_from_strip_idempotent(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Body.\n\nSent from my iPad"
        once = strip_one_text(text, self.cfg)
        twice = strip_one_text(once, self.cfg)
        self.assertEqual(once, twice)


class FooterPreserveUrlHostsTests(unittest.TestCase):
    def setUp(self) -> None:
        base = load_body_strip_config(_DEFAULT_CONFIG)
        preserved = frozenset({"example.com"})
        viol = replace(base.violations, footer_preserve_url_hosts=preserved)
        self.cfg = replace(base, violations=viol)
        self.viol = viol

    def test_keeps_bare_https_in_footer_when_host_allowlisted(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Can you try this version please:\nhttps://dl.example.com/app.dmg\n"
        got = strip_one_text(text, self.cfg)
        self.assertIn("https://dl.example.com/app.dmg", got)
        self.assertIn("try this version", got)

    def test_still_strips_bare_https_when_host_not_allowlisted(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}See also:\nhttps://other.com/x\n"
        got = strip_one_text(text, self.cfg)
        self.assertNotIn("other.com", got)

    def test_keeps_markdown_link_in_footer_when_allowlisted(self) -> None:
        preamble = "".join(f"line {i} padding text here\n" for i in range(12))
        text = f"{preamble}Download [here](https://dl.example.com/z)\n"
        got = strip_one_text(text, self.cfg)
        self.assertIn("https://dl.example.com/z", got)

    def test_violations_post_strip_ignores_allowlisted_footer_url(self) -> None:
        preamble = "".join(f"x{i}\n" for i in range(12))
        text = f"{preamble}https://www.example.com/foo\n"
        bad = violations_post_strip(text, self.viol)
        bare = [b for b in bad if "bare http" in b]
        self.assertEqual(bare, [])


class ProjectionErrorTests(unittest.TestCase):
    def test_invalid_max_rounds(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".yaml",
            delete=False,
            encoding="utf-8",
        ) as f:
            f.write(
                "schema_version: 2\nenabled: true\n"
                "signature:\n  enabled: false\n"
                "violations:\n  tail_lines_salutation: 12\n  tail_lines_footer: 8\n"
                "  bad_star_marketing_regex: '(?i)x'\n  social_host_regex: '(?i)x'\n  max_short_footer_line: 220\n"
                "pipeline:\n  max_rounds: 0\n"
                "  marketing_star_bad_regex: '(?i)x'\n  line_start_markers: []\n"
                "  line_start_in_last_n_lines: 6\n  substring_markers: []\n  footer_substring_last_lines: 8\n"
            )
            path = Path(f.name)
        try:
            with self.assertRaises(ProjectionError):
                load_body_strip_config(path)
        finally:
            path.unlink(missing_ok=True)

    def test_footer_preserve_url_hosts_must_be_list(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".yaml",
            delete=False,
            encoding="utf-8",
        ) as f:
            f.write(
                "schema_version: 2\nenabled: true\n"
                "signature:\n  enabled: false\n"
                "violations:\n  tail_lines_salutation: 12\n  tail_lines_footer: 8\n"
                "  bad_star_marketing_regex: '(?i)x'\n  social_host_regex: '(?i)x'\n"
                "  max_short_footer_line: 220\n  footer_preserve_url_hosts: not-a-list\n"
                "pipeline:\n  max_rounds: 1\n"
                "  marketing_star_bad_regex: '(?i)x'\n  line_start_markers: []\n"
                "  line_start_in_last_n_lines: 6\n  substring_markers: []\n  footer_substring_last_lines: 8\n"
                "diagnostics:\n  enabled: false\n"
                "boilerplate:\n  strip_followup_opener: false\n"
                "reply_header_strip:\n  enabled: false\n  max_rounds: 1\n  patterns: []\n"
            )
            path = Path(f.name)
        try:
            with self.assertRaises(ProjectionError):
                load_body_strip_config(path)
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
