"""Tests for answer-selection helpers."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

import yaml

from training.data.select_answers import (
    answer_row_is_valid_mapping,
    build_system_prompt,
    build_user_prompt,
    is_non_agent_fallback_row,
    load_config,
    parse_llm_response,
    run_clean_dataset_outputs,
    should_drop_non_agent_fallback_row,
    ticket_ids_with_valid_mapping,
)


def _minimal_v2_config_dict(experiment: str = "t_ex") -> dict[str, object]:
    return {
        "schema_version": 2,
        "approach": "multi-turn",
        "experiment": experiment,
        "provider": {"name": "openai_compat", "endpoint": "default"},
        "generation": {"model": "x"},
        "system_prompt_file": "select_answer_system.txt",
        "user_prompt_file": "select_answer_user.txt",
        "input": "data/datasets/tickets.ndjson",
        "agent_ids_config": "config/zendesk_author_ids.yaml",
    }


class LoadConfigTests(unittest.TestCase):
    def test_rejects_schema_v1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cfg.yaml"
            p.write_text(
                yaml.dump(
                    {
                        "experiment": "x",
                        "provider": {},
                        "generation": {},
                        "system_prompt_file": "a.txt",
                        "user_prompt_file": "b.txt",
                        "input": "i.ndjson",
                        "agent_ids_config": "agents.yaml",
                        "schema_version": 1,
                    },
                    sort_keys=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                load_config(p)

    def test_accepts_v2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cfg.yaml"
            p.write_text(yaml.dump(_minimal_v2_config_dict()), encoding="utf-8")
            cfg = load_config(p)
            self.assertEqual(cfg["schema_version"], 2)
            self.assertEqual(cfg["approach"], "multi-turn")


class RunCleanDatasetOutputsTests(unittest.TestCase):
    def test_deletes_artifacts_with_yes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ds = root / "data" / "datasets" / "myexp"
            ds.mkdir(parents=True)
            (ds / "sharegpt.jsonl").write_text("{}\n", encoding="utf-8")
            (ds / "stage_2_audit.jsonl").write_text("{}\n", encoding="utf-8")
            (ds / "parse_failures.jsonl").write_text("{}\n", encoding="utf-8")
            (ds / "experiment_summary.md").write_text("# x\n", encoding="utf-8")
            (ds / "answers.jsonl").write_text("{}\n", encoding="utf-8")
            (ds / "configuration.yaml").write_text("# keep\n", encoding="utf-8")
            sft = ds / "sft"
            sft.mkdir()
            (sft / "train.jsonl").write_text("[]\n", encoding="utf-8")

            cfg_path = root / "configuration.yaml"
            cfg_path.write_text(yaml.dump(_minimal_v2_config_dict("myexp")), encoding="utf-8")

            old = os.getcwd()
            try:
                os.chdir(root)
                rc = run_clean_dataset_outputs(config_path=cfg_path, yes=True)
            finally:
                os.chdir(old)
            self.assertEqual(rc, 0)
            self.assertFalse((ds / "sharegpt.jsonl").exists())
            self.assertFalse(sft.exists())
            self.assertTrue((ds / "configuration.yaml").is_file())


def _full_json(**kwargs: object) -> str:
    """Build a valid select-answer JSON response (product field removed in Phase 2)."""
    base: dict[str, object] = {
        "answered": True,
        "comment_idx": 0,
        "confidence": "high",
        "reasoning": "r",
        "ticket_summary": "ts",
        "comments_summary": "cs",
    }
    base.update(kwargs)
    return json.dumps(base, separators=(",", ":"))


class ParseLlmResponseTests(unittest.TestCase):
    def test_answered_true_plain_json(self) -> None:
        text = _full_json(
            answered=True,
            comment_idx=3,
            confidence="high",
            reasoning="Clear and complete.",
            ticket_summary="User issue.",
            comments_summary="Thread.",
        )
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 3)
        self.assertEqual(got["confidence"], "high")
        self.assertEqual(got["reasoning"], "Clear and complete.")
        self.assertEqual(got["ticket_summary"], "User issue.")
        self.assertEqual(got["comments_summary"], "Thread.")

    def test_answered_true_markdown_fence(self) -> None:
        text = """```json
{"answered": true, "comment_idx": 2, "confidence": "low", "reasoning": "Weak thread.", "ticket_summary": "T", "comments_summary": "C"}
```"""
        got = parse_llm_response(text)
        assert got is not None
        self.assertTrue(got["answered"])
        self.assertEqual(got["comment_idx"], 2)
        self.assertEqual(got["confidence"], "low")

    def test_extra_field_rejected(self) -> None:
        text = (
            '{"answered":true,"comment_idx":0,"confidence":"high","reasoning":"x",'
            '"ticket_summary":"a","comments_summary":"b","extra":1}'
        )
        self.assertIsNone(parse_llm_response(text))

    def test_missing_key_returns_none(self) -> None:
        self.assertIsNone(
            parse_llm_response(
                '{"answered":true,"comment_idx":1,"confidence":"high","reasoning":"x",'
                '"ticket_summary":"a"}'
            )
        )

    def test_answered_false(self) -> None:
        text = _full_json(
            answered=False,
            comment_idx=1,
            confidence="high",
            reasoning="Only clarifying questions.",
            ticket_summary="T",
            comments_summary="C",
        )
        got = parse_llm_response(text)
        assert got is not None
        self.assertFalse(got["answered"])
        self.assertEqual(got["comment_idx"], 1)
        self.assertEqual(got["confidence"], "high")

    def test_invalid_confidence_returns_none(self) -> None:
        text = _full_json(confidence="maybe", reasoning="x")
        self.assertIsNone(parse_llm_response(text))

    def test_product_field_rejected(self) -> None:
        """product was removed from the schema in Phase 2; it must not be present."""
        text = _full_json(product="iShowU")
        self.assertIsNone(parse_llm_response(text))


class AnswerRowValidMappingTests(unittest.TestCase):
    def test_llm_parse_fail_stub_not_valid(self) -> None:
        self.assertFalse(
            answer_row_is_valid_mapping(
                {"ticket_id": 1, "source": "llm_parse_fail", "parse_failed": True}
            )
        )

    def test_source_llm_parse_fail_without_flag(self) -> None:
        self.assertFalse(answer_row_is_valid_mapping({"ticket_id": 1, "source": "llm_parse_fail"}))

    def test_llm_valid(self) -> None:
        self.assertTrue(answer_row_is_valid_mapping({"ticket_id": 1, "source": "llm"}))

    def test_ticket_ids_with_valid_mapping_filters_stubs(self) -> None:
        by_t = {
            10: {"ticket_id": 10, "source": "llm"},
            20: {"ticket_id": 20, "source": "llm_parse_fail", "parse_failed": True},
        }
        self.assertEqual(ticket_ids_with_valid_mapping(by_t), {10})


class NonAgentFallbackRowTests(unittest.TestCase):
    def test_matches_variable_indices(self) -> None:
        rec = {
            "source": "llm",
            "reasoning": "LLM chose non-agent comment 9; fell back to first agent comment 1",
        }
        self.assertTrue(is_non_agent_fallback_row(rec))

    def test_matches_different_indices_and_case(self) -> None:
        rec = {
            "source": "llm",
            "reasoning": "llm chose non-agent comment 42; fell back to first agent comment 7",
        }
        self.assertTrue(is_non_agent_fallback_row(rec))

    def test_non_matching_reasoning(self) -> None:
        rec = {
            "source": "llm",
            "reasoning": "Model selected strongest agent clarification directly.",
        }
        self.assertFalse(is_non_agent_fallback_row(rec))

    def test_non_llm_source_not_matched(self) -> None:
        rec = {
            "source": "manual",
            "reasoning": "LLM chose non-agent comment 9; fell back to first agent comment 1",
        }
        self.assertFalse(is_non_agent_fallback_row(rec))

    def test_should_drop_respects_toggle(self) -> None:
        rec = {
            "source": "llm",
            "reasoning": "LLM chose non-agent comment 9; fell back to first agent comment 1",
        }
        self.assertTrue(should_drop_non_agent_fallback_row(rec, enabled=True))
        self.assertFalse(should_drop_non_agent_fallback_row(rec, enabled=False))


class BuildPromptTests(unittest.TestCase):
    def test_system_agent_comment_indices_and_json_braces(self) -> None:
        template = 'Allowlist: {agent_comment_indices}\nExample: {{"answered":true}}'
        out = build_system_prompt(template, "1, 3, 5")
        self.assertIn("Allowlist: 1, 3, 5", out)
        self.assertIn('Example: {"answered":true}', out)

    def test_user_placeholders_substituted(self) -> None:
        template = (
            "Tags: {tags}\n{formatted_comments}\n"
            "Subj: {subject}\nStatus: {status}\n"
        )
        ticket = {"subject": "S", "status": "open", "tags": ["a"]}
        out = build_user_prompt(
            template,
            ticket,
            "Comment 0 [Agent]: hi",
        )
        self.assertIn("Comment 0 [Agent]: hi", out)
        self.assertIn("Tags: (none)", out)
        self.assertNotIn("Tags: a", out)
        self.assertIn("Subj: S", out)
        self.assertIn("Status: open", out)


if __name__ == "__main__":
    unittest.main()
