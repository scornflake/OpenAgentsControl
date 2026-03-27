"""Reply-header strip: regression cases from ``tests/assets/tickets.ndjson``."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from training.zendesk.body_strip import load_body_strip_config, strip_one_text

_HERE = Path(__file__).resolve().parent
_ASSET = _HERE / "assets" / "tickets.ndjson"
_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"

_TARGET_IDS = frozenset({107753, 108217, 61271, 108862})


def _load_tickets_by_id() -> dict[int, dict]:
    out: dict[int, dict] = {}
    with _ASSET.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            obj = json.loads(line)
            tid = obj.get("ticket", {}).get("id")
            if isinstance(tid, int) and tid in _TARGET_IDS:
                out[tid] = obj
    return out


class StripReplyHeadersFromAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_CONFIG)
        cls.tickets = _load_tickets_by_id()
        missing = _TARGET_IDS - cls.tickets.keys()
        if missing:
            raise AssertionError(f"missing tickets in {_ASSET}: {sorted(missing)}")

    def test_107753_keeps_on_a_mac_strips_gmail_thread(self) -> None:
        o = self.tickets[107753]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On a Mac", out)
        self.assertNotIn("On Wed, Mar 13, 2024", out)

    def test_108217_keeps_on_my_account_strips_support_thread(self) -> None:
        o = self.tickets[108217]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On my account", out)
        self.assertNotIn("On Sun, Sep 1, 2024", out)

    def test_61271_comment_keeps_loopback_question_strips_quoted_on_wrote(self) -> None:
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
            break
        self.assertTrue(found, "expected a comment with On the loopback")

    def test_108862_keeps_signature_strips_paddle_quoted_header(self) -> None:
        o = self.tickets[108862]
        desc = o["ticket"]["description"]
        out = strip_one_text(desc, self.cfg)
        self.assertIn("On The PathProductions", out)
        self.assertNotIn("> On Mar 26, 2025", out)


if __name__ == "__main__":
    unittest.main()
