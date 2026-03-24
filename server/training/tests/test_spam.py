"""Tests for stage-2 skip filters (spam, merged duplicate tickets)."""

from __future__ import annotations

from training.zendesk.spam import (
    last_comment_is_merged_redirect,
    skip_reason_for_stored_export,
)


def test_merged_redirect_plain_last_comment() -> None:
    rec = {
        "ticket": {"id": 1, "subject": "x", "description": "y"},
        "comments": [
            {"id": 10, "body": "Hello"},
            {"id": 11, "body": "This request was closed and merged into request #999 \"Other\"."},
        ],
    }
    assert last_comment_is_merged_redirect(rec) is True
    assert skip_reason_for_stored_export(rec) == "merged_redirect"


def test_merged_redirect_html_wrapped_last_comment() -> None:
    rec = {
        "ticket": {"id": 1, "subject": "x", "description": "y"},
        "comments": [
            {
                "id": 11,
                "body": '<p>This request was closed and merged into request #109265 &quot;Purchase&quot;.</p>',
            },
        ],
    }
    assert last_comment_is_merged_redirect(rec) is True


def test_not_merged_when_last_is_inbound_merge_notice() -> None:
    """Survivor ticket: another request was merged *into* this one — different wording."""
    rec = {
        "ticket": {"id": 1, "subject": "x", "description": "y"},
        "comments": [
            {
                "id": 11,
                "body": 'Request #109264 "iPad app" was closed and merged into this request.',
            },
        ],
    }
    assert last_comment_is_merged_redirect(rec) is False
    assert skip_reason_for_stored_export(rec) is None


def test_empty_comments_not_merged() -> None:
    rec = {"ticket": {"id": 1, "subject": "x", "description": "y"}, "comments": []}
    assert last_comment_is_merged_redirect(rec) is False
