"""Tests for stage-3 Unsloth data export."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.export_unsloth_data import DEFAULT_CONVERSATION_SYSTEM_PROMPT, run_export_unsloth_data


class TestExportUnslothData(unittest.TestCase):
    def _write_fixture(self, root: Path) -> Path:
        dataset_dir = root / "dataset"
        dataset_dir.mkdir(parents=True, exist_ok=True)

        (dataset_dir / "configuration.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 2",
                    "approach: multi-turn",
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

        tickets = [
            {
                "ticket": {"id": 101, "description": "desc 101"},
                "comments": [
                    {"id": 1, "author_id": 9001, "body": "customer 101"},
                    {"id": 2, "author_id": 4175, "body": "agent 101"},
                ],
            },
            {
                "ticket": {"id": 102, "description": "desc 102"},
                "comments": [
                    {"id": 11, "author_id": 9002, "body": "customer 102"},
                    {"id": 12, "author_id": 4175, "body": "agent 102"},
                ],
            },
            {
                "ticket": {"id": 103, "description": "desc 103"},
                "comments": [
                    {"id": 21, "author_id": 9003, "body": "only customer"},
                ],
            },
            {
                "ticket": {"id": 106, "description": "zendesk_opening_106"},
                "comments": [
                    {"id": 31, "author_id": 9004, "body": "first_comment_106"},
                ],
            },
        ]
        with (root / "tickets.ndjson").open("w", encoding="utf-8") as fh:
            for rec in tickets:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        (root / "agent_ids.yaml").write_text("authors:\n  4175: Agent\n", encoding="utf-8")

        answers = [
            {
                "ticket_id": 101,
                "comment_idx": 1,
                "answered": True,
                "source": "llm",
                "ticket_summary": "ts 101",
                "comments_summary": "cs 101",
                "created_at": "2026-01-01T00:00:00+00:00",
            },
            {
                "ticket_id": 102,
                "comment_idx": 1,
                "answered": False,
                "source": "llm",
                "ticket_summary": "ts 102",
                "comments_summary": "cs 102",
                "created_at": "2026-01-01T00:01:00+00:00",
            },
            {
                "ticket_id": 105,
                "comment_idx": 0,
                "answered": None,
                "source": "llm_parse_fail",
            },
            {
                "ticket_id": 999,
                "comment_idx": 1,
                "answered": True,
                "source": "llm",
                "ticket_summary": "missing ticket",
                "comments_summary": "missing ticket",
                "created_at": "2026-01-01T00:02:00+00:00",
            },
            {
                "ticket_id": 106,
                "comment_idx": 0,
                "answered": True,
                "source": "llm",
                "ticket_summary": "ts 106",
                "comments_summary": "cs 106",
                "created_at": "2026-01-01T00:03:30+00:00",
            },
            {
                "ticket_id": 103,
                "comment_idx": 99,
                "answered": True,
                "source": "llm",
                "ticket_summary": "bad idx",
                "comments_summary": "bad idx",
                "created_at": "2026-01-01T00:03:00+00:00",
            },
            {
                "ticket_id": 104,
                "comment_idx": 1,
                "answered": None,
                "api_failed": True,
                "source": "llm_api_fail",
            },
        ]
        with (dataset_dir / "stage_2_audit.jsonl").open("w", encoding="utf-8") as fh:
            for row in answers:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return dataset_dir

    def test_export_unsloth_data_maps_expected_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir = self._write_fixture(root)
            out = dataset_dir / "unsloth-data.jsonl"

            rc = run_export_unsloth_data(
                dataset_dir=dataset_dir,
                answered_only=True,
                out_path=out,
                base_dir=root,
            )
            self.assertEqual(rc, 0)
            self.assertTrue(out.is_file())

            rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(rows), 2)

            by_tid = {r["ticket_id"]: r for r in rows}
            self.assertEqual(set(by_tid.keys()), {101, 106})

            r101 = by_tid[101]
            self.assertEqual(r101["comment_idx"], 1)
            self.assertEqual(r101["ticket_desc"], "customer 101")
            self.assertEqual(r101["ticket_summary"], "ts 101")
            self.assertEqual(r101["answered"], True)
            self.assertEqual(r101["answer"], "agent 101")
            self.assertEqual(r101["comments_summary"], "cs 101")
            self.assertEqual(r101["created_at"], "2026-01-01T00:00:00+00:00")

            r106 = by_tid[106]
            self.assertEqual(r106["comment_idx"], 0)
            self.assertEqual(r106["ticket_desc"], "zendesk_opening_106")

    def test_export_unsloth_data_unanswered_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir = self._write_fixture(root)
            out = dataset_dir / "unsloth-unanswered.jsonl"

            rc = run_export_unsloth_data(
                dataset_dir=dataset_dir,
                answered_only=False,
                out_path=out,
                base_dir=root,
            )
            self.assertEqual(rc, 0)
            rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(rows), 1)
            r102 = rows[0]
            self.assertEqual(r102["ticket_id"], 102)
            self.assertEqual(r102["answered"], False)
            self.assertEqual(r102["answer"], "agent 102")

    def test_export_unsloth_data_conversations_mode_sharegpt_shape(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir = self._write_fixture(root)
            out = dataset_dir / "unsloth-conversations.jsonl"

            rc = run_export_unsloth_data(
                dataset_dir=dataset_dir,
                answered_only=True,
                out_path=out,
                base_dir=root,
                conversations=True,
            )
            self.assertEqual(rc, 0)
            rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(rows), 2)
            by_tid = {r["ticket_id"]: r for r in rows}

            r101 = by_tid[101]
            turns101 = r101["conversations"]
            self.assertEqual(turns101[0], {"from": "system", "value": DEFAULT_CONVERSATION_SYSTEM_PROMPT})
            self.assertEqual(turns101[1], {"from": "human", "value": "customer 101"})
            self.assertEqual(turns101[2], {"from": "gpt", "value": "agent 101"})
            self.assertEqual(len(turns101), 3)

            r106 = by_tid[106]
            turns106 = r106["conversations"]
            self.assertEqual(len(turns106), 2)
            self.assertEqual(turns106[0], {"from": "system", "value": DEFAULT_CONVERSATION_SYSTEM_PROMPT})
            self.assertEqual(turns106[1], {"from": "human", "value": "first_comment_106"})


if __name__ == "__main__":
    unittest.main()
