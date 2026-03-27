"""Tests for SFT export helpers (temporal split, as-of parsing)."""

from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from training.data.export_sft import assign_temporal_split, parse_as_of_cli, run_export_sft


class TestExportSft(unittest.TestCase):
    def test_run_export_sft_no_approach_parameter(self) -> None:
        sig = inspect.signature(run_export_sft)
        self.assertNotIn("approach", sig.parameters)

    def test_assign_temporal_split_ordering(self) -> None:
        a = {"ticket_id": 1, "__ts__": datetime(2020, 1, 1, tzinfo=timezone.utc)}
        b = {"ticket_id": 2, "__ts__": datetime(2021, 1, 1, tzinfo=timezone.utc)}
        c = {"ticket_id": 3, "__ts__": datetime(2022, 1, 1, tzinfo=timezone.utc)}
        pairs = assign_temporal_split([c, a, b], train_ratio=0.34, val_ratio=0.34, test_ratio=0.32)
        self.assertEqual([p[0]["ticket_id"] for p in pairs], [1, 2, 3])
        self.assertEqual([p[1] for p in pairs], ["train", "val", "test"])

    def test_parse_as_of_date_only(self) -> None:
        dt = parse_as_of_cli("2024-06-15")
        self.assertIsNotNone(dt)
        assert dt is not None
        self.assertEqual(dt.year, 2024)
        self.assertEqual(dt.month, 6)
        self.assertEqual(dt.day, 15)
        self.assertEqual(dt.hour, 23)

    def test_parse_as_of_none(self) -> None:
        self.assertIsNone(parse_as_of_cli(None))
        self.assertIsNone(parse_as_of_cli(""))

    def _write_minimal_fixture(self, root: Path, *, skip_empty_answered_target: bool | None = None) -> tuple[Path, Path]:
        dataset_dir = root / "dataset"
        dataset_dir.mkdir(parents=True, exist_ok=True)

        # Minimal stage-3 frozen config required by load_answer_selection_config.
        (dataset_dir / "answer_selection.yaml").write_text(
            "\n".join(
                [
                    "experiment: test-exp",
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
        (dataset_dir / "select_answer_system.txt").write_text("sys", encoding="utf-8")
        (dataset_dir / "select_answer_user.txt").write_text("usr", encoding="utf-8")

        (root / "agent_ids.yaml").write_text("authors:\n  4175: Neil\n", encoding="utf-8")

        ticket_1 = {
            "ticket": {
                "id": 1001,
                "created_at": "2020-01-02T00:00:00Z",
                "requester_id": 999,
                "subject": "s1",
                "description": "d1",
            },
            "comments": [
                {"id": 1, "author_id": 999, "body": "customer", "public": True},
                {"id": 2, "author_id": 4175, "body": "", "public": False},
            ],
        }
        ticket_2 = {
            "ticket": {
                "id": 1002,
                "created_at": "2020-01-03T00:00:00Z",
                "requester_id": 888,
                "subject": "s2",
                "description": "d2",
            },
            "comments": [
                {"id": 11, "author_id": 888, "body": "customer", "public": True},
                {"id": 12, "author_id": 4175, "body": "agent reply", "public": True},
            ],
        }
        with (root / "tickets.ndjson").open("w", encoding="utf-8") as fh:
            fh.write(json.dumps(ticket_1, ensure_ascii=False) + "\n")
            fh.write(json.dumps(ticket_2, ensure_ascii=False) + "\n")

        answers = [
            {"ticket_id": 1001, "comment_idx": 1, "answered": True, "source": "llm"},
            {"ticket_id": 1002, "comment_idx": 1, "answered": True, "source": "llm"},
        ]
        with (dataset_dir / "answers.jsonl").open("w", encoding="utf-8") as fh:
            for row in answers:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

        body_cfg = (Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml").resolve()
        lines = [
            "schema_version: 1",
            "system_prompt: test system prompt",
            "y_none: fallback",
            f"body_strip_config: {body_cfg}",
        ]
        if skip_empty_answered_target is not None:
            lines.append(f"skip_empty_answered_target: {'true' if skip_empty_answered_target else 'false'}")
        sft_cfg = root / "sft_export.yaml"
        sft_cfg.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return dataset_dir, sft_cfg

    def test_run_export_sft_defaults_skip_empty_answered_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root)
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                answered_only=False,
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

            train_rows = [
                json.loads(line)
                for line in (dataset_dir / "sft" / "train.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(train_rows), 1)
            self.assertEqual(train_rows[0]["ticket_id"], 1002)

            manifest = json.loads((dataset_dir / "sft" / "export_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["skipped"]["empty_answered_target"], 1)

    def test_run_export_sft_can_disable_skip_empty_answered_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root, skip_empty_answered_target=False)
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                answered_only=False,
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

            train_rows = [
                json.loads(line)
                for line in (dataset_dir / "sft" / "train.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(train_rows), 2)

            manifest = json.loads((dataset_dir / "sft" / "export_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["skipped"]["empty_answered_target"], 0)


if __name__ == "__main__":
    unittest.main()
