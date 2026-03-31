from __future__ import annotations

import unittest

from training.prompts.ticket_user_prompt import (
    build_messages_from_generic_row,
    messages_for_inference,
    messages_for_sft_row,
    ticket_prompt_text_from_messages,
)


class TestGenericSftPrompting(unittest.TestCase):
    def test_messages_for_sft_row_prefers_embedded(self) -> None:
        embedded = [
            {"role": "system", "content": "S"},
            {"role": "user", "content": "U"},
            {"role": "assistant", "content": "A"},
        ]
        row: dict = {
            "messages": embedded,
            "system_prompt": "ignored",
            "ticket": {},
        }
        got = messages_for_sft_row(row, approach="multi-turn")
        self.assertIs(got, embedded)

    def test_build_messages_invalid_approach(self) -> None:
        with self.assertRaises(ValueError):
            build_messages_from_generic_row({"ticket": {}}, approach="legacy-A")

    def test_build_messages_from_generic_row_approach_c(self) -> None:
        row = {
            "system_prompt": "System prompt",
            "ticket": {
                "subject": "Subject line",
                "tags": [],
                "description": "Hi",
            },
            "prior_comments": [
                {"role": "Agent", "public": True, "body": "Hello back"},
            ],
            "ticket_summary": "unused",
            "assistant_target": "Gold reply",
        }
        msgs = build_messages_from_generic_row(row, approach="C")
        self.assertEqual(len(msgs), 4)
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[1]["role"], "user")
        self.assertIn("Subject: Subject line", msgs[1]["content"])
        self.assertIn("Initial message:", msgs[1]["content"])
        self.assertIn("Hi", msgs[1]["content"])
        self.assertEqual(msgs[2]["role"], "assistant")
        self.assertEqual(msgs[2]["content"], "Hello back")
        self.assertEqual(msgs[3]["role"], "assistant")
        self.assertEqual(msgs[3]["content"], "Gold reply")

    def test_multi_turn_alias_matches_c(self) -> None:
        row = {
            "system_prompt": "System prompt",
            "ticket": {"subject": "S", "tags": [], "description": ""},
            "prior_comments": [],
            "ticket_summary": "",
            "assistant_target": "x",
        }
        a = build_messages_from_generic_row(row, approach="multi-turn")
        b = build_messages_from_generic_row(row, approach="C")
        self.assertEqual(a, b)

    def test_build_messages_from_generic_row_approach_d(self) -> None:
        row = {
            "system_prompt": "System prompt",
            "ticket": {"subject": "S", "tags": [], "description": ""},
            "prior_comments": [],
            "ticket_summary": "Summary text here.",
            "assistant_target": "Final",
        }
        msgs = build_messages_from_generic_row(row, approach="D")
        self.assertEqual(len(msgs), 4)
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[1]["role"], "user")
        self.assertIn("Subject: S", msgs[1]["content"])
        self.assertEqual(msgs[2]["role"], "user")
        self.assertIn("Problem summary:", msgs[2]["content"])
        self.assertIn("Summary text here.", msgs[2]["content"])
        self.assertEqual(msgs[3]["content"], "Final")

    def test_ticket_prompt_text_from_messages_multiturn(self) -> None:
        row = {
            "system_prompt": "S",
            "ticket": {"subject": "Subj", "tags": [], "description": ""},
            "prior_comments": [{"role": "Customer", "public": True, "body": "Hi"}],
            "ticket_summary": "",
            "assistant_target": "Gold",
        }
        msgs = build_messages_from_generic_row(row, approach="C")
        tp = ticket_prompt_text_from_messages(msgs)
        self.assertIn("Subject: Subj", tp)
        self.assertIn("Hi", tp)
        self.assertNotIn("[Customer, public]", tp)

    def test_messages_for_inference_drops_gold(self) -> None:
        m = messages_for_inference(
            approach="summarize",
            system_text="Sys",
            ticket={"subject": "x", "tags": [], "description": ""},
            ticket_summary="sum",
        )
        self.assertTrue(all(x.get("role") != "assistant" for x in m))

    def test_messages_for_inference_approach_c_opening_only(self) -> None:
        """Mirrors stage 9 web customer_message path: description + empty prior_comments."""
        m = messages_for_inference(
            approach="multi-turn",
            system_text="Sys",
            ticket={"subject": "Subj", "tags": [], "description": "Opening only."},
            prior_comments=[],
        )
        user_msgs = [x for x in m if x.get("role") == "user"]
        self.assertEqual(len(user_msgs), 1)
        self.assertIn("Initial message:", user_msgs[0]["content"])
        self.assertIn("Opening only.", user_msgs[0]["content"])


if __name__ == "__main__":
    unittest.main()
