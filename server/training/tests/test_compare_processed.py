"""Tests for compare-processed metrics and report output."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.compare_processed import (
    _compute_metrics,
    _load_answers_by_ticket,
    run_compare_processed,
)

# server/ — configs resolved via --base-dir in token breakdown tests
_SERVER_ROOT = Path(__file__).resolve().parents[2]


def _write_answers(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


class CompareProcessedTests(unittest.TestCase):
    def test_compute_metrics_overlap_and_flips(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            left = base / "left.jsonl"
            right = base / "right.jsonl"
            _write_answers(
                left,
                [
                    {"ticket_id": 1, "answered": False, "comment_idx": 1},
                    {"ticket_id": 2, "answered": True, "comment_idx": 2},
                    {"ticket_id": 3, "answered": True, "comment_idx": 5},
                    {"ticket_id": 4, "answered": False, "comment_idx": 1},
                ],
            )
            _write_answers(
                right,
                [
                    {"ticket_id": 1, "answered": True, "comment_idx": 1},
                    {"ticket_id": 2, "answered": True, "comment_idx": 3},
                    {"ticket_id": 3, "answered": False, "comment_idx": 5},
                    {"ticket_id": 5, "answered": True, "comment_idx": 1},
                ],
            )

            lm = _load_answers_by_ticket(left)
            rm = _load_answers_by_ticket(right)
            m = _compute_metrics(lm, rm)

            self.assertEqual(m["coverage"]["left_total"], 4)
            self.assertEqual(m["coverage"]["right_total"], 4)
            self.assertEqual(m["coverage"]["shared"], 3)
            self.assertEqual(m["coverage"]["left_only"], 1)
            self.assertEqual(m["coverage"]["right_only"], 1)

            self.assertEqual(m["answered"]["ff"], 0)
            self.assertEqual(m["answered"]["ft"], 1)  # ticket 1
            self.assertEqual(m["answered"]["tf"], 1)  # ticket 3
            self.assertEqual(m["answered"]["tt"], 1)  # ticket 2
            self.assertEqual(m["answered"]["agreement_count"], 1)
            self.assertEqual(m["answered"]["disagreement_count"], 2)

            self.assertEqual(m["comment_idx"]["agreement_count"], 2)  # tickets 1,3
            self.assertEqual(m["comment_idx"]["disagreement_count"], 1)  # ticket 2
            self.assertEqual(m["comment_idx"]["both_answered_count"], 1)  # ticket 2 only
            self.assertEqual(m["comment_idx"]["agreement_when_both_answered_count"], 0)

            changed_ids = [r["ticket_id"] for r in m["changed_rows"]]
            self.assertEqual(changed_ids, [1, 2, 3])

    def test_run_compare_processed_writes_html(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            left_dir = base / "left-set"
            right_dir = base / "right-set"
            left_dir.mkdir()
            right_dir.mkdir()
            _write_answers(
                left_dir / "stage_2_audit.jsonl",
                [
                    {"ticket_id": 100, "answered": True, "comment_idx": 1},
                    {"ticket_id": 101, "answered": False, "comment_idx": 1},
                ],
            )
            _write_answers(
                right_dir / "stage_2_audit.jsonl",
                [
                    {"ticket_id": 100, "answered": True, "comment_idx": 1},
                    {"ticket_id": 101, "answered": True, "comment_idx": 1},
                ],
            )

            out = base / "report.html"
            rc = run_compare_processed(
                left_dir=left_dir,
                right_dir=right_dir,
                left_label="left",
                right_label="right",
                out_path=out,
            )
            self.assertEqual(rc, 0)
            self.assertTrue(out.is_file())
            body = out.read_text(encoding="utf-8")
            self.assertIn("Stage 4 compare-processed report", body)
            self.assertIn("left vs right", body)
            self.assertIn("ticket_id", body)

    def test_token_breakdown_section_when_configured(self) -> None:
        """Token section lists Approach A/B counts vs thresholds when export inputs resolve."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tickets_path = root / "tickets.ndjson"
            authors_path = root / "agents.yaml"
            authors_path.write_text(
                "schema_version: 1\nauthors:\n  9001: \"Test Agent\"\n",
                encoding="utf-8",
            )
            ticket_obj = {
                "ticket": {
                    "id": 4242,
                    "requester_id": 100,
                    "subject": "Subject",
                    "description": "",
                    "created_at": "2024-06-01T12:00:00Z",
                },
                "comments": [
                    {"id": 1, "author_id": 100, "body": "Customer question", "public": True},
                    {
                        "id": 2,
                        "author_id": 9001,
                        "body": "Agent reply for training target.",
                        "public": True,
                    },
                ],
            }
            tickets_path.write_text(json.dumps(ticket_obj) + "\n", encoding="utf-8")

            def _write_dataset(name: str) -> Path:
                d = root / name
                d.mkdir()
                (d / "select_answer_system.txt").write_text("sys", encoding="utf-8")
                (d / "select_answer_user.txt").write_text("user", encoding="utf-8")
                cfg = f"""schema_version: 2
approach: multi-turn
experiment: {name}
provider: openai_compat
generation:
  temperature: 0.1
  max_tokens: 100
system_prompt_file: select_answer_system.txt
user_prompt_file: select_answer_user.txt
training_system_prompt_file: select_answer_system.txt
input: {tickets_path}
agent_ids_config: {authors_path}
"""
                (d / "configuration.yaml").write_text(cfg, encoding="utf-8")
                row = {
                    "ticket_id": 4242,
                    "answered": True,
                    "comment_idx": 1,
                    "ticket_summary": "summary",
                    "source": "llm",
                }
                _write_answers(d / "stage_2_audit.jsonl", [row])
                sg = {
                    "messages": [
                        {"role": "system", "content": "You are helpful."},
                        {"role": "user", "content": "Customer question"},
                        {"role": "assistant", "content": "Agent reply for training target."},
                    ],
                    "ticket_id": 4242,
                    "comment_idx": 1,
                    "answered": True,
                    "suppressed": False,
                    "gold_from_role": "agent",
                    "question_quality": "high",
                    "question_quality_confidence": "high",
                }
                (d / "sharegpt.jsonl").write_text(json.dumps(sg, ensure_ascii=False) + "\n", encoding="utf-8")
                return d

            left_dir = _write_dataset("left-exp")
            right_dir = _write_dataset("right-exp")
            out = root / "out.html"
            rc = run_compare_processed(
                left_dir=left_dir,
                right_dir=right_dir,
                left_label="L",
                right_label="R",
                out_path=out,
                base_dir=_SERVER_ROOT,
            )
            self.assertEqual(rc, 0)
            body = out.read_text(encoding="utf-8")
            self.assertIn("Proposed SFT tokens (estimate)", body)
            self.assertIn("Ingest (HF messages)", body)
            self.assertIn("&gt; 1024", body)
            self.assertIn("Rows counted: 1", body)

    def test_no_token_breakdown_flag_omits_section(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            left_dir = root / "a"
            right_dir = root / "b"
            left_dir.mkdir()
            right_dir.mkdir()
            _write_answers(
                left_dir / "stage_2_audit.jsonl",
                [{"ticket_id": 1, "answered": True, "comment_idx": 0}],
            )
            _write_answers(
                right_dir / "stage_2_audit.jsonl",
                [{"ticket_id": 1, "answered": True, "comment_idx": 0}],
            )
            out = root / "x.html"
            rc = run_compare_processed(
                left_dir=left_dir,
                right_dir=right_dir,
                left_label=None,
                right_label=None,
                out_path=out,
                no_token_breakdown=True,
            )
            self.assertEqual(rc, 0)
            body = out.read_text(encoding="utf-8")
            self.assertNotIn("Proposed SFT tokens (estimate)", body)


if __name__ == "__main__":
    unittest.main()
