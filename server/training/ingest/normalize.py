"""Per-comment normalizer — public API for the ingest pipeline (Phase 1).

Pipeline order (locked)
-----------------------
For **each** comment, in this order:

1. HTML strip — ``_html.strip_html`` (BeautifulSoup via ``strip_common``).
2. Talon — ``_talon.strip_talon``: removes quoted replies and email signatures.
3. Zendesk body strip — ``body_strip.strip_one_text`` with the project's
   ``zendesk_body_strip.yaml`` config; acts as a second-pass fallback after Talon.
4. PII redaction — ``_pii.redact_pii`` (Microsoft Presidio).
5. Normalization — for ``comment_index == 0`` only: prepend the ticket subject
   so the LLM sees "Subject: … \n\n<body>".

Conversation rule (spec line 25)
---------------------------------
``normalize_ticket`` builds the conversation from the ``comments`` list only.
It does **not** fall back to ``ticket.description`` if comments are absent or
empty.

Usage
-----
::

    from training.ingest import normalize_comment, normalize_ticket, NormalizerConfig

    # Default config (body strip loaded from default YAML, PII enabled, Talon enabled):
    cfg = NormalizerConfig()
    nc = normalize_comment(raw_body, comment_index=0,
                           ticket_subject_for_index_0_only="Help with login", cfg=cfg)

    # Normalize an entire Zendesk ticket dict:
    ticket = NormalizedTicket = normalize_ticket(ticket_dict, cfg=cfg)
    for comment in ticket.comments:
        print(comment.comment_index, comment.text)
"""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

from training.ingest._html import strip_html
from training.ingest._pii import DEFAULT_ENTITIES, redact_pii
from training.ingest._talon import strip_talon
from training.zendesk.body_strip import BodyStripConfig, load_body_strip_config, strip_one_text

_DEFAULT_BODY_STRIP_YAML = Path(__file__).resolve().parents[2] / "config" / "zendesk_body_strip.yaml"


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclasses.dataclass
class NormalizedComment:
    """A single comment after the full normalizer pipeline has been applied."""

    text: str
    comment_index: int


@dataclasses.dataclass
class NormalizedTicket:
    """A ticket whose comments have all been run through the normalizer pipeline."""

    comments: list[NormalizedComment]
    ticket_id: int | str | None = None


@dataclasses.dataclass
class NormalizerConfig:
    """Bundled configuration for the per-comment normalizer pipeline.

    All fields have sensible defaults so ``NormalizerConfig()`` works out of
    the box for production use.

    Parameters
    ----------
    strip_config:
        ``BodyStripConfig`` instance for the Zendesk body strip step.  Pass
        ``None`` to load from the default ``zendesk_body_strip.yaml`` on first
        use (lazy — avoids disk I/O at import time).
    enable_talon:
        Whether to run the Talon quoted-reply/signature step.  Disable in tests
        that only want to exercise the body strip or PII steps in isolation.
    enable_pii_redaction:
        Whether to run Presidio PII redaction.  Disable for fast unit tests
        that don't need (or can't load) the spaCy model.
    pii_entities:
        Tuple of Presidio entity type strings to detect and redact.
    """

    strip_config: BodyStripConfig | None = None
    enable_talon: bool = True
    enable_pii_redaction: bool = True
    pii_entities: tuple[str, ...] = DEFAULT_ENTITIES

    def resolved_strip_config(self) -> BodyStripConfig:
        """Return the body-strip config, loading the default YAML if needed."""
        if self.strip_config is None:
            return load_body_strip_config(_DEFAULT_BODY_STRIP_YAML)
        return self.strip_config


# ---------------------------------------------------------------------------
# Per-comment normalizer
# ---------------------------------------------------------------------------


def normalize_comment(
    raw_comment: str,
    *,
    comment_index: int,
    ticket_subject_for_index_0_only: str | None = None,
    cfg: NormalizerConfig | None = None,
) -> NormalizedComment:
    """Run the full per-comment pipeline and return a ``NormalizedComment``.

    Parameters
    ----------
    raw_comment:
        Raw comment body string (may contain HTML).
    comment_index:
        Zero-based index of this comment within the ticket's comment list.
    ticket_subject_for_index_0_only:
        Ticket subject string.  Only used when ``comment_index == 0``; ignored
        for all other indices.  Pass ``None`` (or omit) if not applicable.
    cfg:
        ``NormalizerConfig`` controlling which pipeline steps run.  Defaults to
        ``NormalizerConfig()`` (all steps enabled, default body strip config).

    Returns
    -------
    NormalizedComment
        Dataclass with ``text`` (fully normalised) and ``comment_index``.
    """
    if cfg is None:
        cfg = NormalizerConfig()

    text: str = raw_comment or ""

    # Step 1: HTML strip
    text = strip_html(text)

    # Step 2: Talon (quoted reply + signature stripping)
    if cfg.enable_talon:
        text = strip_talon(text)

    # Step 3: Zendesk body strip (fallback second pass after Talon)
    strip_cfg = cfg.resolved_strip_config()
    text = strip_one_text(text, strip_cfg)

    # Step 4: PII redaction
    if cfg.enable_pii_redaction:
        text = redact_pii(text, cfg.pii_entities)

    # Step 5: Normalization — prepend subject for the first comment only
    if comment_index == 0 and ticket_subject_for_index_0_only:
        subject = ticket_subject_for_index_0_only.strip()
        if subject:
            text = f"Subject: {subject}\n\n{text}" if text else f"Subject: {subject}"

    return NormalizedComment(text=text, comment_index=comment_index)


# ---------------------------------------------------------------------------
# Ticket-level normalizer
# ---------------------------------------------------------------------------


def normalize_ticket(
    ticket_dict: dict[str, Any],
    cfg: NormalizerConfig | None = None,
) -> NormalizedTicket:
    """Normalize all comments in *ticket_dict* through the per-comment pipeline.

    Conversation rule (spec line 25): this function uses ``comments`` **only**
    to build the conversation.  It does **not** fall back to
    ``ticket.description`` if the comments list is absent, empty, or has blank
    bodies.

    Parameters
    ----------
    ticket_dict:
        Zendesk ticket dict in the project's schema::

            {
                "ticket": {"id": 123, "subject": "...", "description": "..."},
                "comments": [{"body": "...", ...}, ...]
            }

    cfg:
        ``NormalizerConfig`` (defaults to ``NormalizerConfig()``).

    Returns
    -------
    NormalizedTicket
        Dataclass with ``ticket_id`` and a ``comments`` list of
        ``NormalizedComment`` objects — one per comment entry in
        ``ticket_dict["comments"]``.
    """
    if cfg is None:
        cfg = NormalizerConfig()

    ticket_meta = ticket_dict.get("ticket") or {}
    ticket_id = ticket_meta.get("id")
    subject: str = (ticket_meta.get("subject") or "").strip()

    raw_comments = ticket_dict.get("comments")
    if not isinstance(raw_comments, list):
        raw_comments = []

    normalized: list[NormalizedComment] = []
    for i, comment in enumerate(raw_comments):
        if not isinstance(comment, dict):
            continue
        body: str = comment.get("body") or ""
        nc = normalize_comment(
            body,
            comment_index=i,
            ticket_subject_for_index_0_only=subject if i == 0 else None,
            cfg=cfg,
        )
        normalized.append(nc)

    return NormalizedTicket(comments=normalized, ticket_id=ticket_id)
