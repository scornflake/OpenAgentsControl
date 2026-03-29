"""Unit tests for footer URL host allowlist helpers."""

from __future__ import annotations

import unittest

from training.zendesk.strip_url_allowlist import (
    footer_line_http_preserved,
    host_matches_preserved,
)


class HostMatchesPreservedTests(unittest.TestCase):
    def test_exact_match(self) -> None:
        p = frozenset({"example.com"})
        self.assertTrue(host_matches_preserved("example.com", p))

    def test_subdomain_match(self) -> None:
        p = frozenset({"example.com"})
        self.assertTrue(host_matches_preserved("dl.example.com", p))
        self.assertTrue(host_matches_preserved("www.example.com", p))

    def test_typosquat_not_match(self) -> None:
        p = frozenset({"example.com"})
        self.assertFalse(host_matches_preserved("notexample.com", p))
        self.assertFalse(host_matches_preserved("evilexample.com", p))

    def test_empty_preserved(self) -> None:
        self.assertFalse(host_matches_preserved("example.com", frozenset()))


class FooterLineHttpPreservedTests(unittest.TestCase):
    def test_bare_line(self) -> None:
        p = frozenset({"example.com"})
        self.assertTrue(footer_line_http_preserved("https://dl.example.com/x", p))
        self.assertFalse(footer_line_http_preserved("https://other.com/x", p))

    def test_markdown_line(self) -> None:
        p = frozenset({"example.com"})
        self.assertTrue(footer_line_http_preserved("[t](https://dl.example.com/z)", p))
        self.assertFalse(footer_line_http_preserved("[t](https://evil.com/z)", p))

    def test_empty_allowlist(self) -> None:
        p = frozenset()
        self.assertFalse(footer_line_http_preserved("https://example.com/", p))


if __name__ == "__main__":
    unittest.main()
