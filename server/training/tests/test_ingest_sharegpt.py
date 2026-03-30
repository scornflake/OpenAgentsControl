"""Tests for training.ingest.sharegpt — ShareGPT row builder."""

from __future__ import annotations

import unittest

from training.ingest.normalize import NormalizedComment, NormalizedTicket
from training.ingest.sharegpt import (
    build_multi_turn_row,
    build_summarize_row,
    validate_sharegpt_row,
)


def _make_ticket(comments: list[str], ticket_id: int = 101) -> NormalizedTicket:
    return NormalizedTicket(
        comments=[NormalizedComment(text=t, comment_index=i) for i, t in enumerate(comments)],
        ticket_id=ticket_id,
    )


class BuildMultiTurnTests(unittest.TestCase):
    def _build(
        self,
        comments: list[str],
        gold_idx: int,
        agent_indices: set[int],
        answered: bool = True,
        quality: str = "high",
        confidence: str = "high",
    ):
        ticket = _make_ticket(comments)
        return build_multi_turn_row(
            system_prompt="You are a support agent.",
            normalized_ticket=ticket,
            gold_comment_index=gold_idx,
            agent_comment_indices=agent_indices,
            answered=answered,
            suppressed=False,
            gold_from_role="agent",
            question_quality=quality,
            question_quality_confidence=confidence,
        )

    def test_minimal_single_turn(self) -> None:
        row = self._build(["Customer: help.", "Agent: try this."], gold_idx=1, agent_indices={1})
        assert row is not None
        convs = row["conversations"]
        self.assertEqual(convs[0]["from"], "system")
        self.assertEqual(convs[1]["from"], "human")
        self.assertEqual(convs[1]["value"], "Customer: help.")
        self.assertEqual(convs[-1]["from"], "gpt")
        self.assertEqual(convs[-1]["value"], "Agent: try this.")

    def test_top_level_fields_present(self) -> None:
        row = self._build(["Q", "A"], gold_idx=1, agent_indices={1})
        assert row is not None
        self.assertIn("ticket_id", row)
        self.assertEqual(row["ticket_id"], 101)
        self.assertEqual(row["comment_idx"], 1)
        self.assertIs(row["answered"], True)
        self.assertIs(row["suppressed"], False)
        self.assertEqual(row["gold_from_role"], "agent")
        self.assertEqual(row["question_quality"], "high")
        self.assertEqual(row["question_quality_confidence"], "high")

    def test_comment_idx_matches_gold_index(self) -> None:
        row = self._build(["c0", "c1", "c2", "c3"], gold_idx=3, agent_indices={1, 3})
        assert row is not None
        self.assertEqual(row["comment_idx"], 3)

    def test_customer_gold_final_turn_is_human(self) -> None:
        comments = ["c0", "c1-agent", "c2-customer-gold"]
        ticket = _make_ticket(comments)
        row = build_multi_turn_row(
            system_prompt="sys",
            normalized_ticket=ticket,
            gold_comment_index=2,
            agent_comment_indices={1},
            answered=True,
            suppressed=False,
            gold_from_role="customer",
            question_quality="high",
            question_quality_confidence="high",
        )
        assert row is not None
        self.assertEqual(row["gold_from_role"], "customer")
        self.assertEqual(row["conversations"][-1]["from"], "human")
        self.assertEqual(row["conversations"][-1]["value"], "c2-customer-gold")

    def test_prior_comment_interleaved(self) -> None:
        # Comments: c0=customer, c1=agent, c2=customer, c3=agent (gold)
        comments = ["c0", "c1-agent", "c2-customer", "c3-gold"]
        row = self._build(comments, gold_idx=3, agent_indices={1, 3})
        assert row is not None
        convs = row["conversations"]
        # system, c0(human), c1(gpt), c2(human), c3-gold(gpt)
        self.assertEqual(convs[0]["from"], "system")
        self.assertEqual(convs[1]["from"], "human")  # c0
        self.assertEqual(convs[1]["value"], "c0")
        self.assertEqual(convs[2]["from"], "gpt")  # c1 - agent
        self.assertEqual(convs[2]["value"], "c1-agent")
        self.assertEqual(convs[3]["from"], "human")  # c2 - customer
        self.assertEqual(convs[3]["value"], "c2-customer")
        self.assertEqual(convs[-1]["from"], "gpt")  # c3 - gold
        self.assertEqual(convs[-1]["value"], "c3-gold")

    def test_empty_prior_comment_skipped(self) -> None:
        comments = ["Q", "", "A-gold"]
        row = self._build(comments, gold_idx=2, agent_indices={2})
        assert row is not None
        convs = row["conversations"]
        # system + c0(human) + c2-gold(gpt); empty c1 should be skipped
        self.assertEqual(len(convs), 3)

    def test_no_comments_returns_none(self) -> None:
        ticket = NormalizedTicket(comments=[], ticket_id=1)
        row = build_multi_turn_row(
            system_prompt="sys",
            normalized_ticket=ticket,
            gold_comment_index=0,
            agent_comment_indices={0},
            answered=True,
            suppressed=False,
            gold_from_role="agent",
            question_quality="high",
            question_quality_confidence="high",
        )
        self.assertIsNone(row)

    def test_gold_idx_out_of_range_returns_none(self) -> None:
        row = self._build(["Q", "A"], gold_idx=5, agent_indices={5})
        self.assertIsNone(row)

    def test_answered_false_preserved(self) -> None:
        row = self._build(["Q", "A"], gold_idx=1, agent_indices={1}, answered=False)
        assert row is not None
        self.assertIs(row["answered"], False)


class BuildSummarizeTests(unittest.TestCase):
    def _build(
        self,
        q_summary: str = "I cannot log in.",
        a_summary: str = "Please reset your password.",
        answered: bool = True,
    ):
        return build_summarize_row(
            system_prompt="You are a support agent.",
            ticket_id=42,
            comment_idx=1,
            question_summary=q_summary,
            answer_summary=a_summary,
            answered=answered,
            suppressed=False,
            gold_from_role="agent",
            question_quality="high",
            question_quality_confidence="high",
        )

    def test_basic_row(self) -> None:
        row = self._build()
        assert row is not None
        convs = row["conversations"]
        self.assertEqual(len(convs), 3)  # system, human, gpt
        self.assertEqual(convs[0]["from"], "system")
        self.assertEqual(convs[1]["from"], "human")
        self.assertIn("log in", convs[1]["value"])
        self.assertEqual(convs[2]["from"], "gpt")
        self.assertIn("password", convs[2]["value"])

    def test_top_level_fields_present(self) -> None:
        row = self._build()
        assert row is not None
        self.assertEqual(row["ticket_id"], 42)
        self.assertEqual(row["comment_idx"], 1)
        self.assertTrue(row["answered"])
        self.assertIs(row["suppressed"], False)
        self.assertEqual(row["gold_from_role"], "agent")
        self.assertEqual(row["question_quality"], "high")
        self.assertEqual(row["question_quality_confidence"], "high")

    def test_empty_question_returns_none(self) -> None:
        self.assertIsNone(self._build(q_summary=""))

    def test_empty_answer_returns_none(self) -> None:
        self.assertIsNone(self._build(a_summary=""))

    def test_whitespace_only_returns_none(self) -> None:
        self.assertIsNone(self._build(q_summary="   "))

    def test_answered_false_preserved(self) -> None:
        row = self._build(answered=False)
        assert row is not None
        self.assertIs(row["answered"], False)


class ValidateShareGPTRowTests(unittest.TestCase):
    def _valid_row(self) -> dict:
        return {
            "conversations": [
                {"from": "system", "value": "sys"},
                {"from": "human", "value": "q"},
                {"from": "gpt", "value": "a"},
            ],
            "ticket_id": 1,
            "comment_idx": 0,
            "answered": True,
            "suppressed": False,
            "gold_from_role": "agent",
            "question_quality": "high",
            "question_quality_confidence": "high",
        }

    def test_valid_row_no_errors(self) -> None:
        self.assertEqual(validate_sharegpt_row(self._valid_row()), [])

    def test_missing_conversations(self) -> None:
        row = {k: v for k, v in self._valid_row().items() if k != "conversations"}
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("conversations" in e for e in errors))

    def test_invalid_answered_type(self) -> None:
        row = {**self._valid_row(), "answered": "yes"}
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("answered" in e for e in errors))

    def test_invalid_quality_value(self) -> None:
        row = {**self._valid_row(), "question_quality": "excellent"}
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("question_quality" in e for e in errors))

    def test_invalid_confidence_value(self) -> None:
        row = {**self._valid_row(), "question_quality_confidence": "medium"}
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("question_quality_confidence" in e for e in errors))

    def test_invalid_turn_from(self) -> None:
        row = dict(self._valid_row())
        row["conversations"] = [{"from": "unknown", "value": "x"}]
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("from" in e for e in errors))

    def test_invalid_comment_idx_type(self) -> None:
        row = {**self._valid_row(), "comment_idx": "1"}
        errors = validate_sharegpt_row(row)
        self.assertTrue(any("comment_idx" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
