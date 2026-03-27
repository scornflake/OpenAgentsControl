from __future__ import annotations

import unittest

from training.prompts.ticket_user_prompt import build_messages_from_generic_row


class TestGenericSftPrompting(unittest.TestCase):
    def test_build_messages_from_generic_row_approach_a(self) -> None:
        row = {
            "system_prompt": "System prompt",
            "ticket": {
                "subject": "Subject line",
                "tags": ["foo", "bar"],
                "description": "Initial description",
            },
            "prior_comments": [
                {"role": "Customer", "public": True, "body": "Customer says hi"},
                {"role": "Agent", "public": True, "body": "Agent asks a follow up"},
            ],
            "ticket_summary": "Unused for A",
            "assistant_target": "Final answer",
        }
        msgs = build_messages_from_generic_row(row, approach="A")
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[1]["role"], "user")
        self.assertIn("Tags: (none)", msgs[1]["content"])
        self.assertNotIn("foo, bar", msgs[1]["content"])
        self.assertIn("Thread so far:", msgs[1]["content"])
        self.assertIn("[Customer, public] Customer says hi", msgs[1]["content"])
        self.assertEqual(msgs[2]["content"], "Final answer")

    def test_build_messages_from_generic_row_approach_b(self) -> None:
        row = {
            "system_prompt": "System prompt",
            "ticket": {
                "subject": "Subject line",
                "tags": ["foo", "bar"],
                "description": "Initial description",
            },
            "prior_comments": [],
            "ticket_summary": "The customer cannot activate a license after reinstalling.",
            "assistant_target": "Final answer",
        }
        msgs = build_messages_from_generic_row(row, approach="B")
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("Tags: (none)", msgs[1]["content"])
        self.assertNotIn("foo, bar", msgs[1]["content"])
        self.assertIn("Problem summary:", msgs[1]["content"])
        self.assertIn("cannot activate a license", msgs[1]["content"])
        self.assertEqual(msgs[2]["content"], "Final answer")

    def test_build_messages_from_generic_row_invalid_missing_fields(self) -> None:
        with self.assertRaises(ValueError):
            build_messages_from_generic_row({"ticket": {}}, approach="A")


if __name__ == "__main__":
    unittest.main()
