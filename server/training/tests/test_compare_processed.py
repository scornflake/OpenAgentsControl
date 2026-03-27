"""Tests for compare-processed metrics and report output."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.compare_processed import _compute_metrics, _load_answers_by_ticket, run_compare_processed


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
                left_dir / "answers.jsonl",
                [
                    {"ticket_id": 100, "answered": True, "comment_idx": 1},
                    {"ticket_id": 101, "answered": False, "comment_idx": 1},
                ],
            )
            _write_answers(
                right_dir / "answers.jsonl",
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


if __name__ == "__main__":
    unittest.main()
