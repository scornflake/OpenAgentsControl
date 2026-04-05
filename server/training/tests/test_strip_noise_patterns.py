"""Unit tests for noise pattern stripping with inline test data.

Tests all 12 noise patterns identified in the noise analysis:
1. canned_cancel - "I can confirm the subscription is cancelled"
2. eol_boilerplate - "end-of-lifed early 2018"
3. swb_alert - Machine Info/System Software Overview dumps
4. stripe_notif - "weren't able to charge the credit card"
5. crash_trace - "Exception Trace:" / "Exception Body:"
6. paddle_bot - "Paddle Bot: Hi, I'm Kino"
7. paddle_order_fwd - "Your Paddle Order" with "License Key"
8. conv_id - "Conversation ID: [UUID] [UUID] 898c321"
9. paddle_forward - "Paddle acts as a reseller"
10. zendesk_merge - "was closed and merged into this request"
11. bing_translate - "TRANSLATE with"
12. paddle_footer - "This email is a service from Paddle"

These tests use inline data instead of relying on the tickets.ndjson fixture file,
which may change over time.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from training.zendesk.body_strip import load_body_strip_config, strip_one_text

_HERE = Path(__file__).resolve().parent
_BODY_STRIP_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"


class TestStripNoisePatterns(unittest.TestCase):
    """Test noise pattern stripping with inline test data."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)

    # ── 1. canned_cancel ──────────────────────────────────────────────

    def test_canned_cancel_simple(self) -> None:
        """Canned cancellation response should be stripped entirely."""
        text = "Hi.\n\nI can confirm the subscription is cancelled."
        result = strip_one_text(text, self.cfg)
        self.assertEqual(result, "")

    def test_canned_cancel_with_prefix(self) -> None:
        """Canned cancellation with prefix should keep prefix."""
        text = "Thanks for reaching out.\n\nHi.\n\nI can confirm the subscription is cancelled."
        result = strip_one_text(text, self.cfg)
        self.assertIn("Thanks for reaching out", result)
        self.assertNotIn("I can confirm", result)

    # ── 2. eol_boilerplate ────────────────────────────────────────────

    def test_eol_boilerplate_stripped(self) -> None:
        """End-of-life boilerplate should be stripped."""
        text = (
            "Hi!\n\n"
            "With the advent of Catalina, older 32bit apps are no longer supported.\n\n"
            "The older capture apps (iShowU, HD, HD Pro) were end-of-lifed early 2018... "
            "I had to make a decision to stop the development of those apps at some point, "
            "and early Feb 2018 was that date.\n\n"
            "let me know if you want more detail"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("end-of-lifed early 2018", result)
        self.assertIn("Catalina", result)

    # ── 3. swb_alert ──────────────────────────────────────────────────

    def test_swb_alert_stripped(self) -> None:
        """SWB Alert system dump should be stripped."""
        text = (
            "Subject: Support for iShowU Studio [SWB Alert]\n\n"
            "Error: Recording failed\n\n"
            "Machine Info\n"
            "====================================\n"
            "Software:\n\n"
            "    System Software Overview:\n\n"
            "      System Version: macOS 13.0\n"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("Machine Info", result)
        self.assertNotIn("System Software Overview", result)
        self.assertIn("Error: Recording failed", result)

    # ── 4. stripe_notif ───────────────────────────────────────────────

    def test_stripe_notif_stripped(self) -> None:
        """Stripe payment notification should be stripped."""
        text = (
            "Hi,\n\n"
            "I keep getting charged.\n\n"
            "We weren't able to charge the credit card you provided. "
            "Please update your billing information.\n\n"
            "Thanks"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("weren't able to charge", result)
        self.assertIn("I keep getting charged", result)

    def test_stripe_notif_variant_stripped(self) -> None:
        """Stripe payment notification variant should be stripped."""
        text = (
            "Hi,\n\n"
            "I keep getting charged.\n\n"
            "payment to shinywhitebox ltd was unsuccessful\n\n"
            "Thanks"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("payment to shinywhitebox ltd was unsuccessful", result)
        self.assertIn("I keep getting charged", result)

    # ── 5. crash_trace ────────────────────────────────────────────────

    def test_crash_trace_stripped(self) -> None:
        """Crash trace should be stripped."""
        text = (
            "Subject: iShowU HD Classic unable to record\n\n"
            "Application: iShowU HD Classic\n"
            "Version: 2280\n\n"
            "iShowU HD was unable to capture because of an error.\n\n"
            "Exception Trace:\n"
            "0   CoreFoundation                      0x9397025c __raiseError + 453\n"
            "1   libobjc.A.dylib                     0x7fff77a0c5a5 objc_exception_throw + 45\n"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("Exception Trace:", result)
        self.assertNotIn("CoreFoundation", result)
        self.assertIn("unable to capture", result)

    # ── 6. paddle_bot ─────────────────────────────────────────────────

    def test_paddle_bot_stripped(self) -> None:
        """Paddle Bot conversation should be stripped entirely."""
        text = (
            "Paddle Bot: Hi, I'm Kino, your virtual assistant.\n\n"
            "Buyer: I need help with my order\n\n"
            "Paddle Bot: I can help with that. What's your order number?\n\n"
            "Buyer: 12345"
        )
        result = strip_one_text(text, self.cfg)
        self.assertEqual(result, "")

    # ── 7. paddle_order_fwd ───────────────────────────────────────────

    def test_paddle_order_fwd_stripped(self) -> None:
        """Paddle order forwarding should be stripped."""
        text = (
            "Hi,\n\n"
            "I need help with my order.\n\n"
            "Your Paddle Order\n\n"
            "Order Number: 12345\n"
            "License Key: XXXX-XXXX-XXXX-XXXX\n\n"
            "Thanks"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("Your Paddle Order", result)
        self.assertNotIn("License Key", result)
        self.assertIn("I need help with my order", result)

    # ── 8. conv_id ────────────────────────────────────────────────────

    def test_conv_id_extracted(self) -> None:
        """Conversation ID should be extracted, keeping customer query."""
        text = (
            "Hi Support team,\n\n"
            "We have received a support request from one of your buyers, "
            "please can you assist them with query described below\n\n"
            "Buyer query:\n"
            "Sarah Robbins\n"
            "Yesterday 17:46\n\n"
            "Hi thank you, upon reentering i still get this issue?\n"
            "Thank you x\n\n"
            "--\n"
            "Buyer email: sezphoenix@gmail.com\n"
            "Order number: 840836\n"
            "Product name:iShowU Instant\n\n"
            "--\n"
            "John\n\n"
            "Conversation ID: 341d669f-3c4d-11ee-81ae-c803453737a8 "
            "341d669f-3c4d-11ee-81ae-c803453737a8 898c321"
        )
        result = strip_one_text(text, self.cfg)
        self.assertIn("Sarah Robbins", result)
        self.assertIn("Hi thank you", result)
        self.assertNotIn("Conversation ID:", result)
        self.assertNotIn("We have received a support request", result)
        self.assertNotIn("Buyer query:", result)

    # ── 9. paddle_forward ─────────────────────────────────────────────

    def test_paddle_forward_extracted(self) -> None:
        """Paddle forwarding should extract customer query."""
        text = (
            "Paddle acts as a reseller of this product so for this question, "
            "please allow me to refer you directly to them who is bcc'd here. "
            "I have forwarded your request to their support team.\n\n"
            "====================================\n\n"
            "Customer query:\n\n"
            "I need help with my license key\n\n"
            "====================================\n\n"
            "Paddle Support | London, UK | Paddle.net\n\n"
            "* * *\n\n"
            "Conversation ID: abc123 abc123 898c321"
        )
        result = strip_one_text(text, self.cfg)
        self.assertIn("I need help with my license key", result)
        self.assertNotIn("Paddle acts as a reseller", result)
        self.assertNotIn("Paddle Support", result)

    # ── 10. zendesk_merge ─────────────────────────────────────────────

    def test_zendesk_merge_extracted(self) -> None:
        """Zendesk merge should extract merged content."""
        text = (
            'Request #12345 "Refund request" was closed and merged into this request. '
            "Last comment in request #12345:\n\n"
            "Hi, I would like a refund for my purchase.\n\n"
            "Thanks"
        )
        result = strip_one_text(text, self.cfg)
        self.assertIn("I would like a refund", result)
        self.assertNotIn("was closed and merged", result)

    # ── 11. bing_translate ────────────────────────────────────────────

    def test_bing_translate_stripped(self) -> None:
        """Bing Translator widget should be stripped."""
        text = (
            "Subject: iShowU Studio 2 Crashing on Record\n\n"
            "Hi I bought IShow Studio 2 on Bundlehunt now no longer works\n\n"
            "TRANSLATE with ![]() x\n\n"
            "English\n\n"
            "Arabic Hebrew Polish\n"
            "Bulgarian Hindi Portuguese\n"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("TRANSLATE with", result)
        self.assertNotIn("Arabic Hebrew Polish", result)
        self.assertIn("Bundlehunt", result)

    # ── 12. paddle_footer ─────────────────────────────────────────────

    def test_paddle_footer_stripped(self) -> None:
        """Paddle email footer should be stripped."""
        text = (
            "Hi,\n\n"
            "Thank you for your order.\n\n"
            "This email is a service from Paddle.\n\n"
            "[XZ4W79-GZ28]"
        )
        result = strip_one_text(text, self.cfg)
        self.assertNotIn("This email is a service from Paddle", result)
        self.assertNotIn("[XZ4W79-GZ28]", result)
        self.assertIn("Thank you for your order", result)


class TestNoiseStripIdempotency(unittest.TestCase):
    """Test that noise stripping is idempotent (applying twice gives same result)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)

    def test_canned_cancel_idempotent(self) -> None:
        text = "Hi.\n\nI can confirm the subscription is cancelled."
        first = strip_one_text(text, self.cfg)
        second = strip_one_text(first, self.cfg)
        self.assertEqual(first, second)

    def test_conv_id_idempotent(self) -> None:
        text = "Buyer query:\nTest query\n\nConversation ID: abc123 abc123 898c321"
        first = strip_one_text(text, self.cfg)
        second = strip_one_text(first, self.cfg)
        self.assertEqual(first, second)

    def test_paddle_forward_idempotent(self) -> None:
        text = (
            "Paddle acts as a reseller\n\n"
            "Customer query:\n"
            "Test query\n\n"
            "Paddle Support | London, UK | Paddle.net"
        )
        first = strip_one_text(text, self.cfg)
        second = strip_one_text(first, self.cfg)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
