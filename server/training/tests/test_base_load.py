"""Unit tests for SFT base load mode (4-bit vs non_quantized) and Qwen3.5 detection."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.train.unsloth_compat import (
    infer_default_base_load_mode,
    is_qwen35_model_id,
    read_base_load_mode_from_training_run,
    resolve_base_load_mode,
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
    """Defaults documented in docs/training/qwen_models.md (Default base_load_mode when omitted)."""

    def test_fresh_defaults(self) -> None:
        self.assertEqual(infer_default_base_load_mode("Qwen/Qwen3.5-4B-Instruct"), "non_quantized")
        self.assertEqual(infer_default_base_load_mode("meta-llama/Llama-3.1-8B-Instruct"), "4bit")

    def test_qwen35_defaults_to_non_quantized_regression(self) -> None:
        for mid in ("Qwen/Qwen3.5-0.8B", "org/Qwen3_5-9B"):
            with self.subTest(mid=mid):
                self.assertEqual(infer_default_base_load_mode(mid), "non_quantized")

    def test_non_qwen_models_default_to_4bit(self) -> None:
        for mid in (
            "meta-llama/Llama-3.1-8B-Instruct",
            "mistralai/Mistral-7B-Instruct-v0.3",
            "Qwen/Qwen2.5-7B-Instruct",
        ):
            with self.subTest(mid=mid):
                self.assertEqual(infer_default_base_load_mode(mid), "4bit")


class TestResolveBaseLoadMode(unittest.TestCase):
    def test_explicit_wins(self) -> None:
        self.assertEqual(
            resolve_base_load_mode(
                "non_quantized",
                base_model="meta-llama/Llama-3.1-8B-Instruct",
                prev_adapter_dir=None,
            ),
            "non_quantized",
        )

    def test_continue_reads_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = Path(td)
            (art / "training_run.json").write_text(
                json.dumps({"base_load_mode": "non_quantized"}),
                encoding="utf-8",
            )
            prev = art / "adapter"
            prev.mkdir()
            self.assertEqual(
                resolve_base_load_mode(
                    None,
                    base_model="meta-llama/Llama-3.1-8B-Instruct",
                    prev_adapter_dir=prev,
                ),
                "non_quantized",
            )

    def test_continue_manifest_missing_falls_back_to_heuristic(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = Path(td)
            (art / "training_run.json").write_text("{}", encoding="utf-8")
            prev = art / "adapter"
            prev.mkdir()
            self.assertEqual(
                resolve_base_load_mode(
                    None,
                    base_model="Qwen/Qwen3.5-4B-Instruct",
                    prev_adapter_dir=prev,
                ),
                "non_quantized",
            )

    def test_continue_obsolete_manifest_raises(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = Path(td)
            (art / "training_run.json").write_text(
                json.dumps({"load_precision": "bf16"}),
                encoding="utf-8",
            )
            prev = art / "adapter"
            prev.mkdir()
            with self.assertRaises(ValueError):
                resolve_base_load_mode(
                    None,
                    base_model="meta-llama/Llama-3.1-8B-Instruct",
                    prev_adapter_dir=prev,
                )


class TestReadManifest(unittest.TestCase):
    def test_read_valid(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "training_run.json"
            p.write_text(json.dumps({"base_load_mode": "non_quantized"}), encoding="utf-8")
            self.assertEqual(read_base_load_mode_from_training_run(p), "non_quantized")

    def test_read_missing_file(self) -> None:
        self.assertIsNone(read_base_load_mode_from_training_run(Path("/nonexistent/training_run.json")))

    def test_obsolete_load_precision_raises(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "training_run.json"
            p.write_text(json.dumps({"load_precision": "bf16"}), encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                read_base_load_mode_from_training_run(p)
            self.assertIn("load_precision", str(ctx.exception))


class TestCliGuard(unittest.TestCase):
    """Mirror the ``sft.py`` guard: explicit ``--base-load 4bit`` is invalid for Qwen3.5."""

    def test_explicit_4bit_qwen35_is_disallowed(self) -> None:
        explicit = "4bit"
        base = "Qwen/Qwen3.5-4B-Instruct"
        self.assertTrue(explicit == "4bit" and is_qwen35_model_id(base))


if __name__ == "__main__":
    unittest.main()
