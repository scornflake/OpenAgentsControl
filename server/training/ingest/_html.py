"""HTML-to-plain-text stripping for the ingest normalizer pipeline.

This is step 1 of the per-comment pipeline: it must run before Talon or any
other text-level step so that all downstream operations receive plain text.

Implementation delegates to ``training.zendesk.strip_common.normalize_text``
which already performs the full BeautifulSoup + entity decoding + CRLF
normalization pass that the existing strip pipeline relies on.
"""

from __future__ import annotations

from training.zendesk.strip_common import normalize_text


def strip_html(text: str) -> str:
    """Convert an HTML (or mixed HTML/plain) comment body to plain text.

    Steps performed (via ``normalize_text``):
    - CRLF → LF normalisation.
    - ``<br>`` / ``<br/>`` → newline.
    - BOM removal.
    - HTML entity decoding (``&amp;``, ``&nbsp;``, numeric refs, …).
    - BeautifulSoup ``html.parser`` tag stripping (script/style removed, block
      boundaries become newlines).
    - Second HTML entity decode pass for double-encoded entities.

    Plain text inputs are returned with only whitespace normalisation applied;
    no BeautifulSoup parse overhead if no ``<`` is present.
    """
    if not text:
        return text
    return normalize_text(text)
