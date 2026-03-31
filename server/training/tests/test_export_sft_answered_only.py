"""export-sft --trainable-only filter tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.export_sft import run_export_sft


def _minimal_dataset(root: Path, chatml_row: dict) -> tuple[Path, Path]:
    ds = root / "dataset"
    ds.mkdir(parents=True)
    (ds / "configuration.yaml").write_text(
        "\n".join(
            [
                "schema_version: 2",
                "approach: multi-turn",
                "experiment: e",
                "provider: openai_compat",
                "generation: {}",
                "system_prompt_file: select_answer_system.txt",
                "user_prompt_file: select_answer_user.txt",
                "input: tickets.ndjson",
                "agent_ids_config: agent_ids.yaml",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (ds / "select_answer_system.txt").write_text("s", encoding="utf-8")
    (ds / "select_answer_user.txt").write_text("u", encoding="utf-8")
    (root / "agent_ids.yaml").write_text("authors:\n  1: A\n", encoding="utf-8")
    rec = {
        "ticket": {
            "id": 2001,
            "created_at": "2020-01-01T00:00:00Z",
            "requester_id": 2,
            "subject": "x",
            "description": "d",
        },
        "comments": [{"author_id": 2, "body": "c0", "public": True}],
    }
    (root / "tickets.ndjson").write_text(json.dumps(rec) + "\n", encoding="utf-8")
    (ds / "sharegpt.jsonl").write_text(json.dumps(chatml_row) + "\n", encoding="utf-8")
    sft = root / "sft_export.yaml"
    sft.write_text("schema_version: 1\nsystem_prompt: sys\n", encoding="utf-8")
    return ds, sft


class TestTrainableOnly(unittest.TestCase):
    def test_trainable_only_excludes_unanswered(self) -> None:
        row = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "h"},
                {"role": "assistant", "content": "g"},
            ],
            "ticket_id": 2001,
            "comment_idx": 0,
            "answered": False,
            "suppressed": False,
            "gold_from_role": "agent",
            "question_quality": "high",
            "question_quality_confidence": "high",
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ds, sft = _minimal_dataset(root, row)
            rc = run_export_sft(
                dataset_dir=ds,
                sft_config_path=sft,
                trainable_only=True,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
            )
            self.assertEqual(rc, 0)
            train = (ds / "sft" / "train.jsonl").read_text(encoding="utf-8").strip()
            self.assertEqual(train, "")

    def test_trainable_only_includes_answered_unsuppressed(self) -> None:
        row = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "h"},
                {"role": "assistant", "content": "g"},
            ],
            "ticket_id": 2001,
            "comment_idx": 0,
            "answered": True,
            "suppressed": False,
            "gold_from_role": "agent",
            "question_quality": "high",
            "question_quality_confidence": "high",
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ds, sft = _minimal_dataset(root, row)
            rc = run_export_sft(
                dataset_dir=ds,
                sft_config_path=sft,
                trainable_only=True,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
            )
            self.assertEqual(rc, 0)
            train = (ds / "sft" / "train.jsonl").read_text(encoding="utf-8").strip()
            self.assertNotEqual(train, "")
            loaded = json.loads(train.splitlines()[0])
            self.assertTrue(loaded["answered"])
            self.assertFalse(loaded["suppressed"])


if __name__ == "__main__":
    unittest.main()
