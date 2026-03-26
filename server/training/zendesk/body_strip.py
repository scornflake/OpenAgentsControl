from __future__ import annotations

"""Stage-2 body and comment text stripping (schema v2).

``strip_one_text`` and ``strip_one_text_with_events`` normalize HTML breaks, apply the
declarative pipeline (signatures, marketing lines, footer cuts, salutation/thanks tails),
and are shared entry points for ``to_ndjson`` / export. Use ``load_body_strip_config`` for
YAML-backed rules. ``apply_body_strip_to_record`` runs the same logic on ``ticket.description``
and each ``comments[].body``.
"""

from typing import Any, Callable

from training.zendesk.strip_config import (
    BodyStripConfig,
    SignatureStripConfig,
    load_body_strip_config,
)
from training.zendesk.strip_pipeline import strip_pipeline_run, strip_pipeline_run_with_events

# Re-export for callers that imported from body_strip.
__all__ = [
    "BodyStripConfig",
    "SignatureStripConfig",
    "apply_body_strip_to_record",
    "load_body_strip_config",
    "strip_one_text",
    "strip_one_text_with_events",
]

# ``load_body_strip_config`` lives in ``strip_config``; imported for re-export above.


def strip_one_text(text: str, cfg: BodyStripConfig) -> str:
    return strip_pipeline_run(text, cfg)


def strip_one_text_with_events(
    text: str,
    cfg: BodyStripConfig,
    events: list[tuple[str, str]],
) -> tuple[str, list[tuple[str, str]]]:
    return strip_pipeline_run_with_events(text, cfg, events)


def apply_body_strip_to_record(
    obj: dict[str, Any],
    cfg: BodyStripConfig,
    *,
    ticket_id: int,
    verbose_emit: Callable[[int, str, str, str], None] | None = None,
) -> None:
    """Mutate projected record: ticket.description and comments[].body when present."""
    if not cfg.enabled:
        return

    ticket = obj.get("ticket")
    if isinstance(ticket, dict):
        desc = ticket.get("description")
        if isinstance(desc, str):
            ev: list[tuple[str, str]] = []
            new_desc, ev = strip_one_text_with_events(desc, cfg, ev)
            ticket["description"] = new_desc
            if verbose_emit:
                for kind, detail in ev:
                    verbose_emit(ticket_id, "ticket.description", kind, detail)

    comments = obj.get("comments")
    if not isinstance(comments, list):
        return

    for i, c in enumerate(comments):
        if not isinstance(c, dict):
            continue
        body = c.get("body")
        if not isinstance(body, str):
            continue
        ev = []
        new_body, ev = strip_one_text_with_events(body, cfg, ev)
        c["body"] = new_body
        if verbose_emit:
            for kind, detail in ev:
                verbose_emit(ticket_id, f"comments[{i}].body", kind, detail)
