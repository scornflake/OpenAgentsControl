"""Tests for training.ingest._pii — Presidio PII redaction (step 4).

Marks
-----
Tests in ``PIIRedactFullModelTests`` are marked ``pii`` because they load the
spaCy ``en_core_web_lg`` model (~400 MB) and are slow on CI.  Run with::

    pytest -m pii              # only PII tests
    pytest -m "not pii"        # skip PII tests (fast)

The ``MockRedactorTests`` class tests the pipeline wiring via monkey-patching
so it runs without a model and is not marked slow.
"""

from __future__ import annotations

import importlib
import sys
import unittest
from unittest.mock import patch

import pytest

from training.ingest._pii import DEFAULT_ENTITIES, _PLACEHOLDER_MAP, redact_pii


class PlaceholderMapTests(unittest.TestCase):
    """Verify the placeholder map is complete and has expected values."""

    def test_email_placeholder(self) -> None:
        self.assertEqual(_PLACEHOLDER_MAP["EMAIL_ADDRESS"], "[EMAIL]")

    def test_phone_placeholder(self) -> None:
        self.assertEqual(_PLACEHOLDER_MAP["PHONE_NUMBER"], "[PHONE]")

    def test_person_placeholder(self) -> None:
        self.assertEqual(_PLACEHOLDER_MAP["PERSON"], "[PERSON]")

    def test_all_default_entities_have_placeholders(self) -> None:
        for ent in DEFAULT_ENTITIES:
            self.assertIn(ent, _PLACEHOLDER_MAP, f"No placeholder for entity type: {ent}")


class MockRedactorTests(unittest.TestCase):
    """Pipeline-wiring tests using a mock Presidio backend — no model required."""

    def _make_mock_result(self, entity_type, start, end, score=0.9):
        from presidio_analyzer import RecognizerResult
        return RecognizerResult(entity_type=entity_type, start=start, end=end, score=score)

    def test_empty_input_returns_empty(self) -> None:
        result = redact_pii("", list(DEFAULT_ENTITIES))
        self.assertEqual(result, "")

    def test_no_pii_detected_returns_unchanged(self) -> None:
        text = "There is no PII in this sentence at all."
        with patch("training.ingest._pii._get_engines") as mock_engines:
            mock_analyzer = unittest.mock.MagicMock()
            mock_anonymizer = unittest.mock.MagicMock()
            mock_analyzer.analyze.return_value = []
            mock_engines.return_value = (mock_analyzer, mock_anonymizer)
            result = redact_pii(text)
        self.assertEqual(result, text)
        mock_anonymizer.anonymize.assert_not_called()

    def test_email_replaced_with_placeholder(self) -> None:
        text = "Please email me at user@example.com for help."
        fake_result = self._make_mock_result("EMAIL_ADDRESS", 19, 35)

        anonymized_mock = unittest.mock.MagicMock()
        anonymized_mock.text = "Please email me at [EMAIL] for help."

        with patch("training.ingest._pii._get_engines") as mock_engines:
            mock_analyzer = unittest.mock.MagicMock()
            mock_anonymizer = unittest.mock.MagicMock()
            mock_analyzer.analyze.return_value = [fake_result]
            mock_anonymizer.anonymize.return_value = anonymized_mock
            mock_engines.return_value = (mock_analyzer, mock_anonymizer)
            result = redact_pii(text)

        self.assertNotIn("user@example.com", result)
        self.assertIn("[EMAIL]", result)

    def test_unknown_entity_gets_redacted_placeholder(self) -> None:
        """Entity types not in _PLACEHOLDER_MAP receive [REDACTED]."""
        text = "Some custom entity here."
        fake_result = self._make_mock_result("CUSTOM_TYPE", 5, 11)

        anonymized_mock = unittest.mock.MagicMock()
        anonymized_mock.text = "Some [REDACTED] entity here."

        with patch("training.ingest._pii._get_engines") as mock_engines:
            mock_analyzer = unittest.mock.MagicMock()
            mock_anonymizer = unittest.mock.MagicMock()
            mock_analyzer.analyze.return_value = [fake_result]
            mock_anonymizer.anonymize.return_value = anonymized_mock
            mock_engines.return_value = (mock_analyzer, mock_anonymizer)
            result = redact_pii(text, entities=["CUSTOM_TYPE"])

        self.assertIn("[REDACTED]", result)


@pytest.mark.pii
class PIIRedactFullModelTests(unittest.TestCase):
    """Integration tests using the real Presidio + spaCy model.

    Marked ``pii`` — excluded from fast CI runs.  Run with ``pytest -m pii``.
    """

    def test_email_address_redacted(self) -> None:
        text = "Please contact me at john.doe@example.com for billing questions."
        result = redact_pii(text)
        self.assertNotIn("john.doe@example.com", result)
        self.assertIn("[EMAIL]", result)
        self.assertIn("billing questions", result)

    def test_phone_number_redacted(self) -> None:
        text = "You can reach me on 555-867-5309 any time."
        result = redact_pii(text)
        self.assertNotIn("555-867-5309", result)
        self.assertIn("[PHONE]", result)

    def test_no_pii_returned_unchanged(self) -> None:
        text = "I cannot install the application on my computer."
        result = redact_pii(text)
        self.assertEqual(result, text)

    def test_multiple_entities_redacted(self) -> None:
        text = "Email: alice@test.com, Phone: 415-555-0100"
        result = redact_pii(text)
        self.assertNotIn("alice@test.com", result)
        self.assertNotIn("415-555-0100", result)

    def test_output_is_string(self) -> None:
        result = redact_pii("Some text here.")
        self.assertIsInstance(result, str)

    def test_empty_string(self) -> None:
        self.assertEqual(redact_pii(""), "")


if __name__ == "__main__":
    unittest.main()
