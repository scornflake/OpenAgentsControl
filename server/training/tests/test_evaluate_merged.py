"""Tests for stage 10 evaluate merged-HF prerequisites and labels."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import yaml

from training.train.evaluate import generation_model_label
from training.train.generate_batch import merged_hf_cache_model_id


class TestGenerationModelLabel(unittest.TestCase):
    def test_uses_base_model_from_training_config(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            exp = Path(td)
            (exp / "training_config.yaml").write_text(
                yaml.safe_dump({"base_model": "Qwen/Qwen3.5-0.8B", "dataset_dir": "x"}),
                encoding="utf-8",
            )
            self.assertEqual(generation_model_label(exp), "Qwen/Qwen3.5-0.8B (merged)")

    def test_fallback_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            exp = Path(td)
            self.assertEqual(generation_model_label(exp), "merged-hf")


class TestMergedHfCacheModelId(unittest.TestCase):
    def test_includes_config_hash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "config.json").write_text('{"a": 1}', encoding="utf-8")
            mid = merged_hf_cache_model_id(root)
            self.assertIn("#", mid)
            self.assertIn(str(root.resolve()), mid)


if __name__ == "__main__":
    unittest.main()
