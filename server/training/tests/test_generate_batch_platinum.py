"""Tests for platinum gold override in batch generation output."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from training.platinum_store import PlatinumRow
from training.train.generate_batch import run_generate_batch


class TestGenerateBatchPlatinum(unittest.TestCase):
    @patch("openai.OpenAI")
    def test_platinum_overrides_gold_and_sets_gold_source(self, mock_openai: MagicMock) -> None:
        client = MagicMock()
        mock_openai.return_value = client
        resp = MagicMock()
        resp.choices = [MagicMock()]
        resp.choices[0].message.content = "model reply"
        client.chat.completions.create.return_value = resp

        example = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "u"},
                {"role": "assistant", "content": "sft gold target"},
            ],
            "ticket_id": 42,
            "comment_idx": 1,
            "ticket_prompt": "u",
        }
        with tempfile.TemporaryDirectory() as td:
            test_path = Path(td) / "t.jsonl"
            test_path.write_text(json.dumps(example) + "\n", encoding="utf-8")
            out = Path(td) / "out"
            platinum = {
                42: PlatinumRow(
                    ticket_id=42,
                    ideal_response="  platinum ideal  ",
                    rubric_points=(),
                    updated_at="2024-01-01T00:00:00Z",
                    source="manual",
                )
            }
            run_generate_batch(
                test_path=test_path,
                output_dir=out,
                base_url="http://localhost",
                api_key="sk-test",
                model="m",
                max_tokens=64,
                temperature=0.0,
                dataset_name="ds",
                evaluation_id="e1",
                progress_every=0,
                parallel=1,
                platinum_by_ticket=platinum,
            )
            out_json = out / "m.json"
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(len(data), 1)
            row = data[0]
            self.assertEqual(row["gold"], "platinum ideal")
            self.assertEqual(row["gold_source"], "platinum")
            self.assertEqual(row["generated"], "model reply")
            mock_openai.return_value.chat.completions.create.assert_called()
            kwargs = mock_openai.return_value.chat.completions.create.call_args.kwargs
            self.assertEqual(kwargs.get("extra_body"), {"enable_thinking": False})

    @patch("openai.OpenAI")
    def test_without_platinum_uses_sft_gold(self, mock_openai: MagicMock) -> None:
        client = MagicMock()
        mock_openai.return_value = client
        resp = MagicMock()
        resp.choices = [MagicMock()]
        resp.choices[0].message.content = "x"
        client.chat.completions.create.return_value = resp

        example = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "u"},
                {"role": "assistant", "content": "sft only"},
            ],
            "ticket_id": 99,
        }
        with tempfile.TemporaryDirectory() as td:
            test_path = Path(td) / "t.jsonl"
            test_path.write_text(json.dumps(example) + "\n", encoding="utf-8")
            out = Path(td) / "out"
            run_generate_batch(
                test_path=test_path,
                output_dir=out,
                base_url="http://localhost",
                api_key="sk-test",
                model="m",
                max_tokens=64,
                temperature=0.0,
                dataset_name="ds",
                evaluation_id="e1",
                progress_every=0,
                parallel=1,
                platinum_by_ticket=None,
            )
            data = json.loads((out / "m.json").read_text(encoding="utf-8"))
            self.assertEqual(data[0]["gold"], "sft only")
            self.assertEqual(data[0]["gold_source"], "sft")
            kwargs = mock_openai.return_value.chat.completions.create.call_args.kwargs
            self.assertEqual(kwargs.get("extra_body"), {"enable_thinking": False})

    @patch("openai.OpenAI")
    def test_enable_thinking_true_flows_to_request_body(self, mock_openai: MagicMock) -> None:
        client = MagicMock()
        mock_openai.return_value = client
        resp = MagicMock()
        resp.choices = [MagicMock()]
        resp.choices[0].message.content = "x"
        client.chat.completions.create.return_value = resp

        example = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "u"},
                {"role": "assistant", "content": "sft only"},
            ],
            "ticket_id": 99,
        }
        with tempfile.TemporaryDirectory() as td:
            test_path = Path(td) / "t.jsonl"
            test_path.write_text(json.dumps(example) + "\n", encoding="utf-8")
            out = Path(td) / "out"
            run_generate_batch(
                test_path=test_path,
                output_dir=out,
                base_url="http://localhost",
                api_key="sk-test",
                model="m",
                max_tokens=64,
                temperature=0.0,
                dataset_name="ds",
                evaluation_id="e1",
                progress_every=0,
                parallel=1,
                platinum_by_ticket=None,
                enable_thinking=True,
            )
            kwargs = mock_openai.return_value.chat.completions.create.call_args.kwargs
            self.assertEqual(kwargs.get("extra_body"), {"enable_thinking": True})

    @patch("openai.OpenAI")
    def test_platinum_excluded_skips_row(self, mock_openai: MagicMock) -> None:
        client = MagicMock()
        mock_openai.return_value = client
        resp = MagicMock()
        resp.choices = [MagicMock()]
        resp.choices[0].message.content = "model reply"
        client.chat.completions.create.return_value = resp

        ex1 = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "u"},
                {"role": "assistant", "content": "skip me"},
            ],
            "ticket_id": 1,
        }
        ex2 = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": "u2"},
                {"role": "assistant", "content": "keep"},
            ],
            "ticket_id": 2,
        }
        with tempfile.TemporaryDirectory() as td:
            test_path = Path(td) / "t.jsonl"
            test_path.write_text(json.dumps(ex1) + "\n" + json.dumps(ex2) + "\n", encoding="utf-8")
            out = Path(td) / "out"
            platinum = {
                1: PlatinumRow(
                    ticket_id=1,
                    ideal_response="",
                    rubric_points=(),
                    updated_at="2024-01-01T00:00:00Z",
                    source="manual",
                    excluded=True,
                )
            }
            run_generate_batch(
                test_path=test_path,
                output_dir=out,
                base_url="http://localhost",
                api_key="sk-test",
                model="m",
                max_tokens=64,
                temperature=0.0,
                dataset_name="ds",
                evaluation_id="e1",
                progress_every=0,
                parallel=1,
                platinum_by_ticket=platinum,
            )
            data = json.loads((out / "m.json").read_text(encoding="utf-8"))
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["ticket_id"], 2)
            self.assertEqual(data[0]["gold"], "keep")
            mock_openai.return_value.chat.completions.create.assert_called_once()


if __name__ == "__main__":
    unittest.main()
