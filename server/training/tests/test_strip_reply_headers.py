"""Reply-header strip: regression cases with inline test data.

Tests use inline ticket data instead of relying on the tickets.ndjson fixture file,
which may change over time.
"""

from __future__ import annotations

import unittest

from training.zendesk.body_strip import load_body_strip_config, strip_one_text
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"

# Inline ticket data for reply header tests
# Each ticket contains specific patterns that should be stripped while keeping other content

_TICKET_107753 = {
    "ticket": {
        "id": 107753,
        "description": (
            "Hi Neil;\n\n"
            "thanks for developing it, extremely useful. I'm having an issue though: "
            "I cannot use the per app volume control, the app says i need to update the drivers "
            "but I have, they are the latest. I used to have the previous app and a previous version "
            "installed, which I did not uninstall... might that be the reason, what would yoiu advise?\n\n"
            "On a Mac, latest sonoma build.\n\n"
            "Thanks again,\n"
            "Leo\n\n"
            "On Wed, Mar 13, 2024 at 10:30 AM Neil Daniels <neil@shinywhitebox.com> wrote:\n\n"
            "> Hi Leo,\n"
            ">\n"
            "> Thanks for reaching out. Can you try uninstalling and reinstalling?\n"
            ">\n"
            "> Best,\n"
            "> Neil"
        ),
    },
    "comments": [],
}

_TICKET_108217 = {
    "ticket": {
        "id": 108217,
        "description": (
            "Hello I am having trouble cancelling my trial.\n"
            "On my account, under subscription, reads the following: "
            "To modify payment details, or cancel your subscription, click the management button on the relevant row.\n\n"
            'However, there is no "management button" to click on.\n\n'
            "Please advise.\n\n"
            "(If you are able to cancel my trial subscription on the back end, please feel free to do so.)\n\n"
            "Thanks in advance.\n\n"
            "Simon\n\n"
            "On Sun, Sep 1, 2024 at 2:15 PM Support Team <support@shinywhitebox.com> wrote:\n\n"
            "> Hi Simon,\n"
            ">\n"
            "> I can help with that. Let me look into your account.\n"
            ">\n"
            "> Best,\n"
            "> Support Team"
        ),
    },
    "comments": [],
}

_TICKET_61271 = {
    "ticket": {
        "id": 61271,
        "description": (
            "Hello,\n\n"
            "I downloaded the trial version of iShowU Instant to test out your application. "
            "When I ran the program I had it install the new SWB Audio driver. Unfortunately when "
            "I installed iSHowU Instant with the new SWB Audio driver my Eleven Rack - Editor "
            "application stopped working.\n\n"
            "Hal Jones\n"
            "hejones@gmail.com"
        ),
    },
    "comments": [
        {
            "id": 1031503667051,
            "type": "Comment",
            "author_id": 4175,
            "body": (
                "Hi Hal,\n\n"
                "I'm guessing it's an Elven rack issue; maybe its loading all visible drivers and trying to "
                "call something on the SWB Audio Capture driver that I didn't support/forgot to write/or "
                "simply don't know about.\n\n"
                "On the loopback were you suggesting I try the Loopback application?\n\n"
                "Or were you suggesting trying to implement a Midi virtual loopback thru a bus?\n\n"
                "On May 1, 2020 at 11:13 PM, Hal Jones <hejones@gmail.com> wrote:\n\n"
                "> Hi Neil,\n"
                ">\n"
                "> I did a quick test. I uninstalled iShowU Instant but left SWB Audio driver installed.\n"
                ">\n"
                "> Hal"
            ),
            "public": True,
            "created_at": "2020-05-01T23:13:37Z",
            "attachments": [],
        }
    ],
}

_TICKET_108862 = {
    "ticket": {
        "id": 108862,
        "description": (
            "Hi\n\n\n"
            "Recently got a new computer.  Deactivated on my old computer and this still will\n"
            "not let me activate and gives me an error.\n\n\n"
            "Please help!\n\n\n"
            "TG\n\n"
            "On The PathProductions\n"
            "onthepathpro@gmail.com\n"
            "(310)963-9085\n\n"
            "> On Mar 26, 2025 at 10:30 AM, Paddle Support <support@paddle.com> wrote:\n"
            ">\n"
            "> Hi,\n"
            ">\n"
            "> Paddle.com abides by the refund policies of its vendors.\n"
            ">\n"
            "> Please keep us in the loop regarding this request.\n"
            ">\n"
            "> Best regards,\n"
            "> Paddle Support"
        ),
    },
    "comments": [],
}


class StripReplyHeadersInlineTests(unittest.TestCase):
    """Reply-header strip tests with inline ticket data."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_CONFIG)
        cls.tickets = {
            107753: _TICKET_107753,
            108217: _TICKET_108217,
            61271: _TICKET_61271,
            108862: _TICKET_108862,
        }

    def test_107753_keeps_on_a_mac_strips_gmail_thread(self) -> None:
        """Keep 'On a Mac' but strip Gmail reply header."""
        o = self.tickets[107753]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On a Mac", out)
        self.assertNotIn("On Wed, Mar 13, 2024", out)
        self.assertNotIn("Neil Daniels", out)

    def test_108217_keeps_on_my_account_strips_support_thread(self) -> None:
        """Keep 'On my account' but strip support thread reply header."""
        o = self.tickets[108217]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On my account", out)
        self.assertNotIn("On Sun, Sep 1, 2024", out)
        self.assertNotIn("Support Team", out)

    def test_61271_comment_keeps_loopback_question_strips_quoted_on_wrote(self) -> None:
        """Keep 'On the loopback' but strip quoted 'On ... wrote' reply header."""
        o = self.tickets[61271]
        found = False
        for c in o.get("comments") or []:
            body = c.get("body")
            if not isinstance(body, str) or "On the loopback" not in body:
                continue
            found = True
            out = strip_one_text(body, self.cfg)
            self.assertIn("On the loopback", out)
            self.assertNotIn("> On May 1, 2020", out)
            self.assertNotIn("Hal Jones", out)
            break
        self.assertTrue(found, "expected a comment with On the loopback")

    def test_108862_keeps_signature_strips_paddle_quoted_header(self) -> None:
        """Keep 'On The PathProductions' but strip Paddle quoted header."""
        o = self.tickets[108862]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On The PathProductions", out)
        self.assertNotIn("> On Mar 26, 2025", out)
        self.assertNotIn("Paddle Support", out)


if __name__ == "__main__":
    unittest.main()
