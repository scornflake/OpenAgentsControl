"""Tests for filter-oversized-processed."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.filter_oversized_processed import run_filter_oversized_processed


def _minimal_ticket(tid: int, desc: str) -> dict:
    return {
        "fetched_at": "2020-01-01T00:00:00+00:00",
        "source": "zendesk",
        "ticket": {
            "id": tid,
            "subject": "s",
            "description": desc,
        },
        "comments": [],
    }


class FilterOversizedTests(unittest.TestCase):
    def test_drops_oversized_and_trims_answers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            ds = base / "exp"
            ds.mkdir()
            # o200k_base: ~25 tokens per 200 "x" — use low ceiling to keep test fast
            huge = "x" * 200
            line_ok = json.dumps(_minimal_ticket(1, "hi"))
            line_bad = json.dumps(_minimal_ticket(2, huge))
            nd = base / "tickets.ndjson"
            nd.write_text(line_ok + "\n" + line_bad + "\n", encoding="utf-8")

            (ds / "configuration.yaml").write_text(
                "\n".join(
                    [
                        "schema_version: 2",
                        "approach: multi-turn",
                        "experiment: e",
                        "provider: openai_compat",
                        "generation: {temperature: 0.1, max_tokens: 100}",
                        "system_prompt_file: select_answer_system.txt",
                        "user_prompt_file: select_answer_user.txt",
                        f"input: {nd.as_posix()}",
                        "agent_ids_config: config/zendesk_author_ids.yaml",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (ds / "select_answer_system.txt").write_text("s", encoding="utf-8")
            (ds / "select_answer_user.txt").write_text("u", encoding="utf-8")

            answers = ds / "stage_2_audit.jsonl"
            answers.write_text(
                json.dumps({"ticket_id": 1, "comment_idx": 0, "answered": True}) + "\n"
                + json.dumps({"ticket_id": 2, "comment_idx": 0, "answered": True}) + "\n",
                encoding="utf-8",
            )
            sg = ds / "sharegpt.jsonl"
            sg.write_text(
                json.dumps({"ticket_id": 1, "conversations": []}, ensure_ascii=False) + "\n"
                + json.dumps({"ticket_id": 2, "conversations": []}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

            rc = run_filter_oversized_processed(
                dataset_dir=ds,
                base_dir=base,
                tickets_path=None,
                max_field_tokens=10,
                dry_run=False,
                no_backup=True,
            )
            self.assertEqual(rc, 0)

            kept = nd.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(kept), 1)
            self.assertIn('"id": 1', kept[0])

            rows = [
                json.loads(l)
                for l in answers.read_text(encoding="utf-8").splitlines()
                if l.strip()
            ]
            self.assertEqual([r["ticket_id"] for r in rows], [1])

            sg_lines = [json.loads(l) for l in sg.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual([r["ticket_id"] for r in sg_lines], [1])


if __name__ == "__main__":
    unittest.main()
