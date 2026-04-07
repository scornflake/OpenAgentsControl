"""Tests for known noise filtering failures.

These tests demonstrate CURRENT FAILURES in the noise filtering system.
They should FAIL before implementation and PASS after fixes are applied.

Categories tested:
1. Email headers (From/To/Date/Received) - NOT being stripped
2. 12-category patterns detected but not fully acting
3. Paddle metadata (Buyer email, Order number, Product name) - not stripped

Test data extracted from real tickets in tickets.ndjson.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from training.zendesk.body_strip import load_body_strip_config, strip_one_text

_HERE = Path(__file__).resolve().parent
_BODY_STRIP_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"
_ASSETS = _HERE / "assets" / "noise_categories"


def _load_examples(filename: str) -> list[dict]:
    """Load test examples from JSON asset file."""
    path = _ASSETS / filename
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestEmailHeaderStripping(unittest.TestCase):
    """Test that email headers (From/To/Date/Received) are stripped.

    CURRENT STATE: These headers are NOT being stripped.
    EXPECTED STATE: Headers should be removed, keeping only content.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)
        cls.examples = _load_examples("email_headers_examples.json")

    def test_from_header_stripped(self) -> None:
        """From: header should be stripped from ticket description.

        Source: Ticket 100039
        Current: From header remains in output
        Expected: From header removed
        """
        text = (
            "From: Ivanna Zita <ivanna41@gmail.com>\n"
            "\n"
            "Date: Thu, Aug 3, 2023 at 3:05 PM\n"
            "\n"
            "Subject: .8.2023\n"
            "\n"
            "To: <zitaied@telus.net>\n"
            "\n"
            "\n"
            " Virus-free.\n"
            "www.avg.com\n"
            " (\n"
            ")\n"
            "\n"
            "Hi,\n"
            "\n"
            "I have an issue with iShowU Studio."
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: From header should be stripped
        self.assertNotIn("From:", result, "From: header should be stripped")
        self.assertNotIn("Ivanna Zita", result, "Sender name should be stripped")
        self.assertIn("I have an issue", result, "Actual content should be kept")

    def test_to_header_stripped(self) -> None:
        """To: header should be stripped from comment body.

        Source: Ticket 100126
        Current: To header remains in output
        Expected: To header removed
        """
        text = (
            "Hi Neil,\n"
            "\n"
            "The file was uploaded using 'The SEAC Naul' Dropbox account\n"
            "\n"
            "Many thanks!\n"
            "\n"
            "Shane\n"
            "\n"
            "From: Neil Clayton (shinywhitebox)\n"
            "\n"
            "Date: Monday, 28 August 2023 at 20:15\n"
            "To: Tech\n"
            "\n"
            "Subject: Neil Clayton has updated ticket"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Email headers should be stripped
        self.assertNotIn("From:", result, "From: header should be stripped")
        self.assertNotIn("To: Tech", result, "To: header should be stripped")
        self.assertNotIn("Date:", result, "Date: header should be stripped")
        self.assertIn("The file was uploaded", result, "Actual content should be kept")

    def test_email_header_block_stripped(self) -> None:
        """Full email header block should be stripped.

        Source: Ticket 100670
        Current: Header block remains, takes up significant space
        Expected: Header block removed
        """
        text = (
            'From: "shinywhitebox ltd (via Paddle.com)" <help@paddle.com>\n'
            "Date: Tuesday, 29 August 2023 at 17:06\n"
            "To: <info@rids.co.uk>\n"
            "Subject: Your iShowU Instant Advanced Features order\n"
            "\n"
            "\n"
            "Hello there\n"
            "\n"
            "I just purchased IshowU Instant advanced features"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Email header block should be stripped
        self.assertNotIn("From:", result, "From: header should be stripped")
        self.assertNotIn("shinywhitebox ltd", result, "Sender should be stripped")
        self.assertNotIn(
            "To: <info@rids.co.uk>", result, "To: header should be stripped"
        )
        self.assertIn("Hello there", result, "Actual content should be kept")


class TestTwelveCategoryDetectionFailures(unittest.TestCase):
    """Test that 12-category patterns are properly handled.

    CURRENT STATE: Patterns are detected but not always fully stripped.
    EXPECTED STATE: All 12-category noise should be removed.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)
        cls.crash_examples = _load_examples("crash_trace_examples.json")
        cls.paddle_order_examples = _load_examples("paddle_order_fwd_examples.json")

    def test_crash_trace_fully_stripped(self) -> None:
        """Crash trace should be completely stripped.

        Source: Ticket 100735
        Current: Exception Trace: marker detected but trace remains
        Expected: Entire trace removed
        """
        text = (
            "Application: iShowU HD Classic\n"
            "Version:1888\n"
            "\n"
            "iShowU HD was unable to capture. Unable to start capture.\n"
            "\n"
            "Exception Trace:\n"
            "0   CoreFoundation                      0x93970a14 __raiseError + 453\n"
            "1   libobjc.A.dylib                     0xa6d6ac23 objc_exception_throw + 273\n"
            "2   AVFoundation                        0x9004ce34 -[AVCaptureSession addInput:] + 143\n"
            "3   iShowU HD Classic                   0x000d7961 -[Capture resetAudioRecorder] + 5489\n"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Exception trace should be stripped
        self.assertNotIn(
            "Exception Trace:", result, "Exception Trace: marker should be stripped"
        )
        self.assertNotIn("CoreFoundation", result, "Stack trace should be stripped")
        self.assertNotIn(
            "objc_exception_throw", result, "Stack trace should be stripped"
        )

    def test_crash_trace_with_prefix_stripped(self) -> None:
        """Crash trace with useful prefix should keep prefix only.

        Source: Ticket 42994
        Current: Trace remains after detection
        Expected: Prefix kept, trace removed
        """
        text = (
            "iShowU HD was unable to capture. Cannot find display ID.\n"
            "\n"
            "Exception Trace:\n"
            "0   CoreFoundation                      0x9b31ac47 __raiseError + 167\n"
            "1   libobjc.A.dylib                     0x9623aa2a objc_exception_throw + 276\n"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Exception trace should be stripped, prefix kept
        self.assertNotIn(
            "Exception Trace:", result, "Exception Trace: should be stripped"
        )
        self.assertNotIn("CoreFoundation", result, "Stack trace should be stripped")
        # Note: The prefix "unable to capture" may or may not be kept depending on config

    def test_paddle_order_fwd_stripped(self) -> None:
        """Paddle order forward should be stripped.

        Source: Ticket 52835
        Current: Order forward remains
        Expected: Order forward removed
        """
        text = (
            "Hi,\n"
            "\n"
            "I need help with my license key.\n"
            "\n"
            "Your Paddle Order\n"
            "\n"
            "Order Number: 12345\n"
            "License Key: XXXX-XXXX-XXXX-XXXX\n"
            "\n"
            "Thanks"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Paddle order forward should be stripped
        self.assertNotIn(
            "Your Paddle Order", result, "Paddle order header should be stripped"
        )
        self.assertNotIn("License Key:", result, "License key should be stripped")
        self.assertIn("I need help", result, "User question should be kept")


class TestPaddleMetadataLeakage(unittest.TestCase):
    """Test that Paddle metadata (Buyer email, Order number, etc.) is stripped.

    CURRENT STATE: Extraction keeps user question but leaves metadata behind.
    EXPECTED STATE: All Paddle metadata should be removed.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)
        cls.metadata_examples = _load_examples("paddle_metadata_examples.json")

    def test_buyer_email_stripped(self) -> None:
        """Buyer email metadata should be stripped.

        Source: Ticket 100287
        Current: Buyer email remains after extraction
        Expected: Buyer email removed
        """
        text = (
            "Sarah Robbins\n"
            "Yesterday 17:46\n"
            "\n"
            "Hi thank you, upon reentering i still get this issue?\n"
            "Thank you x\n"
            "\n"
            "--\n"
            "Buyer email: sezphoenix@gmail.com\n"
            "Order number: 840836\n"
            "Product name:iShowU Instant\n"
            "\n"
            "--\n"
            "John"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Buyer email should be stripped
        self.assertNotIn("Buyer email:", result, "Buyer email should be stripped")
        self.assertNotIn(
            "sezphoenix@gmail.com", result, "Email address should be stripped"
        )

    def test_order_number_stripped(self) -> None:
        """Order number metadata should be stripped.

        Source: Ticket 100287
        Current: Order number remains after extraction
        Expected: Order number removed
        """
        text = (
            "Sarah Robbins\n"
            "Yesterday 17:46\n"
            "\n"
            "Hi thank you, upon reentering i still get this issue?\n"
            "\n"
            "--\n"
            "Buyer email: sezphoenix@gmail.com\n"
            "Order number: 840836\n"
            "Product name:iShowU Instant\n"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Order number should be stripped
        self.assertNotIn("Order number:", result, "Order number should be stripped")
        self.assertNotIn("840836", result, "Order ID should be stripped")

    def test_product_name_stripped(self) -> None:
        """Product name metadata should be stripped.

        Source: Ticket 105471
        Current: Product name remains after extraction
        Expected: Product name removed
        """
        text = (
            "Hi, I purchased this software to use on my macbook...\n"
            "when I updated it today, it just quits and I can no longer use.\n"
            "Is there a way to fix this or may I receive a refund?\n"
            "Thanks\n"
            "\n"
            "Buyer email: butterflyfromvenus@gmail.com\n"
            "Order number: 53437918\n"
            "Product name: iShowU Instant\n"
            "\n"
            "Michelle"
        )
        result = strip_one_text(text, self.cfg)
        # FAILING: Product name should be stripped
        self.assertNotIn("Product name:", result, "Product name should be stripped")
        self.assertNotIn(
            "iShowU Instant", result, "Product name value should be stripped"
        )
        # Buyer email and order number should also be stripped
        self.assertNotIn("Buyer email:", result, "Buyer email should be stripped")
        self.assertNotIn("Order number:", result, "Order number should be stripped")


class TestNoisePercentageReduction(unittest.TestCase):
    """Test that noise percentage is reduced below threshold.

    CURRENT STATE: Some tickets have >20% noise after stripping.
    EXPECTED STATE: Noise should be <20% after stripping.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)

    def test_email_heavy_ticket_reduced(self) -> None:
        """Ticket with heavy email headers should have noise reduced.

        Source: Ticket 100039 (37.5% noise currently)
        Expected: Noise reduced to <20%
        """
        text = (
            "From: Ivanna Zita <ivanna41@gmail.com>\n"
            "Date: Thu, Aug 3, 2023 at 3:05 PM\n"
            "To: <zitaied@telus.net>\n"
            "\n"
            "Virus-free. www.avg.com\n"
            "\n"
            "Hi,\n"
            "\n"
            "I have an issue with iShowU Studio.\n"
            "The recording stops after 3 seconds.\n"
            "Please help."
        )
        result = strip_one_text(text, self.cfg)

        # Calculate noise percentage
        noise_patterns = [
            r"^From:.*$",
            r"^To:.*$",
            r"^Date:.*$",
            r"^Received:.*$",
            r"Virus-free",
            r"www\.avg\.com",
        ]
        import re

        noise_chars = 0
        for pattern in noise_patterns:
            for match in re.finditer(pattern, result, re.MULTILINE):
                noise_chars += len(match.group())

        total_chars = len(result)
        if total_chars > 0:
            noise_pct = (noise_chars / total_chars) * 100
        else:
            noise_pct = 0

        # FAILING: Noise should be <20%
        self.assertLess(
            noise_pct, 20, f"Noise percentage {noise_pct:.1f}% should be <20%"
        )

    def test_paddle_heavy_ticket_reduced(self) -> None:
        """Ticket with Paddle metadata should have noise reduced.

        Source: Ticket 100287 (40.2% noise currently)
        Expected: Noise reduced to <20%
        """
        text = (
            "Sarah Robbins\n"
            "Yesterday 17:46\n"
            "\n"
            "Hi thank you, upon reentering i still get this issue?\n"
            "Thank you x\n"
            "\n"
            "--\n"
            "Buyer email: sezphoenix@gmail.com\n"
            "Order number: 840836\n"
            "Product name:iShowU Instant\n"
            "\n"
            "--\n"
            "John"
        )
        result = strip_one_text(text, self.cfg)

        # Calculate noise percentage
        noise_patterns = [
            r"Buyer email:.*$",
            r"Order number:.*$",
            r"Product name:.*$",
            r"^--$",
            r"^John$",
        ]
        import re

        noise_chars = 0
        for pattern in noise_patterns:
            for match in re.finditer(pattern, result, re.MULTILINE):
                noise_chars += len(match.group())

        total_chars = len(result)
        if total_chars > 0:
            noise_pct = (noise_chars / total_chars) * 100
        else:
            noise_pct = 0

        # FAILING: Noise should be <20%
        self.assertLess(
            noise_pct, 20, f"Noise percentage {noise_pct:.1f}% should be <20%"
        )


if __name__ == "__main__":
    unittest.main()
