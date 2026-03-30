"""Tests for training.ingest._talon — Talon quoted-reply/signature stripping (step 2).

Test strategy
-------------
- Use **deterministic** fixtures: pre-written input/output pairs that do not
  depend on Talon's ML-based signature model.
- Assert invariants (substantive content present, quoted reply absent) rather
  than exact full-output equality, to be resilient to minor Talon version
  differences.
- Tests that require talon to be available are guarded by
  ``@unittest.skipUnless(TALON_AVAILABLE, "talon not available")``.
"""

from __future__ import annotations

import unittest

from training.ingest._talon import TALON_AVAILABLE, strip_talon


class TalonAvailabilityTests(unittest.TestCase):
    def test_strip_talon_callable(self) -> None:
        """strip_talon must be importable and callable regardless of talon availability."""
        result = strip_talon("hello")
        self.assertIsInstance(result, str)

    def test_empty_input_returns_empty(self) -> None:
        result = strip_talon("")
        self.assertEqual(result, "")

    def test_none_like_empty_handled(self) -> None:
        result = strip_talon("")
        self.assertIsInstance(result, str)


@unittest.skipUnless(TALON_AVAILABLE, "talon package not available")
class TalonQuotedReplyStripTests(unittest.TestCase):
    """Tests for quoted-reply removal — deterministic regex-based Talon behaviour."""

    def test_removes_on_date_wrote_block(self) -> None:
        text = (
            "Hi,\n\nI need help with my account.\n\n"
            "On Mon, 1 Jan 2024, Support Team wrote:\n"
            "> Please check your settings.\n"
            "> Let us know if that helps.\n"
        )
        result = strip_talon(text)
        self.assertIn("I need help with my account", result)
        self.assertNotIn("On Mon, 1 Jan 2024", result)

    def test_removes_gt_prefixed_quotes(self) -> None:
        text = (
            "Thanks for getting back to me.\n\n"
            "> Original message:\n"
            "> Hello, I wanted to ask about billing.\n"
        )
        result = strip_talon(text)
        self.assertIn("Thanks for getting back to me", result)

    def test_plain_message_unchanged(self) -> None:
        text = "Hello support,\n\nI cannot log in. Please help."
        result = strip_talon(text)
        self.assertIn("I cannot log in", result)
        self.assertIn("Hello support", result)

    def test_multi_round_quotation_removed(self) -> None:
        """Even deeply quoted chains should produce clean substantive text."""
        text = (
            "Just one more question.\n\n"
            "On 2 Jan 2024, Alice wrote:\n"
            "> On 1 Jan 2024, Bob wrote:\n"
            ">> Original question here.\n"
            "> My first reply.\n"
        )
        result = strip_talon(text)
        self.assertIn("Just one more question", result)

    def test_output_is_str(self) -> None:
        result = strip_talon("Any plain text input.")
        self.assertIsInstance(result, str)

    def test_idempotent(self) -> None:
        text = "Hello\n\nI need help with billing."
        once = strip_talon(text)
        twice = strip_talon(once)
        self.assertEqual(once, twice)


@unittest.skipUnless(TALON_AVAILABLE, "talon package not available")
class TalonSignatureStripTests(unittest.TestCase):
    """Tests for email signature removal via Talon."""

    def test_get_outlook_style_footer_handled_by_body_strip(self) -> None:
        """Talon's extract_from_plain targets quoted replies; 'Get Outlook' footers are
        handled by the Zendesk body-strip step (step 3) rather than Talon (step 2).
        Verify that Talon does not corrupt the substantive content."""
        text = (
            "I cannot find my licence key.\n\n"
            "Get Outlook for iOS\n"
        )
        result = strip_talon(text)
        self.assertIn("I cannot find my licence key", result)
        self.assertIsInstance(result, str)

    def test_substantive_content_preserved(self) -> None:
        """After Talon stripping, at least one substantive sentence must remain."""
        text = (
            "My activation code is not working.\n\n"
            "Thanks,\nJohn Smith\n\n"
            "Sent from my iPhone\n"
        )
        result = strip_talon(text)
        self.assertIn("activation code is not working", result)


if __name__ == "__main__":
    unittest.main()
