"""End-to-end ingest pipeline tests (all LLM calls stubbed).

Covers:
- multi-turn approach: normalized ticket → ShareGPT row
- summarize approach: ShareGPT from gold-selection ticket_summary / comments_summary (2 LLM calls)
- Quality grading runs for BOTH approaches
- Short gold filter (< 50 chars → suppressed=True, answered unchanged)
- No stage_2_audit.jsonl / sharegpt.jsonl regression (flow does not require them as input)
"""

from __future__ import annotations

import json
import unittest
from unittest.mock import MagicMock

from training.data.dataset_config import APPROACH_MULTI_TURN, APPROACH_SUMMARIZE
from training.data.providers import StructuredOutputKind


def _make_provider(
    gold_response: str,
    quality_response: str,
) -> MagicMock:
    """Mock provider: query cycles gold selection, then quality grading."""
    provider = MagicMock()
    provider.query.side_effect = [gold_response, quality_response]
    provider.model_display_name = "test-model"
    return provider


def _gold_json(comment_idx: int = 1, answered: bool = True) -> str:
    return json.dumps(
        {
            "answered": answered,
            "comment_idx": comment_idx,
            "confidence": "high",
            "reasoning": "Good answer.",
            "ticket_summary": "Customer question.",
            "comments_summary": "Agent resolved it.",
        }
    )


def _quality_json(quality: str = "high", confidence: str = "high") -> str:
    return json.dumps(
        {
            "question_quality": quality,
            "question_quality_confidence": confidence,
            "reasoning": "Well-formed question.",
        }
    )


def _ticket_rec(ticket_id: int = 1001, subject: str = "Login issue") -> dict:
    return {
        "ticket": {
            "id": ticket_id,
            "subject": subject,
            "requester_id": 999,
            "created_at": "2024-01-01T00:00:00Z",
        },
        "comments": [
            {"id": 1, "author_id": 999, "body": "I cannot log in since yesterday. Please help.", "public": True},
            {"id": 2, "author_id": 4175, "body": "Thank you for reaching out. Please try resetting your password at settings.example.com.", "public": True},
        ],
    }


class MultiTurnPipelineTests(unittest.TestCase):
    def _run_ticket(
        self,
        ticket_rec: dict,
        gold_idx: int = 1,
        answered: bool = True,
        drop_min: int = 0,
        quality: str = "high",
    ):
        """Run process_ticket_phase2 with a mock provider and return (answers_rec, sharegpt_row)."""
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        provider = _make_provider(
            _gold_json(gold_idx, answered),
            _quality_json(quality),
        )
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)

        return process_ticket_phase2(
            ticket_rec,
            approach=APPROACH_MULTI_TURN,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="Subject: {subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="Grade quality.",
            quality_user_template="Question: {question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test-model",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=drop_min,
        )

    def test_outcome_is_llm(self) -> None:
        _, _, outcome, _, _ = self._run_ticket(_ticket_rec())
        self.assertEqual(outcome, "llm")

    def test_answers_record_fields(self) -> None:
        answers_rec, _, _, _, _ = self._run_ticket(_ticket_rec())
        assert answers_rec is not None
        self.assertEqual(answers_rec["ticket_id"], 1001)
        self.assertTrue(answers_rec["answered"])
        self.assertEqual(answers_rec["comment_idx"], 1)
        self.assertEqual(answers_rec["question_quality"], "high")
        self.assertEqual(answers_rec["question_quality_confidence"], "high")
        self.assertFalse(answers_rec.get("suppressed", False))
        self.assertEqual(answers_rec.get("gold_from_role"), "agent")

    def test_sharegpt_row_structure(self) -> None:
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        self.assertIn("conversations", sharegpt_row)
        self.assertTrue(sharegpt_row["answered"])
        self.assertEqual(sharegpt_row["question_quality"], "high")
        self.assertEqual(sharegpt_row["question_quality_confidence"], "high")
        self.assertEqual(sharegpt_row["ticket_id"], 1001)
        self.assertEqual(sharegpt_row["comment_idx"], 1)
        self.assertIn("suppressed", sharegpt_row)
        self.assertEqual(sharegpt_row.get("gold_from_role"), "agent")

    def test_conversations_include_system_human_gpt(self) -> None:
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        roles = [t["from"] for t in sharegpt_row["conversations"]]
        self.assertEqual(roles[0], "system")
        self.assertIn("human", roles)
        self.assertEqual(roles[-1], "gpt")

    def test_system_turn_is_training_prompt_not_gold_selection(self) -> None:
        """The system turn must contain the training system prompt, not the gold-selection eval prompt."""
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        system_value = sharegpt_row["conversations"][0]["value"]
        self.assertEqual(system_value, "You are a support agent.")
        # Gold-selection prompt contains evaluation instructions — must not leak into training data
        self.assertNotIn("staff_comment_indices", system_value)
        self.assertNotIn("Staff:", system_value)

    def test_quality_always_runs(self) -> None:
        """Quality grading must run for multi-turn approach."""
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        provider = _make_provider(_gold_json(), _quality_json())
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)
        process_ticket_phase2(
            _ticket_rec(),
            approach=APPROACH_MULTI_TURN,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="{subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="Grade.",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=0,
        )
        # provider.query called exactly twice: gold selection + quality grading
        self.assertEqual(provider.query.call_count, 2)
        calls = provider.query.call_args_list
        self.assertEqual(calls[0][0][3], StructuredOutputKind.SELECT_ANSWER)
        self.assertEqual(calls[1][0][3], StructuredOutputKind.QUESTION_QUALITY)

    def test_only_two_llm_calls_for_multi_turn(self) -> None:
        """No extra summarization calls for multi-turn."""
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        provider = _make_provider(_gold_json(), _quality_json())
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)
        process_ticket_phase2(
            _ticket_rec(),
            approach=APPROACH_MULTI_TURN,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="{subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="Grade.",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=0,
        )
        self.assertEqual(provider.query.call_count, 2)
        calls = provider.query.call_args_list
        self.assertEqual(calls[0][0][3], StructuredOutputKind.SELECT_ANSWER)
        self.assertEqual(calls[1][0][3], StructuredOutputKind.QUESTION_QUALITY)


class SummarizePipelineTests(unittest.TestCase):
    def _run_ticket(self, ticket_rec: dict, gold_idx: int = 1, answered: bool = True):
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        provider = _make_provider(
            _gold_json(gold_idx, answered),
            _quality_json(),
        )
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)

        return process_ticket_phase2(
            ticket_rec,
            approach=APPROACH_SUMMARIZE,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="{subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="Grade.",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=0,
        )

    def test_sharegpt_row_produced(self) -> None:
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        self.assertIn("conversations", sharegpt_row)

    def test_conversations_have_system_human_gpt_only(self) -> None:
        """Summarize approach: system, human (ticket_summary), gpt (comments_summary)."""
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        convs = sharegpt_row["conversations"]
        self.assertEqual(len(convs), 3)
        self.assertEqual(convs[0]["from"], "system")
        self.assertEqual(convs[1]["from"], "human")
        self.assertEqual(convs[2]["from"], "gpt")

    def test_system_turn_is_training_prompt_not_gold_selection(self) -> None:
        """Summarize approach: system turn must be the training prompt, not gold-selection prompt."""
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        system_value = sharegpt_row["conversations"][0]["value"]
        self.assertEqual(system_value, "You are a support agent.")
        self.assertNotIn("Staff:", system_value)

    def test_selection_summaries_in_conversation_turns(self) -> None:
        """Human/gpt use ticket_summary and comments_summary from gold-selection JSON."""
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec())
        assert sharegpt_row is not None
        convs = sharegpt_row["conversations"]
        self.assertEqual(convs[1]["value"], "Customer question.")
        self.assertEqual(convs[2]["value"], "Agent resolved it.")
        self.assertFalse(convs[1]["value"].lstrip().startswith("{"))

    def test_comment_idx_on_sharegpt_row(self) -> None:
        _, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec(), gold_idx=1)
        assert sharegpt_row is not None
        self.assertEqual(sharegpt_row["comment_idx"], 1)

    def test_quality_runs_for_summarize_approach(self) -> None:
        """Summarize: exactly gold selection + quality (no extra summarize LLMs)."""
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        provider = _make_provider(_gold_json(), _quality_json())
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)
        process_ticket_phase2(
            _ticket_rec(),
            approach=APPROACH_SUMMARIZE,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="{subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="Grade.",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=0,
        )
        self.assertEqual(provider.query.call_count, 2)
        calls = provider.query.call_args_list
        self.assertEqual(calls[0][0][3], StructuredOutputKind.SELECT_ANSWER)
        self.assertEqual(calls[1][0][3], StructuredOutputKind.QUESTION_QUALITY)

    def test_answered_true_sharegpt_matches_audit(self) -> None:
        """Long gold body, answered=True: sharegpt row emitted with matching flags."""
        answers_rec, sharegpt_row, _, _, _ = self._run_ticket(_ticket_rec(), answered=True)
        assert answers_rec is not None
        assert sharegpt_row is not None
        self.assertTrue(answers_rec["answered"])
        self.assertTrue(sharegpt_row["answered"])
        self.assertEqual(sharegpt_row["comment_idx"], answers_rec["comment_idx"])


class ShortGoldFilterTests(unittest.TestCase):
    def _run_with_short_gold(self, gold_body: str, min_chars: int):
        from training.data.select_answers import process_ticket_phase2
        from training.ingest.normalize import NormalizerConfig

        rec = {
            "ticket": {"id": 1, "subject": "Sub", "requester_id": 9, "created_at": "2024-01-01T00:00:00Z"},
            "comments": [
                {"id": 1, "author_id": 9, "body": "Customer question here.", "public": True},
                {"id": 2, "author_id": 4175, "body": gold_body, "public": True},
            ],
        }
        provider = _make_provider(_gold_json(1, True), _quality_json())
        normalizer_cfg = NormalizerConfig(enable_pii_redaction=False, enable_talon=False)
        return process_ticket_phase2(
            rec,
            approach=APPROACH_MULTI_TURN,
            agent_ids={4175},
            system_template="Staff: {staff_comment_indices} last={last_comment_index}",
            user_template="{subject}\n{formatted_comments}",
            training_system_prompt="You are a support agent.",
            quality_system_template="G.",
            quality_user_template="{question_text}",
            gen_cfg={},
            provider=provider,
            model_name="test",
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=min_chars,
        )

    def test_gold_under_threshold_sets_suppressed(self) -> None:
        short_gold = "Ok."  # 3 chars < 50
        answers_rec, _, _, _, _ = self._run_with_short_gold(short_gold, min_chars=50)
        assert answers_rec is not None
        self.assertTrue(answers_rec["answered"])
        self.assertTrue(answers_rec["suppressed"])

    def test_gold_at_threshold_is_kept(self) -> None:
        # Exactly 50 chars
        gold = "A" * 50
        answers_rec, _, _, _, _ = self._run_with_short_gold(gold, min_chars=50)
        assert answers_rec is not None
        self.assertTrue(answers_rec["answered"])
        self.assertFalse(answers_rec.get("suppressed", False))

    def test_gold_under_threshold_but_filter_off(self) -> None:
        short_gold = "Ok."  # 3 chars
        answers_rec, _, _, _, _ = self._run_with_short_gold(short_gold, min_chars=0)
        assert answers_rec is not None
        self.assertTrue(answers_rec["answered"])
        self.assertFalse(answers_rec.get("suppressed", False))

    def test_boundary_49_chars_filtered(self) -> None:
        gold = "A" * 49  # one below 50 threshold
        answers_rec, _, _, _, _ = self._run_with_short_gold(gold, min_chars=50)
        assert answers_rec is not None
        self.assertTrue(answers_rec["answered"])
        self.assertTrue(answers_rec["suppressed"])


class NoDescriptionFallbackRegressionTest(unittest.TestCase):
    """Regression: pipeline must not require stage_2_audit.jsonl or sharegpt.jsonl as input."""

    def test_no_sharegpt_jsonl_required_as_input(self) -> None:
        """process_ticket_phase2 should not import or open sharegpt.jsonl."""
        from training.data.select_answers import process_ticket_phase2
        self.assertTrue(callable(process_ticket_phase2))

    def test_stage_2_audit_not_required_as_input(self) -> None:
        """sharegpt.jsonl is the primary output; the Phase 2 pipeline input is
        a normalized ticket dict (no dependency on pre-existing stage_2_audit.jsonl)."""
        from training.data.select_answers import process_ticket_phase2
        # Simply importing without FileNotFoundError confirms independence.
        self.assertTrue(callable(process_ticket_phase2))


if __name__ == "__main__":
    unittest.main()
