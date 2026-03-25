"""Unit tests for SFT load precision (4-bit vs bf16) and Qwen3.5 detection."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.train.unsloth_compat import (
    infer_default_load_precision,
    is_qwen35_model_id,
    read_load_precision_from_training_run,
    resolve_load_precision,
)


class TestQwen35Detection(unittest.TestCase):
    def test_positive_ids(self) -> None:
        for mid in (
            "Qwen/Qwen3.5-4B-Instruct",
            "unsloth/Qwen3.5-4B",
            "org/Qwen3_5-9B",
            "x/qwen3-5-thing",
        ):
            with self.subTest(mid=mid):
                self.assertTrue(is_qwen35_model_id(mid))

    def test_negative_ids(self) -> None:
        for mid in (
            "Qwen/Qwen2.5-7B-Instruct",
            "Qwen/Qwen3-4B",
            "meta-llama/Llama-3.1-8B-Instruct",
        ):
            with self.subTest(mid=mid):
                self.assertFalse(is_qwen35_model_id(mid))


class TestInferDefault(unittest.TestCase):
    def test_fresh_defaults(self) -> None:
        self.assertEqual(infer_default_load_precision("Qwen/Qwen3.5-4B-Instruct"), "bf16")
        self.assertEqual(infer_default_load_precision("meta-llama/Llama-3.1-8B-Instruct"), "4bit")


class TestResolveLoadPrecision(unittest.TestCase):
    def test_explicit_wins(self) -> None:
        self.assertEqual(
            resolve_load_precision(
                "bf16",
                base_model="meta-llama/Llama-3.1-8B-Instruct",
                prev_adapter_dir=None,
            ),
            "bf16",
        )

    def test_continue_reads_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = Path(td)
            (art / "training_run.json").write_text(
                json.dumps({"load_precision": "bf16"}),
                encoding="utf-8",
            )
            prev = art / "adapter"
            prev.mkdir()
            self.assertEqual(
                resolve_load_precision(
                    None,
                    base_model="meta-llama/Llama-3.1-8B-Instruct",
                    prev_adapter_dir=prev,
                ),
                "bf16",
            )

    def test_continue_manifest_missing_falls_back_to_heuristic(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = Path(td)
            (art / "training_run.json").write_text("{}", encoding="utf-8")
            prev = art / "adapter"
            prev.mkdir()
            self.assertEqual(
                resolve_load_precision(
                    None,
                    base_model="Qwen/Qwen3.5-4B-Instruct",
                    prev_adapter_dir=prev,
                ),
                "bf16",
            )


class TestReadManifest(unittest.TestCase):
    def test_read_valid(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "training_run.json"
            p.write_text(json.dumps({"load_precision": "bf16"}), encoding="utf-8")
            self.assertEqual(read_load_precision_from_training_run(p), "bf16")

    def test_read_missing_file(self) -> None:
        self.assertIsNone(read_load_precision_from_training_run(Path("/nonexistent/training_run.json")))


class TestCliGuard(unittest.TestCase):
    """Mirror the ``sft.py`` guard: explicit ``--precision 4bit`` is invalid for Qwen3.5."""

    def test_explicit_4bit_qwen35_is_disallowed(self) -> None:
        explicit = "4bit"
        base = "Qwen/Qwen3.5-4B-Instruct"
        self.assertTrue(explicit == "4bit" and is_qwen35_model_id(base))


if __name__ == "__main__":
    unittest.main()
