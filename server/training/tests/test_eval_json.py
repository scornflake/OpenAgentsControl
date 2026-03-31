"""Tests for strict generation/judge JSON schemas in evaluation pipeline."""

from __future__ import annotations

import unittest

from training.train.generate_batch import (
    GENERATION_SCHEMA_VERSION,
    generation_cache_key,
    validate_generation_row,
)
from training.train.judge import JUDGE_PROMPT, judge_cache_key, parse_judgment_json


class TestJudgeJsonSchema(unittest.TestCase):
    def test_parse_valid_json(self) -> None:
        raw = (
            '{"winner":"B","scores":{"relevance_correctness":8.5,"empathy_tone":7,'
            '"conciseness_clarity":9,"resolution_effectiveness":8},"rationale":"good"}'
        )
        got = parse_judgment_json(raw)
        self.assertEqual(got["winner"], "B")
        self.assertAlmostEqual(got["scores"]["relevance_correctness"], 8.5)
        self.assertEqual(got["rationale"], "good")

    def test_parse_invalid_winner_raises(self) -> None:
        raw = (
            '{"winner":"C","scores":{"relevance_correctness":8,"empathy_tone":7,'
            '"conciseness_clarity":9,"resolution_effectiveness":8},"rationale":"x"}'
        )
        with self.assertRaises(ValueError):
            parse_judgment_json(raw)

    def test_parse_invalid_json_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_judgment_json("not-json")


class TestJudgeCacheKey(unittest.TestCase):
    def test_cache_key_stable(self) -> None:
        k1 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="a",
            generated="b",
            prompt_template=JUDGE_PROMPT,
        )
        k2 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="a",
            generated="b",
            prompt_template=JUDGE_PROMPT,
        )
        self.assertEqual(k1, k2)
        self.assertEqual(len(k1), 64)

    def test_cache_key_differs_on_generated(self) -> None:
        k1 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="a",
            generated="b",
            prompt_template=JUDGE_PROMPT,
        )
        k2 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="a",
            generated="c",
            prompt_template=JUDGE_PROMPT,
        )
        self.assertNotEqual(k1, k2)

    def test_cache_key_differs_on_train_scope(self) -> None:
        common = dict(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="a",
            generated="b",
            prompt_template=JUDGE_PROMPT,
        )
        k1 = judge_cache_key(**common, train_base_model="meta-llama/run-a", train_dataset_dir="data/p/x", train_approach="multi-turn")
        k2 = judge_cache_key(**common, train_base_model="meta-llama/run-b", train_dataset_dir="data/p/x", train_approach="multi-turn")
        self.assertNotEqual(k1, k2)

    def test_cache_key_differs_on_compare_scope(self) -> None:
        common = dict(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="left",
            generated="right",
            prompt_template=JUDGE_PROMPT,
        )
        k1 = judge_cache_key(
            **common,
            compare_left_base_model="L1",
            compare_left_dataset_dir="d",
            compare_left_approach="multi-turn",
            compare_right_base_model="R1",
            compare_right_dataset_dir="d",
            compare_right_approach="summarize",
        )
        k2 = judge_cache_key(
            **common,
            compare_left_base_model="L1",
            compare_left_dataset_dir="d",
            compare_left_approach="multi-turn",
            compare_right_base_model="R2",
            compare_right_dataset_dir="d",
            compare_right_approach="summarize",
        )
        self.assertNotEqual(k1, k2)

    def test_cache_key_differs_on_gold_source(self) -> None:
        k1 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="same",
            generated="b",
            prompt_template=JUDGE_PROMPT,
            gold_source="sft",
        )
        k2 = judge_cache_key(
            judge_model="m",
            max_tokens=300,
            temperature=0.0,
            ticket="t",
            gold="same",
            generated="b",
            prompt_template=JUDGE_PROMPT,
            gold_source="platinum",
        )
        self.assertNotEqual(k1, k2)


class TestGenerationCacheKey(unittest.TestCase):
    def test_api_key_unchanged_when_hf_extras_omitted(self) -> None:
        k = generation_cache_key(
            prompt_hash="p",
            model="gpt-4o-mini",
            temperature=0.0,
            max_tokens=1024,
            completion_tokens_param="max_tokens",
            enable_thinking=False,
        )
        self.assertEqual(len(k), 64)

    def test_hf_extras_change_key(self) -> None:
        base = dict(
            prompt_hash="p",
            model="/tmp/merged#deadbeef",
            temperature=0.2,
            max_tokens=1024,
            completion_tokens_param="local_hf",
            enable_thinking=False,
        )
        k1 = generation_cache_key(**base, repetition_penalty=1.15, top_p=0.9)
        k2 = generation_cache_key(**base, repetition_penalty=1.2, top_p=0.9)
        self.assertNotEqual(k1, k2)


class TestGenerationSchema(unittest.TestCase):
    def test_validate_generation_row_ok(self) -> None:
        row = {
            "schema_version": GENERATION_SCHEMA_VERSION,
            "id": 1,
            "ticket": "t",
            "gold": "g",
            "generated": "r",
            "ticket_id": 123,
            "comment_idx": 2,
            "dataset_name": "hash_benchmark",
            "evaluation_id": "eval-1",
            "model_name": "model/x",
            "prompt_hash": "abc",
            "gold_source": "sft",
        }
        validate_generation_row(row)

    def test_validate_generation_row_missing_field_raises(self) -> None:
        row = {
            "schema_version": GENERATION_SCHEMA_VERSION,
            "id": 1,
        }
        with self.assertRaises(ValueError):
            validate_generation_row(row)


if __name__ == "__main__":
    unittest.main()
