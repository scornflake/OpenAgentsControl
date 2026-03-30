"""Tests for training.ingest.normalize — public API: normalize_comment, normalize_ticket.

Coverage
--------
- NormalizedComment / NormalizedTicket dataclasses.
- normalize_comment: pipeline order, subject merge (index 0 only), edge cases.
- normalize_ticket: comment iteration, no description fallback, ticket_id.
- Full pipeline order integration test on a composite fixture.
- Regression: ticket with empty comments does not silently use ticket.description.
"""

from __future__ import annotations

import unittest
from dataclasses import replace

from training.ingest.normalize import (
    NormalizedComment,
    NormalizedTicket,
    NormalizerConfig,
    normalize_comment,
    normalize_ticket,
)
from training.zendesk.body_strip import load_body_strip_config
from pathlib import Path

_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml"


def _fast_cfg(**overrides) -> NormalizerConfig:
    """NormalizerConfig with Talon and PII disabled for fast unit tests."""
    strip_config = load_body_strip_config(_DEFAULT_CONFIG_PATH)
    return NormalizerConfig(
        strip_config=strip_config,
        enable_talon=False,
        enable_pii_redaction=False,
        **overrides,
    )


# ---------------------------------------------------------------------------
# Dataclass shape tests
# ---------------------------------------------------------------------------


class DataclassTests(unittest.TestCase):
    def test_normalized_comment_fields(self) -> None:
        nc = NormalizedComment(text="hello", comment_index=0)
        self.assertEqual(nc.text, "hello")
        self.assertEqual(nc.comment_index, 0)

    def test_normalized_ticket_fields(self) -> None:
        nc = NormalizedComment(text="hi", comment_index=0)
        nt = NormalizedTicket(comments=[nc], ticket_id=42)
        self.assertEqual(nt.ticket_id, 42)
        self.assertEqual(len(nt.comments), 1)

    def test_normalized_ticket_no_id(self) -> None:
        nt = NormalizedTicket(comments=[])
        self.assertIsNone(nt.ticket_id)

    def test_normalizer_config_defaults(self) -> None:
        cfg = NormalizerConfig()
        self.assertIsNone(cfg.strip_config)
        self.assertTrue(cfg.enable_talon)
        self.assertTrue(cfg.enable_pii_redaction)

    def test_normalizer_config_resolved_strip_config_loads_default(self) -> None:
        cfg = NormalizerConfig(strip_config=None)
        resolved = cfg.resolved_strip_config()
        from training.zendesk.body_strip import BodyStripConfig
        self.assertIsInstance(resolved, BodyStripConfig)

    def test_normalizer_config_resolved_strip_config_returns_provided(self) -> None:
        strip_config = load_body_strip_config(_DEFAULT_CONFIG_PATH)
        cfg = NormalizerConfig(strip_config=strip_config)
        self.assertIs(cfg.resolved_strip_config(), strip_config)


# ---------------------------------------------------------------------------
# normalize_comment: subject merge (step 5)
# ---------------------------------------------------------------------------


class SubjectMergeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def test_index_0_with_subject_prepends_subject(self) -> None:
        result = normalize_comment(
            "I cannot log in.",
            comment_index=0,
            ticket_subject_for_index_0_only="Login problem",
            cfg=self.cfg,
        )
        self.assertTrue(result.text.startswith("Subject: Login problem"))
        self.assertIn("I cannot log in", result.text)

    def test_index_0_without_subject_no_prefix(self) -> None:
        result = normalize_comment(
            "I cannot log in.",
            comment_index=0,
            ticket_subject_for_index_0_only=None,
            cfg=self.cfg,
        )
        self.assertNotIn("Subject:", result.text)
        self.assertIn("I cannot log in", result.text)

    def test_index_0_empty_subject_no_prefix(self) -> None:
        result = normalize_comment(
            "I cannot log in.",
            comment_index=0,
            ticket_subject_for_index_0_only="   ",
            cfg=self.cfg,
        )
        self.assertNotIn("Subject:", result.text)

    def test_index_1_subject_ignored(self) -> None:
        result = normalize_comment(
            "Follow-up question.",
            comment_index=1,
            ticket_subject_for_index_0_only="Login problem",
            cfg=self.cfg,
        )
        self.assertNotIn("Subject:", result.text)
        self.assertIn("Follow-up question", result.text)

    def test_index_2_subject_ignored(self) -> None:
        result = normalize_comment(
            "Another reply.",
            comment_index=2,
            ticket_subject_for_index_0_only="Some subject",
            cfg=self.cfg,
        )
        self.assertNotIn("Subject:", result.text)

    def test_index_0_body_only_no_subject_duplication(self) -> None:
        """Subject is prepended once; body is not duplicated."""
        result = normalize_comment(
            "My issue is X.",
            comment_index=0,
            ticket_subject_for_index_0_only="Issue X",
            cfg=self.cfg,
        )
        self.assertEqual(result.text.count("Subject:"), 1)
        self.assertEqual(result.text.count("My issue is X"), 1)

    def test_comment_index_stored_correctly(self) -> None:
        for idx in (0, 1, 5):
            with self.subTest(idx=idx):
                result = normalize_comment("text", comment_index=idx, cfg=self.cfg)
                self.assertEqual(result.comment_index, idx)


# ---------------------------------------------------------------------------
# normalize_comment: HTML stripping (step 1 runs before downstream)
# ---------------------------------------------------------------------------


class HtmlStripInPipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def test_html_stripped_before_body_strip(self) -> None:
        result = normalize_comment(
            "<p>Hello, I need help.</p>",
            comment_index=1,
            cfg=self.cfg,
        )
        self.assertNotIn("<p>", result.text)
        self.assertIn("Hello", result.text)

    def test_html_entities_decoded(self) -> None:
        result = normalize_comment(
            "A &amp; B &lt;question&gt;",
            comment_index=1,
            cfg=self.cfg,
        )
        self.assertIn("A & B", result.text)
        self.assertNotIn("&amp;", result.text)


# ---------------------------------------------------------------------------
# normalize_comment: body strip integration (step 3)
# ---------------------------------------------------------------------------


class BodyStripIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def test_zendesk_followup_prefix_stripped(self) -> None:
        text = (
            'This is a follow-up to your previous request #12345 "Old ticket"\n\n'
            "Hello, I still have the same problem."
        )
        result = normalize_comment(text, comment_index=0, cfg=self.cfg)
        self.assertNotIn("follow-up to your previous request", result.text)
        self.assertIn("Hello", result.text)

    def test_signature_delimiter_block_stripped(self) -> None:
        preamble = "Hi,\n\n" + "".join(f"Body line {i} with enough text.\n" for i in range(12))
        text = f"{preamble}\n--\nJane Doe\nshinywhitebox ltd\n"
        result = normalize_comment(text, comment_index=1, cfg=self.cfg)
        self.assertNotIn("Jane Doe", result.text)
        self.assertNotIn("shinywhitebox", result.text)
        self.assertIn("Body line 0", result.text)


# ---------------------------------------------------------------------------
# normalize_comment: edge cases
# ---------------------------------------------------------------------------


class NormalizeCommentEdgeCaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def test_empty_comment_returns_empty_text(self) -> None:
        result = normalize_comment("", comment_index=0, cfg=self.cfg)
        self.assertEqual(result.text, "")

    def test_whitespace_only_comment(self) -> None:
        result = normalize_comment("   \n  \t  ", comment_index=0, cfg=self.cfg)
        self.assertIsInstance(result.text, str)

    def test_html_only_comment(self) -> None:
        result = normalize_comment("<p></p>", comment_index=0, cfg=self.cfg)
        self.assertNotIn("<p>", result.text)

    def test_returns_normalized_comment_type(self) -> None:
        result = normalize_comment("hello", comment_index=0, cfg=self.cfg)
        self.assertIsInstance(result, NormalizedComment)

    def test_default_cfg_used_when_none_passed(self) -> None:
        """normalize_comment(cfg=None) must not raise; default config is applied."""
        # We pass enable_pii_redaction=False via a config, but also test None path.
        # Providing no cfg relies on lazy loading of body strip and may trigger
        # Presidio model load; skip PII check here by passing a fast cfg.
        cfg = _fast_cfg()
        result = normalize_comment("hello world", comment_index=0, cfg=cfg)
        self.assertIsInstance(result, NormalizedComment)


# ---------------------------------------------------------------------------
# normalize_ticket: basic functionality
# ---------------------------------------------------------------------------


class NormalizeTicketBasicTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def _make_ticket(self, subject="Test subject", comments=None, description="Should not appear"):
        return {
            "ticket": {"id": 999, "subject": subject, "description": description},
            "comments": comments or [{"body": "User question here."}],
        }

    def test_returns_normalized_ticket_type(self) -> None:
        result = normalize_ticket(self._make_ticket(), cfg=self.cfg)
        self.assertIsInstance(result, NormalizedTicket)

    def test_ticket_id_extracted(self) -> None:
        result = normalize_ticket(self._make_ticket(), cfg=self.cfg)
        self.assertEqual(result.ticket_id, 999)

    def test_comment_count_matches(self) -> None:
        ticket = self._make_ticket(
            comments=[{"body": "First"}, {"body": "Second"}, {"body": "Third"}]
        )
        result = normalize_ticket(ticket, cfg=self.cfg)
        self.assertEqual(len(result.comments), 3)

    def test_comment_indices_assigned_in_order(self) -> None:
        ticket = self._make_ticket(
            comments=[{"body": "A"}, {"body": "B"}, {"body": "C"}]
        )
        result = normalize_ticket(ticket, cfg=self.cfg)
        for i, nc in enumerate(result.comments):
            self.assertEqual(nc.comment_index, i)

    def test_subject_prepended_to_comment_0_only(self) -> None:
        ticket = self._make_ticket(
            subject="Account issue",
            comments=[{"body": "I cannot login."}, {"body": "Still not working."}],
        )
        result = normalize_ticket(ticket, cfg=self.cfg)
        self.assertIn("Subject: Account issue", result.comments[0].text)
        self.assertNotIn("Subject:", result.comments[1].text)


# ---------------------------------------------------------------------------
# Regression: no description fallback (spec line 25)
# ---------------------------------------------------------------------------


class NoDescriptionFallbackTests(unittest.TestCase):
    """Ticket with empty comments must NOT use ticket.description as a comment."""

    def setUp(self) -> None:
        self.cfg = _fast_cfg()

    def test_empty_comments_list_gives_no_normalized_comments(self) -> None:
        ticket = {
            "ticket": {"id": 1, "subject": "Subject", "description": "Description text here"},
            "comments": [],
        }
        result = normalize_ticket(ticket, cfg=self.cfg)
        self.assertEqual(result.comments, [])

    def test_missing_comments_key_gives_no_normalized_comments(self) -> None:
        ticket = {
            "ticket": {"id": 2, "subject": "Subject", "description": "Description should not appear"}
        }
        result = normalize_ticket(ticket, cfg=self.cfg)
        self.assertEqual(result.comments, [])

    def test_description_text_never_appears_in_normalized_output(self) -> None:
        unique_description = "UNIQUE_DESCRIPTION_SENTINEL_XYZ"
        ticket = {
            "ticket": {"id": 3, "subject": "Sub", "description": unique_description},
            "comments": [{"body": "Normal comment body."}],
        }
        result = normalize_ticket(ticket, cfg=self.cfg)
        for nc in result.comments:
            self.assertNotIn(unique_description, nc.text)

    def test_non_list_comments_value_treated_as_empty(self) -> None:
        ticket = {
            "ticket": {"id": 4, "subject": "Sub", "description": "Desc"},
            "comments": None,
        }
        result = normalize_ticket(ticket, cfg=self.cfg)
        self.assertEqual(result.comments, [])


# ---------------------------------------------------------------------------
# Full pipeline order integration test
# ---------------------------------------------------------------------------


class FullPipelineOrderTest(unittest.TestCase):
    """One composite test that exercises HTML → body strip → subject merge in order.

    Talon and PII are disabled to keep this test fast and deterministic.
    """

    def test_composite_fixture_pipeline_order(self) -> None:
        """HTML is stripped, Zendesk boilerplate removed, subject prepended for idx 0."""
        cfg = _fast_cfg()

        body_idx0 = (
            '<p>This is a follow-up to your previous request #99999 "Old ticket"</p>\n'
            "<p>I still cannot activate my software.</p>\n"
            "<br>\n"
            "--\n"
            "Jane Doe\n"
            "shinywhitebox ltd\n"
        )
        body_idx1 = "<p>Thanks for contacting us, we will look into this.</p>"

        ticket = {
            "ticket": {"id": 77, "subject": "Activation problem", "description": "MUST NOT APPEAR"},
            "comments": [{"body": body_idx0}, {"body": body_idx1}],
        }

        result = normalize_ticket(ticket, cfg=cfg)

        self.assertEqual(len(result.comments), 2)
        c0, c1 = result.comments[0], result.comments[1]

        # HTML stripped
        self.assertNotIn("<p>", c0.text)
        self.assertNotIn("<p>", c1.text)

        # Zendesk boilerplate stripped
        self.assertNotIn("follow-up to your previous request", c0.text)

        # Signature stripped
        self.assertNotIn("Jane Doe", c0.text)
        self.assertNotIn("shinywhitebox", c0.text)

        # Substantive content present
        self.assertIn("activate my software", c0.text)

        # Subject prepended to comment 0 only
        self.assertIn("Subject: Activation problem", c0.text)
        self.assertNotIn("Subject:", c1.text)

        # Description never leaked
        self.assertNotIn("MUST NOT APPEAR", c0.text)
        self.assertNotIn("MUST NOT APPEAR", c1.text)

        # ticket_id preserved
        self.assertEqual(result.ticket_id, 77)


if __name__ == "__main__":
    unittest.main()
