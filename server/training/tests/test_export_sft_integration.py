"""Integration-style tests: validation fail-fast, split shard sizes."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.export_sft import run_export_sft


def _cfg_block() -> str:
    return "\n".join(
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


class TestExportSftIntegration(unittest.TestCase):
    def test_invalid_dataset_row_fails_fast(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ds = root / "dataset"
            ds.mkdir(parents=True)
            (ds / "configuration.yaml").write_text(_cfg_block() + "\n", encoding="utf-8")
            (ds / "select_answer_system.txt").write_text("s", encoding="utf-8")
            (ds / "select_answer_user.txt").write_text("u", encoding="utf-8")
            (root / "agent_ids.yaml").write_text("authors:\n  1: A\n", encoding="utf-8")

            bad = {
                "messages": [
                    {"role": "system", "content": "x"},
                    {"role": "user", "content": "u"},
                    {"role": "assistant", "content": "a"},
                ],
                "ticket_id": 1,
                "answered": "not-a-bool",
                "suppressed": False,
                "gold_from_role": "agent",
                "comment_idx": 0,
                "question_quality": "high",
                "question_quality_confidence": "high",
            }
            (ds / "sharegpt.jsonl").write_text(json.dumps(bad) + "\n", encoding="utf-8")
            rec = {
                "ticket": {
                    "id": 1,
                    "created_at": "2020-01-01T00:00:00Z",
                    "requester_id": 2,
                    "subject": "x",
                    "description": "d",
                },
                "comments": [],
            }
            (root / "tickets.ndjson").write_text(json.dumps(rec) + "\n", encoding="utf-8")
            sft = root / "sft_export.yaml"
            sft.write_text("schema_version: 1\nsystem_prompt: sys\n", encoding="utf-8")

            rc = run_export_sft(
                dataset_dir=ds,
                sft_config_path=sft,
                trainable_only=False,
                split_mode="hash",
                seed="s",
                train_ratio=0.85,
                val_ratio=0.10,
                test_ratio=0.05,
                as_of=None,
                out_dir=None,
                base_dir=root,
            )
            self.assertEqual(rc, 1)

    def test_default_split_ratios_twenty_rows(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ds = root / "dataset"
            ds.mkdir(parents=True)
            (ds / "configuration.yaml").write_text(_cfg_block() + "\n", encoding="utf-8")
            (ds / "select_answer_system.txt").write_text("s", encoding="utf-8")
            (ds / "select_answer_user.txt").write_text("u", encoding="utf-8")
            (root / "agent_ids.yaml").write_text("authors:\n  1: A\n", encoding="utf-8")

            lines_ndjson: list[str] = []
            lines_sg: list[str] = []
            for i in range(20):
                tid = 3000 + i
                # Monotonic created_at so temporal split order matches insertion order.
                lines_ndjson.append(
                    json.dumps(
                        {
                            "ticket": {
                                "id": tid,
                                "created_at": f"2020-01-{i + 1:02d}T00:00:00Z",
                                "requester_id": 2,
                                "subject": "x",
                                "description": "d",
                            },
                            "comments": [{"author_id": 2, "body": "c", "public": True}],
                        },
                        ensure_ascii=False,
                    )
                )
                row = {
                    "messages": [
                        {"role": "system", "content": "sys"},
                        {"role": "user", "content": "h"},
                        {"role": "assistant", "content": "g"},
                    ],
                    "ticket_id": tid,
                    "comment_idx": 0,
                    "answered": True,
                    "suppressed": False,
                    "gold_from_role": "agent",
                    "question_quality": "high",
                    "question_quality_confidence": "high",
                }
                lines_sg.append(json.dumps(row, ensure_ascii=False))
            (root / "tickets.ndjson").write_text("\n".join(lines_ndjson) + "\n", encoding="utf-8")
            (ds / "sharegpt.jsonl").write_text("\n".join(lines_sg) + "\n", encoding="utf-8")
            sft = root / "sft_export.yaml"
            sft.write_text("schema_version: 1\nsystem_prompt: sys\n", encoding="utf-8")

            rc = run_export_sft(
                dataset_dir=ds,
                sft_config_path=sft,
                trainable_only=False,
                split_mode="temporal",
                seed="support-trainer",
                train_ratio=0.85,
                val_ratio=0.10,
                test_ratio=0.05,
                as_of=None,
                out_dir=None,
                base_dir=root,
            )
            self.assertEqual(rc, 0)
            def count(p: Path) -> int:
                if not p.is_file():
                    return 0
                return sum(1 for line in p.read_text(encoding="utf-8").splitlines() if line.strip())

            sft_dir = ds / "sft"
            nt, nv, nte = count(sft_dir / "train.jsonl"), count(sft_dir / "val.jsonl"), count(sft_dir / "test.jsonl")
            self.assertEqual(nt + nv + nte, 20)
            self.assertEqual(nt, 17)
            self.assertEqual(nv, 2)
            self.assertEqual(nte, 1)


if __name__ == "__main__":
    unittest.main()
