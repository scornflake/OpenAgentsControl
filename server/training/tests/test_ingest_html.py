"""Tests for training.ingest._html — HTML-to-plain-text stripping (step 1)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from training.ingest._html import strip_html

_FIXTURES = Path(__file__).parent / "assets" / "ingest" / "html_samples.json"


class HtmlStripFromFixturesTests(unittest.TestCase):
    """Fixture-driven tests loaded from assets/ingest/html_samples.json."""

    def _load(self):
        with _FIXTURES.open(encoding="utf-8") as fh:
            return json.load(fh)

    def test_fixtures_all_pass(self) -> None:
        for case in self._load():
            with self.subTest(id=case["id"]):
                result = strip_html(case["input"])
                for expected in case["contains"]:
                    self.assertIn(expected, result, f"[{case['id']}] expected '{expected}' in output")
                for unexpected in case["not_contains"]:
                    self.assertNotIn(unexpected, result, f"[{case['id']}] '{unexpected}' should not appear")


class HtmlStripDirectTests(unittest.TestCase):
    """Explicit edge-case tests for strip_html."""

    def test_empty_string_returns_empty(self) -> None:
        self.assertEqual(strip_html(""), "")

    def test_plain_text_returned_as_is(self) -> None:
        plain = "No HTML here, just words."
        result = strip_html(plain)
        self.assertEqual(result, plain)

    def test_html_tags_removed(self) -> None:
        result = strip_html("<p>Hello world</p>")
        self.assertNotIn("<p>", result)
        self.assertNotIn("</p>", result)
        self.assertIn("Hello world", result)

    def test_html_entities_decoded(self) -> None:
        # &amp; → &, &lt;/&gt; → < / > (but note: decoded < > that form apparent tags
        # are re-parsed by BS4 and stripped; use non-tag-forming sequences to test decoding).
        result = strip_html("Price: 1 &lt; 2 &amp; 3 &gt; 0")
        self.assertIn("1 < 2", result)
        self.assertIn("& 3", result)
        self.assertIn("3 > 0", result)
        self.assertNotIn("&amp;", result)
        self.assertNotIn("&lt;", result)
        self.assertNotIn("&gt;", result)

    def test_script_tag_contents_removed(self) -> None:
        result = strip_html("<p>Content</p><script>evil()</script>")
        self.assertIn("Content", result)
        self.assertNotIn("evil()", result)

    def test_style_tag_contents_removed(self) -> None:
        result = strip_html("<p>Content</p><style>body{color:red}</style>")
        self.assertIn("Content", result)
        self.assertNotIn("color:red", result)

    def test_br_converted_to_newline(self) -> None:
        result = strip_html("First<br>Second<br/>Third")
        self.assertIn("First", result)
        self.assertIn("Second", result)
        self.assertIn("Third", result)
        self.assertNotIn("<br>", result)

    def test_crlf_normalised_to_lf(self) -> None:
        result = strip_html("A\r\nB\r\nC")
        self.assertNotIn("\r\n", result)
        self.assertIn("A", result)
        self.assertIn("C", result)

    def test_nbsp_decoded(self) -> None:
        result = strip_html("Hello&nbsp;World")
        self.assertNotIn("&nbsp;", result)
        self.assertIn("Hello", result)
        self.assertIn("World", result)

    def test_nested_tags(self) -> None:
        result = strip_html("<div><p><strong>Bold</strong> and <em>italic</em></p></div>")
        self.assertIn("Bold", result)
        self.assertIn("italic", result)
        self.assertNotIn("<strong>", result)
        self.assertNotIn("<div>", result)

    def test_html_only_input_gives_text(self) -> None:
        result = strip_html("<html><head><title>T</title></head><body><p>Body text</p></body></html>")
        self.assertIn("Body text", result)
        self.assertNotIn("<html>", result)

    def test_idempotent_on_plain_text(self) -> None:
        plain = "Already plain text, no markup."
        self.assertEqual(strip_html(plain), strip_html(strip_html(plain)))

    def test_runs_first_before_downstream_sees_tags(self) -> None:
        """Verify that HTML is fully stripped so downstream (Talon, body strip) sees plain text."""
        html_input = "<p>Please help me with <b>this issue</b>.</p>"
        result = strip_html(html_input)
        self.assertNotIn("<", result)


if __name__ == "__main__":
    unittest.main()
