"""Tests for strip-dropped-answers (audit JSONL synced to tickets NDJSON)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.strip_dropped_answers import run_strip_dropped_answers


def _write_cfg(root: Path, ndjson_rel: str) -> Path:
    ds = root / "exp"
    ds.mkdir(parents=True)
    (ds / "configuration.yaml").write_text(
        "\n".join(
            [
                "schema_version: 2",
                "approach: multi-turn",
                "experiment: t",
                "provider: openai_compat",
                "generation: {}",
                "system_prompt_file: select_answer_system.txt",
                "user_prompt_file: select_answer_user.txt",
                f"input: {ndjson_rel}",
                "agent_ids_config: agent_ids.yaml",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (ds / "select_answer_system.txt").write_text("s", encoding="utf-8")
    (ds / "select_answer_user.txt").write_text("u", encoding="utf-8")
    (ds / "agent_ids.yaml").write_text("authors:\n  1: A\n", encoding="utf-8")
    return ds


class StripDroppedAnswersTests(unittest.TestCase):
    def test_drops_rows_not_in_ndjson(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tickets = root / "tickets.ndjson"
            tickets.write_text(
                json.dumps({"ticket": {"id": 10}, "comments": []}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            ds = _write_cfg(root, "tickets.ndjson")
            answers = ds / "stage_2_audit.jsonl"
            rows = [
                {"ticket_id": 10, "comment_idx": 0, "answered": True},
                {"ticket_id": 99, "comment_idx": 0, "answered": True},
            ]
            with answers.open("w", encoding="utf-8") as fh:
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            sg = ds / "sharegpt.jsonl"
            sg.write_text(
                json.dumps({"ticket_id": 10, "conversations": []}, ensure_ascii=False) + "\n"
                + json.dumps({"ticket_id": 99, "conversations": []}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

            rc = run_strip_dropped_answers(dataset_dir=ds, base_dir=root, dry_run=False, no_backup=True)
            self.assertEqual(rc, 0)
            lines = [ln for ln in answers.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["ticket_id"], 10)
            sg_lines = [json.loads(l) for l in sg.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(sg_lines), 1)
            self.assertEqual(sg_lines[0]["ticket_id"], 10)

    def test_dry_run_no_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tickets = root / "tickets.ndjson"
            tickets.write_text(
                json.dumps({"ticket": {"id": 1}, "comments": []}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            ds = _write_cfg(root, "tickets.ndjson")
            answers = ds / "stage_2_audit.jsonl"
            answers.write_text(
                json.dumps({"ticket_id": 2, "comment_idx": 0}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            sg = ds / "sharegpt.jsonl"
            sg.write_text(
                json.dumps({"ticket_id": 2, "conversations": []}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            before = answers.read_text()
            before_sg = sg.read_text()
            rc = run_strip_dropped_answers(dataset_dir=ds, base_dir=root, dry_run=True, no_backup=True)
            self.assertEqual(rc, 0)
            self.assertEqual(answers.read_text(), before)
            self.assertEqual(sg.read_text(), before_sg)


if __name__ == "__main__":
    unittest.main()
