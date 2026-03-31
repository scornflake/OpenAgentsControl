from __future__ import annotations

import tempfile
import textwrap
import unittest
from pathlib import Path

from training.train.experiment_config import load_experiment_prompt_config


class ExperimentConfigTests(unittest.TestCase):
    def test_loads_required_prompt_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            dataset_dir = root / "data" / "datasets" / "demo"
            dataset_dir.mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    base_model: Qwen/Qwen3.5-0.8B
                    approach: multi-turn
                    enable_thinking: false
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            cfg = load_experiment_prompt_config(exp_dir, here=root, label="chat")

            self.assertEqual(cfg.dataset_dir, dataset_dir.resolve())
            self.assertEqual(cfg.dataset_dir_rel, "data/datasets/demo")
            self.assertEqual(cfg.base_model, "Qwen/Qwen3.5-0.8B")
            self.assertEqual(cfg.approach, "multi-turn")
            self.assertFalse(cfg.enable_thinking)
            self.assertEqual(cfg.chat_system_message_extra, "")

    def test_approach_letter_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                "dataset_dir: data/datasets/demo\n"
                "base_model: Qwen/Qwen3.5-0.8B\n"
                "approach: C\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(SystemExit, "multi-turn or summarize"):
                load_experiment_prompt_config(exp_dir, here=root, label="t")

    def test_missing_enable_thinking_defaults_false(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    base_model: Qwen/Qwen3.5-0.8B
                    approach: multi-turn
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            cfg = load_experiment_prompt_config(exp_dir, here=root, label="chat")
            self.assertFalse(cfg.enable_thinking)
            self.assertEqual(cfg.chat_system_message_extra, "")

    def test_missing_base_model_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    approach: multi-turn
                    enable_thinking: false
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(SystemExit, "base_model"):
                load_experiment_prompt_config(exp_dir, here=root, label="chat")

    def test_invalid_enable_thinking_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    base_model: Qwen/Qwen3.5-0.8B
                    approach: multi-turn
                    enable_thinking: magic
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(SystemExit, "enable_thinking"):
                load_experiment_prompt_config(exp_dir, here=root, label="chat")

    def test_chat_system_message_extra_optional(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    base_model: Qwen/Qwen3.5-0.8B
                    approach: multi-turn
                    enable_thinking: false
                    chat_system_message_extra: "  padded extra  "
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            cfg = load_experiment_prompt_config(exp_dir, here=root, label="chat")
            self.assertEqual(cfg.chat_system_message_extra, "padded extra")

    def test_invalid_chat_system_message_extra_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                textwrap.dedent(
                    """
                    dataset_dir: data/datasets/demo
                    base_model: Qwen/Qwen3.5-0.8B
                    approach: multi-turn
                    enable_thinking: false
                    chat_system_message_extra: [1, 2]
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(SystemExit, "chat_system_message_extra"):
                load_experiment_prompt_config(exp_dir, here=root, label="chat")

    def test_invalid_approach_letter_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exp_dir = root / "data" / "experiments" / "demo"
            exp_dir.mkdir(parents=True)
            (root / "data" / "datasets" / "demo").mkdir(parents=True)
            (exp_dir / "training_config.yaml").write_text(
                "dataset_dir: data/datasets/demo\n"
                "base_model: Qwen/Qwen3.5-0.8B\n"
                "approach: A\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(SystemExit, "multi-turn or summarize"):
                load_experiment_prompt_config(exp_dir, here=root, label="chat")


if __name__ == "__main__":
    unittest.main()
