"""PII redaction for the ingest normalizer pipeline (step 4).

Uses Microsoft Presidio (``presidio-analyzer`` + ``presidio-anonymizer``) with
the spaCy ``en_core_web_lg`` NER model as the backend.

Design choices
--------------
- Engines are instantiated lazily (on first call to ``redact_pii``) to avoid
  the ~400 MB spaCy model download at import time.
- Placeholders are **type-based only** (``[EMAIL]``, ``[PHONE]``, ``[PERSON]``,
  etc.) — no sequential numbering across a ticket is required by Phase 1.
- The public ``redact_pii`` function accepts an explicit ``entities`` parameter
  so callers and tests can restrict or extend which entity types are redacted.

Heavy-model CI note
-------------------
Tests that call ``redact_pii`` directly should be marked with
``@pytest.mark.pii`` and excluded from fast CI runs (``pytest -m "not pii"``).
A thin ``MockPIIRedactor`` fixture is provided for unit tests that only need
to verify the pipeline wiring, not Presidio accuracy.
"""

from __future__ import annotations

import logging
from typing import Iterable

logger = logging.getLogger(__name__)

# Default entity types and their placeholder labels.
DEFAULT_ENTITIES: tuple[str, ...] = (
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "PERSON",
    "LOCATION",
    "URL",
    "CREDIT_CARD",
    "IBAN_CODE",
    "IP_ADDRESS",
)

_PLACEHOLDER_MAP: dict[str, str] = {
    "EMAIL_ADDRESS": "[EMAIL]",
    "PHONE_NUMBER": "[PHONE]",
    "PERSON": "[PERSON]",
    "LOCATION": "[LOCATION]",
    "URL": "[URL]",
    "CREDIT_CARD": "[CREDIT_CARD]",
    "IBAN_CODE": "[IBAN]",
    "IP_ADDRESS": "[IP_ADDRESS]",
}

# Lazy singletons — created on first call to ``redact_pii``.
_analyzer = None
_anonymizer = None


def _get_engines():
    global _analyzer, _anonymizer
    if _analyzer is None:
        from presidio_analyzer import AnalyzerEngine
        from presidio_anonymizer import AnonymizerEngine

        _analyzer = AnalyzerEngine()
        _anonymizer = AnonymizerEngine()
    return _analyzer, _anonymizer


def redact_pii(
    text: str,
    entities: Iterable[str] = DEFAULT_ENTITIES,
    *,
    language: str = "en",
) -> str:
    """Replace PII spans in *text* with type-based placeholders.

    Parameters
    ----------
    text:
        Plain text to redact.  (Run HTML stripping before this step.)
    entities:
        Iterable of Presidio entity type strings to detect and redact.
        Defaults to ``DEFAULT_ENTITIES``.
    language:
        Language code passed to the Presidio analyzer (default ``"en"``).

    Returns
    -------
    str
        Text with detected PII spans replaced by placeholders such as
        ``[EMAIL]``, ``[PHONE]``, ``[PERSON]``.  Unknown entity types receive a
        generic ``[REDACTED]`` placeholder.
    """
    if not text:
        return text

    from presidio_anonymizer.entities import OperatorConfig

    entities_list = list(entities)
    analyzer, anonymizer = _get_engines()

    results = analyzer.analyze(text=text, entities=entities_list, language=language)
    if not results:
        return text

    operators = {
        ent: OperatorConfig("replace", {"new_value": _PLACEHOLDER_MAP.get(ent, "[REDACTED]")})
        for ent in entities_list
    }

    anonymized = anonymizer.anonymize(text=text, analyzer_results=results, operators=operators)
    return anonymized.text
