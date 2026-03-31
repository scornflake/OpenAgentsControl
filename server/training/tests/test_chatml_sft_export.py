"""Tests for ChatML SFT export helpers (quality floor, validation, platinum)."""

from __future__ import annotations

import unittest

from training.data.chatml_sft_export import (
    apply_platinum_to_messages,
    quality_meets_floor,
    sft_supervision_content,
    validate_export_chatml_row,
)


class TestQualityMeetsFloor(unittest.TestCase):
    def test_med_floor_excludes_low(self) -> None:
        self.assertFalse(quality_meets_floor("low", "med"))
        self.assertTrue(quality_meets_floor("med", "med"))
        self.assertTrue(quality_meets_floor("high", "med"))

    def test_low_floor_includes_low(self) -> None:
        self.assertTrue(quality_meets_floor("low", "low"))

    def test_high_floor_only_high(self) -> None:
        self.assertTrue(quality_meets_floor("high", "high"))
        self.assertFalse(quality_meets_floor("med", "high"))
        self.assertFalse(quality_meets_floor("low", "high"))


class TestValidateExportChatmlRow(unittest.TestCase):
    def test_valid_row(self) -> None:
        row = {
            "messages": [
                {"role": "system", "content": "s"},
                {"role": "user", "content": "h"},
                {"role": "assistant", "content": "g"},
            ],
            "ticket_id": 1,
            "comment_idx": 0,
            "answered": True,
            "suppressed": False,
            "gold_from_role": "agent",
            "question_quality": "high",
            "question_quality_confidence": "high",
        }
        self.assertEqual(validate_export_chatml_row(row), [])

    def test_missing_ticket_id(self) -> None:
        row = {
            "messages": [
                {"role": "system", "content": "s"},
                {"role": "user", "content": "h"},
                {"role": "assistant", "content": "g"},
            ],
            "answered": True,
            "suppressed": False,
            "gold_from_role": "agent",
            "question_quality": "high",
            "question_quality_confidence": "high",
        }
        errs = validate_export_chatml_row(row)
        self.assertTrue(any("ticket_id" in e for e in errs))


class TestSftSupervisionContent(unittest.TestCase):
    def test_agent_gold_uses_last_assistant(self) -> None:
        msgs = [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "u"},
            {"role": "assistant", "content": "target"},
        ]
        row = {"gold_from_role": "agent"}
        self.assertEqual(sft_supervision_content(msgs, row), "target")

    def test_customer_gold_uses_last_user(self) -> None:
        msgs = [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "first"},
            {"role": "assistant", "content": "mid"},
            {"role": "user", "content": "resolution"},
        ]
        row = {"gold_from_role": "customer"}
        self.assertEqual(sft_supervision_content(msgs, row), "resolution")


class TestApplyPlatinumToMessages(unittest.TestCase):
    def test_replaces_last_assistant(self) -> None:
        msgs = [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": "q"},
            {"role": "assistant", "content": "original answer"},
        ]
        result = apply_platinum_to_messages(msgs, "  platinum answer  ")
        self.assertTrue(result)
        self.assertEqual(msgs[-1]["content"], "platinum answer")

    def test_no_assistant_returns_false(self) -> None:
        msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "q"}]
        self.assertFalse(apply_platinum_to_messages(msgs, "x"))


if __name__ == "__main__":
    unittest.main()
