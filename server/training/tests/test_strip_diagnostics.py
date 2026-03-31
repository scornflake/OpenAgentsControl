"""Unit tests for SWB / macOS diagnostic and crash stripping."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from training.zendesk.strip_config import DiagnosticsStripConfig, load_body_strip_config
from training.zendesk.strip_common import normalize_text
from training.zendesk.strip_diagnostics import (
    merge_plus_between_alnum,
    strip_crash_subject_line,
    strip_csat_subject_line,
    strip_diagnostic_noise,
)
from training.zendesk.body_strip import strip_one_text

_HERE = Path(__file__).resolve().parent
_DEFAULT_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"
_ASSET = _HERE / "assets" / "tickets.ndjson"

_ALL_ON = DiagnosticsStripConfig(
    enabled=True,
    swb_support_bundle=True,
    swb_stacktrace_suffix=True,
    macos_crash_paste=True,
    fenced_ns_exception=True,
    strip_crash_subject=True,
    strip_csat_subject=True,
    drop_ticket_if_detected=True,
)


class StripDiagnosticNoiseTests(unittest.TestCase):
    def test_swb_bundle_prefix_kept(self) -> None:
        prefix = "Hi,\n\nThe app failed when I stopped recording.\n\n"
        bundle = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "-- APP ----------------------------------------------\n"
            "Build number: 1\n"
        )
        text = prefix + bundle
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, prefix.rstrip())
        self.assertEqual(ev, [("diagnostic", "swb_bundle")])

    def test_swb_bundle_leading_space_on_equals_line(self) -> None:
        """Ticket 107905-style: spaces before the first ==== line."""
        text = (
            "Error happened after stop.\n\n\n"
            " ====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "X\n"
        )
        out, _ = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "Error happened after stop.")
        self.assertNotIn("APP AND LICENSING", out)

    def test_swb_bundle_compressed_single_line_banner(self) -> None:
        """Ticket 43410-style: no newlines between ==== and title."""
        text = (
            "====================================APP AND LICENSING DETAILS===================================="
            "Date: 2016-05-23 ERROR DETAILS"
        )
        out, _ = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "")

    def test_swb_bundle_late_title_prose_above(self) -> None:
        """Ticket 46618-style: human text before APP AND LICENSING block."""
        text = (
            "====================================\n\n"
            "I have a ticket open already.\n\n"
            "APP AND LICENSING DETAILS\n\n"
            "====================================\n\n\n"
            "Date: 2017-07-03 19:33:50 +0000\n\n"
            "App version: 1.1.8\n"
        )
        out, _ = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "====================================\n\nI have a ticket open already.")
        self.assertNotIn("APP AND LICENSING", out)

    def test_swb_bundle_concat_mid_line(self) -> None:
        """Ticket 46819-style: prose ends flush with ==== then newline title."""
        text = (
            "Not working what do i need====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "Date: 2017-08-14 16:09:22 +0000\n"
        )
        out, _ = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "Not working what do i need")
        self.assertNotIn("APP AND LICENSING", out)

    def test_bom_before_banner_stripped_by_normalize_then_diagnostic(self) -> None:
        """Ticket 108971: BOM removed in normalize_text; strip sees standard banner."""
        raw = (
            "\ufeff ====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "-- APP\n"
        )
        norm = normalize_text(raw)
        out, _ = strip_diagnostic_noise(norm, _ALL_ON)
        self.assertEqual(out, "")
        self.assertNotIn("APP AND LICENSING", out)

    def test_swb_bundle_quoted_email_multiline(self) -> None:
        """Ticket 43800-style: `>` before each banner line."""
        prefix = "Below is a previously emailed error report.\n\n"
        bundle = (
            "> ====================================\n"
            "> APP AND LICENSING DETAILS\n"
            "> ====================================\n"
            "> \n"
            "> -- APP ----------------------------------------------\n"
            "> Date: 2016-07-26 20:25:22 +0000\n"
        )
        out, ev = strip_diagnostic_noise(prefix + bundle, _ALL_ON)
        self.assertEqual(out, prefix.rstrip())
        self.assertEqual(ev, [("diagnostic", "swb_bundle")])

    def test_swb_bundle_double_gt_quote(self) -> None:
        """Ticket 109353-style: `>>` nested quoting."""
        bundle = (
            ">> ====================================\n"
            ">> APP AND LICENSING DETAILS\n"
            ">> ====================================\n"
            ">> \n"
            ">> -- APP ----------------------------------------------\n"
            ">> Date: 2023-09-28 13:05:25 +0000\n"
        )
        out, _ = strip_diagnostic_noise(bundle, _ALL_ON)
        self.assertEqual(out, "")

    def test_swb_bundle_html_gt_entities_normalized_then_stripped(self) -> None:
        """Ticket 67317-style: Zendesk HTML uses &gt; for quoted lines."""
        raw = (
            "Hello\n\n"
            "&gt; ====================================\n\n"
            "&gt; APP AND LICENSING DETAILS\n\n"
            "&gt; ====================================\n\n"
            "&gt; \n\n"
            "&gt; -- APP ----------------------------------------------\n\n"
            "&gt; Date: 2020-09-03 13:57:12 +0000\n"
        )
        norm = normalize_text(raw)
        out, _ = strip_diagnostic_noise(norm, _ALL_ON)
        self.assertEqual(out, "Hello")
        self.assertNotIn("APP AND LICENSING", out)

    def test_swb_machine_only_bundle_truncated_no_app_section(self) -> None:
        """Ticket 43668-style: paste starts at LOCALE/MACHINE; no APP AND LICENSING line."""
        head = (
            "Please help with sync.\n\n"
            "====================================\n"
            "LOCALE DETAILS\n"
            "====================================\n\n"
            "Locale: en_US\n\n"
        )
        machine = (
            "====================================\n"
            "MACHINE DETAILS\n"
            "====================================\n\n"
            "Software:\n\n"
            "    System Software Overview:\n\n"
            "      System Version: OS X 10.11.5\n"
        )
        out, ev = strip_diagnostic_noise(head + machine, _ALL_ON)
        self.assertEqual(out, "Please help with sync.")
        self.assertEqual(ev, [("diagnostic", "swb_bundle")])

    def test_machine_banner_without_lookahead_not_stripped(self) -> None:
        """Bare MACHINE DETAILS sandwich is not enough without SWB-like body."""
        text = (
            "I need help with my machine details below.\n\n"
            "====================================\n"
            "MACHINE DETAILS\n"
            "====================================\n\n"
            "Nothing technical here.\n"
        )
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, text)
        self.assertEqual(ev, [])

    def test_locale_banner_without_machine_lookahead_not_stripped(self) -> None:
        """LOCALE DETAILS sandwich alone is not stripped without MACHINE DETAILS ahead."""
        text = (
            "Question about locales.\n\n"
            "====================================\n"
            "LOCALE DETAILS\n"
            "====================================\n\n"
            "Locale: en_US only.\n"
        )
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, text)
        self.assertEqual(ev, [])


    def test_normalize_text_strips_zd_comment_html(self) -> None:
        raw = (
            '<div class="zd-comment" dir="auto">'
            '<p dir="auto">Hello</p><p>Second line</p></div>'
        )
        got = normalize_text(raw)
        self.assertNotIn("<div", got)
        self.assertNotIn("<p", got)
        self.assertIn("Hello", got)
        self.assertIn("Second line", got)

    def test_strip_csat_subject_line(self) -> None:
        s = strip_csat_subject_line(
            "Re: Request #77180: How would you rate the support you received?",
            _ALL_ON,
        )
        self.assertEqual(s, "")
        self.assertEqual(
            strip_csat_subject_line("Real subject about audio", _ALL_ON),
            "Real subject about audio",
        )
    def test_strip_crash_subject_line_only(self) -> None:
        subj = strip_crash_subject_line("Crashed Thread: 28", _ALL_ON)
        self.assertEqual(subj, "")
        self.assertEqual(strip_crash_subject_line("Real subject here", _ALL_ON), "Real subject here")

    def test_swb_bundle_only_body_empty(self) -> None:
        bundle = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "tail\n"
        )
        out, ev = strip_diagnostic_noise(bundle, _ALL_ON)
        self.assertEqual(out, "")
        self.assertEqual(ev, [("diagnostic", "swb_bundle")])

    def test_swb_stacktrace_suffix(self) -> None:
        head = "iShowU Studio\n\nError\n\nSomething broke.\n\n"
        tail = (
            "Generated exception specifically for backtrace (**this is for context only**)\n"
            "Stacktrace:\n0   CoreFoundation\n"
        )
        out, ev = strip_diagnostic_noise(head + tail, _ALL_ON)
        self.assertEqual(out, head.rstrip())
        self.assertIn("swb_stacktrace", [e[1] for e in ev])

    def test_mac_translated_report(self) -> None:
        head = "Every time. Error log below. Thank you!\n\n"
        dash = "-------------------------------------\n"
        mid = "Translated Report (Full Report Below)\n-------------------------------------\n\nProcess: iShowU\n"
        out, ev = strip_diagnostic_noise(head + dash + mid, _ALL_ON)
        self.assertEqual(out, (head + dash).rstrip())
        self.assertTrue(any(e[1] == "mac_translated_report" for e in ev))

    def test_mac_exception_type(self) -> None:
        head = "It crashes.\n\n"
        crash = "Exception Type:        EXC_BAD_ACCESS (SIGSEGV)\nException Codes:\n"
        out, _ = strip_diagnostic_noise(head + crash, _ALL_ON)
        self.assertEqual(out, head.rstrip())

    def test_mac_crashed_thread(self) -> None:
        head = "The error:\n"
        crash = "Crashed Thread:        8  Dispatch queue: */mic\n0   CoreAudio\n"
        out, ev = strip_diagnostic_noise(head + crash, _ALL_ON)
        self.assertEqual(out, head.rstrip())
        self.assertTrue(any(e[1] == "mac_crashed_thread" for e in ev))

    def test_thread_n_crashed(self) -> None:
        text = "Intro\n\nThread 2 Crashed::  Dispatch queue: com.apple.main-thread\nstack\n"
        out, _ = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "Intro")

    def test_legacy_process_identifier(self) -> None:
        block = (
            "Process:               iShowU Instant [1]\n"
            "Path:                  /Applications/iShowU Instant.app/Contents/MacOS/iShowU Instant\n"
            "Identifier:            com.shinywhitebox.iShowU-Instant\n"
            "Version:               1.0 (1)\n"
        )
        out, ev = strip_diagnostic_noise(block, _ALL_ON)
        self.assertEqual(out, "")
        self.assertTrue(any(e[1] == "mac_legacy_process" for e in ev))

    def test_legacy_process_tcdc(self) -> None:
        block = (
            "Process:         iShowU Classic [252]\n"
            "Path:            /Applications/iShowU.app/Contents/MacOS/iShowU Classic\n"
            "Identifier:      com.tcdc.Digitizer\n"
        )
        out, _ = strip_diagnostic_noise(block, _ALL_ON)
        self.assertEqual(out, "")

    def test_fenced_ns_exception(self) -> None:
        head = "When I click Record:\n\n"
        fence = (
            "```\n\n"
            "Exception Name: NSInternalInconsistencyException\n"
            "Description: test\n```\n"
            "more junk after fence"
        )
        out, ev = strip_diagnostic_noise(head + fence, _ALL_ON)
        self.assertEqual(out, (head + "\nmore junk after fence").rstrip())
        self.assertTrue(any(e[1] == "fenced_ns_exception" for e in ev))

    def test_two_rounds_fence_then_swb_bundle(self) -> None:
        """Fenced block is removed first (middle cut); SWB bundle remains for pass two."""
        bundle = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "X\n"
        )
        text = (
            "When I click:\n\n"
            "```\nException Name: NSInternalInconsistencyException\n```\n\n" + bundle
        )
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(out, "When I click:")
        kinds = [e[1] for e in ev if e[0] == "diagnostic"]
        self.assertIn("fenced_ns_exception", kinds)
        self.assertIn("swb_bundle", kinds)

    def test_disabled_noop(self) -> None:
        cfg = DiagnosticsStripConfig(
            enabled=False,
            swb_support_bundle=True,
            swb_stacktrace_suffix=True,
            macos_crash_paste=True,
            fenced_ns_exception=True,
            strip_crash_subject=True,
            strip_csat_subject=True,
            drop_ticket_if_detected=True,
        )
        t = "====================================\nAPP AND LICENSING DETAILS\n====================================\n"
        out, ev = strip_diagnostic_noise(t, cfg)
        self.assertEqual(out, t)
        self.assertEqual(ev, [])

    def test_swb_bundle_disabled_only(self) -> None:
        cfg = DiagnosticsStripConfig(
            enabled=True,
            swb_support_bundle=False,
            swb_stacktrace_suffix=True,
            macos_crash_paste=True,
            fenced_ns_exception=True,
            strip_crash_subject=True,
            strip_csat_subject=True,
            drop_ticket_if_detected=True,
        )
        t = "====================================\nAPP AND LICENSING DETAILS\n====================================\nX\n"
        out, ev = strip_diagnostic_noise(t, cfg)
        self.assertEqual(out, t)
        self.assertEqual(ev, [])

    def test_plus_encoded_swb_bundle_stripped(self) -> None:
        """Zendesk bodies use + instead of spaces (form-encoded style)."""
        text = (
            "Hi\n\n"
            "====================================\n"
            "APP+AND+LICENSING+DETAILS\n"
            "====================================\n\n"
            "Date:+2021-08-07+08:12:44++0000\n"
            "Build+number:+1342\n"
        )
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(ev, [("diagnostic", "swb_bundle")])
        self.assertEqual(out, "Hi")
        self.assertNotIn("APP", out)

    def test_plus_encoded_stacktrace_suffix_stripped(self) -> None:
        prefix = "Prose before error.\n\n"
        before_generated = "Error+resolving+segments\n"
        tail = (
            "Generated+exception+specifically+for+backtrace+(**this+is+for+context**)\n"
            "Stacktrace:\n0+++CoreFoundation\n"
        )
        out, ev = strip_diagnostic_noise(prefix + before_generated + tail, _ALL_ON)
        self.assertIn("swb_stacktrace", [e[1] for e in ev])
        # Strip is from "Generated exception…" through EOF; prose above that line stays.
        self.assertEqual(out, prefix + merge_plus_between_alnum(before_generated).rstrip())
        self.assertNotIn("CoreFoundation", out)
        self.assertNotIn("Generated exception", out)

    def test_merge_plus_between_alnum_leaves_cpp(self) -> None:
        self.assertEqual(merge_plus_between_alnum("Use C++ for the fix"), "Use C++ for the fix")

    def test_merge_plus_between_alnum_chains(self) -> None:
        self.assertEqual(merge_plus_between_alnum("a+b+c"), "a b c")
        self.assertEqual(merge_plus_between_alnum("APP+AND+LICENSING"), "APP AND LICENSING")

    def test_merge_plus_url_query_not_false_positive_swb(self) -> None:
        """Query ``foo+bar`` merges to ``foo bar``; must not trigger SWB/crash strip."""
        text = (
            "See https://example.com/path?foo+bar=baz for docs.\n"
            "Nothing else here.\n"
        )
        out, ev = strip_diagnostic_noise(text, _ALL_ON)
        self.assertEqual(ev, [])
        self.assertIn("https://example.com/path", out)
        self.assertNotIn("APP AND LICENSING", out)


class StripDiagnosticsIntegrationTests(unittest.TestCase):
    def test_ticket_100108_description_stripped(self) -> None:
        """Legacy SWB bundle ticket (if present in Stage 2 asset): diagnostic noise must be gone after strip.

        Refreshed exports may omit ticket 100108 or the old ``APP AND LICENSING DETAILS`` layout; unit tests
        in this file cover ``strip_diagnostic_noise`` directly.
        """
        if not _ASSET.is_file():
            self.skipTest("assets/tickets.ndjson not present")
        raw = None
        with _ASSET.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                obj = json.loads(line)
                tid = obj.get("ticket", {}).get("id")
                if tid == 100108:
                    raw = obj
                    break
        if raw is None:
            self.skipTest(
                "ticket 100108 not in assets/tickets.ndjson; optional legacy SWB integration fixture"
            )
        desc = raw["ticket"]["description"]
        cfg = load_body_strip_config(_DEFAULT_CONFIG)
        got = strip_one_text(desc, cfg)
        self.assertNotIn("APP AND LICENSING DETAILS", got)
        self.assertNotIn("MACHINE DETAILS", got)
