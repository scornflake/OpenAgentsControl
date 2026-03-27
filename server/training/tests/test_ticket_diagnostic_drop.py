"""Tests for ticket_has_diagnostic_or_crash_noise (Stage 2 / export-sft drop)."""

from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path

from training.zendesk.body_strip import load_body_strip_config, ticket_has_diagnostic_or_crash_noise

_DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml"


class TicketDiagnosticDropTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = load_body_strip_config(_DEFAULT_CONFIG)

    def test_swb_in_description_true(self) -> None:
        swb = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
            "X\n"
        )
        obj = {
            "ticket": {
                "id": 1,
                "subject": "",
                "description": swb,
            },
            "comments": [],
        }
        self.assertTrue(ticket_has_diagnostic_or_crash_noise(obj, self.cfg))

    def test_clean_prose_false(self) -> None:
        obj = {
            "ticket": {
                "id": 1,
                "subject": "Help",
                "description": "Hi,\n\nThe app crashes when I export.\n\nThanks",
            },
            "comments": [],
        }
        self.assertFalse(ticket_has_diagnostic_or_crash_noise(obj, self.cfg))

    def test_crash_only_subject_true(self) -> None:
        obj = {
            "ticket": {"id": 1, "subject": "Crashed Thread: 28", "description": ""},
            "comments": [],
        }
        self.assertTrue(ticket_has_diagnostic_or_crash_noise(obj, self.cfg))

    def test_drop_ticket_if_detected_false_skips_probe(self) -> None:
        cfg = replace(
            self.cfg,
            diagnostics=replace(self.cfg.diagnostics, drop_ticket_if_detected=False),
        )
        swb = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
        )
        obj = {
            "ticket": {
                "id": 1,
                "subject": "",
                "description": swb,
            },
            "comments": [],
        }
        self.assertFalse(ticket_has_diagnostic_or_crash_noise(obj, cfg))

    def test_diagnostics_disabled_false(self) -> None:
        cfg = replace(self.cfg, diagnostics=replace(self.cfg.diagnostics, enabled=False))
        swb = (
            "====================================\n"
            "APP AND LICENSING DETAILS\n"
            "====================================\n\n"
        )
        obj = {
            "ticket": {
                "id": 1,
                "subject": "",
                "description": swb,
            },
            "comments": [],
        }
        self.assertFalse(ticket_has_diagnostic_or_crash_noise(obj, cfg))
