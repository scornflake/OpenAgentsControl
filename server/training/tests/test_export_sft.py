"""Tests for SFT export (dataset JSONL → HF messages), temporal split, as-of parsing."""

from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from training.data.export_sft import (
    EXPORT_MANIFEST_SCHEMA_VERSION,
    assign_temporal_split,
    parse_as_of_cli,
    run_export_sft,
)


def _chatml_line(
    *,
    ticket_id: int,
    comment_idx: int,
    answered: bool,
    question_quality: str,
    system: str,
    user: str,
    assistant: str,
    suppressed: bool = False,
    gold_from_role: str = "agent",
) -> dict:
    return {
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "ticket_id": ticket_id,
        "comment_idx": comment_idx,
        "answered": answered,
        "suppressed": suppressed,
        "gold_from_role": gold_from_role,
        "question_quality": question_quality,
        "question_quality_confidence": "high",
    }


class TestExportSft(unittest.TestCase):
    def test_run_export_sft_no_approach_parameter(self) -> None:
        sig = inspect.signature(run_export_sft)
        self.assertNotIn("approach", sig.parameters)
        self.assertIn("min_quality", sig.parameters)
        self.assertIn("only_assistant", sig.parameters)

    def test_min_quality_med_excludes_low_tier_row(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root)
            # Replace dataset JSONL with one high + one low quality row (same as 1001/1002 content).
            sys_txt = "test system prompt"
            sg = [
                _chatml_line(
                    ticket_id=1001,
                    comment_idx=1,
                    answered=True,
                    question_quality="low",
                    system=sys_txt,
                    user="customer",
                    assistant="low tier",
                ),
                _chatml_line(
                    ticket_id=1002,
                    comment_idx=1,
                    answered=True,
                    question_quality="high",
                    system=sys_txt,
                    user="customer",
                    assistant="agent reply",
                ),
            ]
            with (dataset_dir / "chatml.jsonl").open("w", encoding="utf-8") as fh:
                for row in sg:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")

            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
                min_quality="med",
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
            self.assertEqual(manifest["skipped"].get("quality_below_floor"), 1)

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

        sys_txt = "test system prompt"
        sg = [
            _chatml_line(
                ticket_id=1001,
                comment_idx=1,
                answered=True,
                question_quality="high",
                system=sys_txt,
                user="customer",
                assistant="",
            ),
            _chatml_line(
                ticket_id=1002,
                comment_idx=1,
                answered=True,
                question_quality="high",
                system=sys_txt,
                user="customer",
                assistant="agent reply",
            ),
        ]
        with (dataset_dir / "chatml.jsonl").open("w", encoding="utf-8") as fh:
            for row in sg:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

        lines = [
            "schema_version: 1",
            f"system_prompt: {sys_txt}",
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
                trainable_only=False,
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
            self.assertEqual(manifest["schema_version"], EXPORT_MANIFEST_SCHEMA_VERSION)
            self.assertEqual(manifest.get("export_row_format"), "chatml_messages")
            self.assertIn("chatml_jsonl", manifest)
            self.assertIn("chatml_sha256", manifest)
            self.assertNotIn("platinum", manifest)
            self.assertEqual(manifest["skipped"]["empty_answered_target"], 1)

            self.assertEqual(train_rows[0]["messages"][-1]["content"], "agent reply")

    def test_run_export_sft_can_disable_skip_empty_answered_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root, skip_empty_answered_target=False)
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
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
            self.assertEqual(manifest["schema_version"], EXPORT_MANIFEST_SCHEMA_VERSION)
            self.assertNotIn("platinum", manifest)
            self.assertEqual(manifest["skipped"]["empty_answered_target"], 0)

            by_id = {r["ticket_id"]: r for r in train_rows}
            self.assertEqual(by_id[1002]["messages"][-1]["content"], "agent reply")
            self.assertEqual(by_id[1001]["messages"][-1]["content"], "")

    def test_run_export_sft_comment_idx_zero_uses_zendesk_description(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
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
            (root / "agent_ids.yaml").write_text("authors:\n  4175: Neil\n", encoding="utf-8")

            ticket_3 = {
                "ticket": {
                    "id": 1003,
                    "created_at": "2020-01-04T00:00:00Z",
                    "requester_id": 777,
                    "subject": "s3",
                    "description": "ZD_ONLY",
                },
                "comments": [
                    {"id": 1, "author_id": 777, "body": "first_turn_body", "public": True},
                ],
            }
            with (root / "tickets.ndjson").open("w", encoding="utf-8") as fh:
                fh.write(json.dumps(ticket_3, ensure_ascii=False) + "\n")

            sys_txt = "test system prompt"
            sg = _chatml_line(
                ticket_id=1003,
                comment_idx=0,
                answered=True,
                question_quality="high",
                system=sys_txt,
                user="first_turn_body",
                assistant="first_turn_body",
            )
            with (dataset_dir / "chatml.jsonl").open("w", encoding="utf-8") as fh:
                fh.write(json.dumps(sg, ensure_ascii=False) + "\n")

            sft_cfg = root / "sft_export.yaml"
            sft_cfg.write_text(
                "\n".join(
                    [
                        "schema_version: 1",
                        f"system_prompt: {sys_txt}",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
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
            rows = [
                json.loads(line)
                for line in (dataset_dir / "sft" / "train.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(rows), 1)
            r = rows[0]
            self.assertEqual(r["messages"][-1]["content"], "first_turn_body")

    def test_run_export_sft_platinum_overrides_assistant_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root)
            plat = root / "custom_platinum.jsonl"
            plat.write_text(
                json.dumps(
                    {
                        "ticket_id": 1001,
                        "ideal_response": "  curated reply  ",
                        "rubric_points": [],
                        "updated_at": "2026-01-01T00:00:00Z",
                        "source": "manual",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
                platinum_path=plat,
            )
            self.assertEqual(rc, 0)

            train_rows = [
                json.loads(line)
                for line in (dataset_dir / "sft" / "train.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            by_id = {r["ticket_id"]: r for r in train_rows}
            self.assertEqual(len(train_rows), 2)
            self.assertEqual(by_id[1001]["messages"][-1]["content"], "curated reply")
            self.assertEqual(by_id[1002]["messages"][-1]["content"], "agent reply")

            manifest = json.loads((dataset_dir / "sft" / "export_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_version"], EXPORT_MANIFEST_SCHEMA_VERSION)
            pm = manifest["platinum"]
            self.assertEqual(pm["path"], str(plat.resolve()))
            self.assertEqual(pm["rows_loaded"], 1)
            self.assertEqual(pm["rows_applied"], 1)
            self.assertIn("sha256", pm)

    def test_run_export_sft_platinum_excluded_skips_ticket(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root)
            plat = root / "custom_platinum.jsonl"
            plat.write_text(
                json.dumps(
                    {
                        "ticket_id": 1001,
                        "excluded": True,
                        "ideal_response": "",
                        "rubric_points": [],
                        "updated_at": "2026-01-01T00:00:00Z",
                        "source": "manual",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
                platinum_path=plat,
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
            self.assertEqual(manifest["skipped"].get("platinum_excluded"), 1)

    def test_run_export_sft_excluded_sidecar(self) -> None:
        """Excluded platinum rows are written to excluded.jsonl and absent from train/val/test."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir, sft_cfg = self._write_minimal_fixture(root)
            plat = root / "custom_platinum.jsonl"
            plat.write_text(
                json.dumps(
                    {
                        "ticket_id": 1001,
                        "excluded": True,
                        "ideal_response": "some stored text",
                        "rubric_points": [],
                        "updated_at": "2026-01-01T00:00:00Z",
                        "source": "manual",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=False,
                split_mode="hash",
                seed="s",
                train_ratio=1.0,
                val_ratio=0.0,
                test_ratio=0.0,
                as_of=None,
                out_dir=None,
                base_dir=root,
                platinum_path=plat,
            )
            self.assertEqual(rc, 0)
            sft_dir = dataset_dir / "sft"

            excluded_path = sft_dir / "excluded.jsonl"
            self.assertTrue(excluded_path.is_file(), "excluded.jsonl not written")
            excluded_rows = [
                json.loads(line)
                for line in excluded_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(excluded_rows), 1)
            self.assertEqual(excluded_rows[0]["ticket_id"], 1001)

            for split in ("train", "val", "test"):
                split_path = sft_dir / f"{split}.jsonl"
                if not split_path.is_file():
                    continue
                split_rows = [
                    json.loads(line)
                    for line in split_path.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                split_ids = {r["ticket_id"] for r in split_rows}
                self.assertNotIn(1001, split_ids, f"ticket 1001 should not appear in {split}.jsonl")

            manifest = json.loads((sft_dir / "export_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["counts"].get("excluded"), 1)
            self.assertEqual(manifest["counts"].get("train"), 1)

            self.assertNotIn("__ts__", excluded_rows[0])
            self.assertNotIn("__platinum_applied__", excluded_rows[0])

    def test_only_assistant_default_excludes_customer_gold(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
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
            (root / "agent_ids.yaml").write_text("authors:\n  4175: Neil\n", encoding="utf-8")

            sys_txt = "test system prompt"
            for tid, created in ((2001, "2020-01-02T00:00:00Z"), (2002, "2020-01-03T00:00:00Z")):
                ticket = {
                    "ticket": {
                        "id": tid,
                        "created_at": created,
                        "requester_id": 999,
                        "subject": "s",
                        "description": "d",
                    },
                    "comments": [{"id": 1, "author_id": 999, "body": "c", "public": True}],
                }
                with (root / "tickets.ndjson").open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(ticket, ensure_ascii=False) + "\n")

            rows_chatml = [
                _chatml_line(
                    ticket_id=2001,
                    comment_idx=1,
                    answered=True,
                    question_quality="high",
                    system=sys_txt,
                    user="question",
                    assistant="agent fixes it",
                    gold_from_role="agent",
                ),
                {
                    "messages": [
                        {"role": "system", "content": sys_txt},
                        {"role": "user", "content": "question"},
                        {"role": "user", "content": "never mind, resolved"},
                    ],
                    "ticket_id": 2002,
                    "comment_idx": 2,
                    "answered": True,
                    "suppressed": False,
                    "gold_from_role": "customer",
                    "question_quality": "high",
                    "question_quality_confidence": "high",
                },
            ]
            with (dataset_dir / "chatml.jsonl").open("w", encoding="utf-8") as fh:
                for row in rows_chatml:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")

            sft_cfg = root / "sft_export.yaml"
            sft_cfg.write_text(f"schema_version: 1\nsystem_prompt: {sys_txt}\n", encoding="utf-8")

            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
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
            train_rows = [
                json.loads(line)
                for line in (dataset_dir / "sft" / "train.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(train_rows), 1)
            self.assertEqual(train_rows[0]["ticket_id"], 2001)
            manifest = json.loads((dataset_dir / "sft" / "export_manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest.get("only_assistant"))
            self.assertEqual(manifest["skipped"].get("gold_from_customer"), 1)

    def test_only_assistant_false_includes_customer_gold(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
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
            (root / "agent_ids.yaml").write_text("authors:\n  4175: Neil\n", encoding="utf-8")

            sys_txt = "test system prompt"
            for tid, created in ((2001, "2020-01-02T00:00:00Z"), (2002, "2020-01-03T00:00:00Z")):
                ticket = {
                    "ticket": {
                        "id": tid,
                        "created_at": created,
                        "requester_id": 999,
                        "subject": "s",
                        "description": "d",
                    },
                    "comments": [{"id": 1, "author_id": 999, "body": "c", "public": True}],
                }
                with (root / "tickets.ndjson").open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(ticket, ensure_ascii=False) + "\n")

            rows_chatml = [
                _chatml_line(
                    ticket_id=2001,
                    comment_idx=1,
                    answered=True,
                    question_quality="high",
                    system=sys_txt,
                    user="question",
                    assistant="agent fixes it",
                    gold_from_role="agent",
                ),
                {
                    "messages": [
                        {"role": "system", "content": sys_txt},
                        {"role": "user", "content": "question"},
                        {"role": "user", "content": "never mind, resolved"},
                    ],
                    "ticket_id": 2002,
                    "comment_idx": 2,
                    "answered": True,
                    "suppressed": False,
                    "gold_from_role": "customer",
                    "question_quality": "high",
                    "question_quality_confidence": "high",
                },
            ]
            with (dataset_dir / "chatml.jsonl").open("w", encoding="utf-8") as fh:
                for row in rows_chatml:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")

            sft_cfg = root / "sft_export.yaml"
            sft_cfg.write_text(f"schema_version: 1\nsystem_prompt: {sys_txt}\n", encoding="utf-8")

            rc = run_export_sft(
                dataset_dir=dataset_dir,
                sft_config_path=sft_cfg,
                trainable_only=True,
                only_assistant=False,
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
            self.assertFalse(manifest.get("only_assistant"))
            self.assertEqual(manifest["skipped"].get("gold_from_customer"), 0)


if __name__ == "__main__":
    unittest.main()
