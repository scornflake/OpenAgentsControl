from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from training.data.visualize_experiment import run_visualize_experiment
from training.zendesk.fields_config import FieldsConfig, project_record


class TestNoTagsPolicyStage2(unittest.TestCase):
    def test_project_record_forces_ticket_tags_empty(self) -> None:
        cfg = FieldsConfig(
            schema_version=1,
            root_include=("fetched_at", "source"),
            ticket_include=("id", "subject", "tags"),
            ticket_required=("id", "subject"),
            ticket_via_paths=None,
            comment_include=("id", "created_at", "body"),
            comment_required=("id", "created_at"),
        )
        rec = {
            "fetched_at": "2026-01-01T00:00:00Z",
            "source": "zendesk",
            "ticket": {
                "id": 42,
                "subject": "Help",
                "tags": ["satisfaction-survey-sent", "vip"],
            },
            "comments": [{"id": 1, "created_at": "2026-01-01T00:00:01Z", "body": "hello"}],
        }

        out = project_record(rec, cfg)
        self.assertIn("tags", out["ticket"])
        self.assertEqual(out["ticket"]["tags"], [])


class TestNoTagsPolicyStage4Ui(unittest.TestCase):
    def test_visualize_report_does_not_render_tags(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dataset_dir = root / "dataset"
            dataset_dir.mkdir(parents=True, exist_ok=True)

            ndjson = root / "tickets.ndjson"
            rec = {
                "fetched_at": "2026-01-01T00:00:00Z",
                "source": "zendesk",
                "ticket": {
                    "id": 123,
                    "url": "https://example.zendesk.com/api/v2/tickets/123.json",
                    "created_at": "2026-01-01T00:00:00Z",
                    "updated_at": "2026-01-01T00:00:00Z",
                    "subject": "Subject",
                    "description": "Customer text",
                    "requester_id": 7,
                    "status": "open",
                    "tags": ["should-never-show"],
                },
                "comments": [
                    {"id": 11, "author_id": 999, "public": True, "body": "Agent reply", "created_at": "2026-01-01T00:01:00Z"}
                ],
            }
            ndjson.write_text(json.dumps(rec) + "\n", encoding="utf-8")

            authors = root / "authors.yaml"
            authors.write_text("authors:\n  999: Agent\n", encoding="utf-8")

            (dataset_dir / "configuration.yaml").write_text(
                "\n".join(
                    [
                        "schema_version: 2",
                        "approach: multi-turn",
                        "experiment: dataset",
                        "provider: openai_compat",
                        "generation:",
                        "  temperature: 0.1",
                        "system_prompt_file: select_answer_system.txt",
                        "user_prompt_file: select_answer_user.txt",
                        f"input: {ndjson}",
                        f"agent_ids_config: {authors}",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (dataset_dir / "stage_2_audit.jsonl").write_text(
                json.dumps(
                    {
                        "ticket_id": 123,
                        "comment_id": 11,
                        "comment_idx": 0,
                        "answered": True,
                        "llm_response": "{}",
                        "confidence": "high",
                        "source": "llm",
                        "model": "test",
                        "reasoning": "ok",
                        "ticket_summary": "summary",
                        "comments_summary": "comments",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (dataset_dir / "select_answer_system.txt").write_text("s", encoding="utf-8")
            (dataset_dir / "select_answer_user.txt").write_text("u", encoding="utf-8")

            out = dataset_dir / "report.html"
            rc = run_visualize_experiment(
                dataset_dir=dataset_dir,
                out_path=out,
                tickets_path=None,
            )
            self.assertEqual(rc, 0)
            html_text = out.read_text(encoding="utf-8")
            self.assertNotIn("should-never-show", html_text)
            self.assertNotIn("Tags:", html_text)


class TestNoTagsPolicyStage9Ui(unittest.TestCase):
    def test_chat_template_has_no_tags_input(self) -> None:
        tpl = (
            Path(__file__).resolve().parents[1]
            / "train"
            / "templates"
            / "chat_web.html"
        )
        text = tpl.read_text(encoding="utf-8")
        self.assertNotIn('id="tags"', text)
        self.assertNotIn("Tags (comma-separated)", text)


if __name__ == "__main__":
    unittest.main()

