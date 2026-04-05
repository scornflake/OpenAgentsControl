from __future__ import annotations

"""Stage-2 body and comment text stripping (schema v2).

``strip_one_text`` and ``strip_one_text_with_events`` normalize text (HTML-ish bodies via
BeautifulSoup to plain text, then diagnostic / crash dumps in ``strip_diagnostics``), optional
Zendesk follow-up boilerplate, reply-header tails, then the declarative pipeline (signatures, marketing lines,
footer cuts, salutation/thanks tails). Shared entry points for ``to_ndjson`` / export.
``apply_body_strip_to_record`` runs the same on ``ticket.description`` and ``comments[].body``,
and can clear crash-only or CSAT-survey ``ticket.subject`` lines per config.
"""

from typing import Any, Callable

from training.zendesk.strip_common import normalize_text
from training.zendesk.strip_config import (
    BodyStripConfig,
    BoilerplateStripConfig,
    DiagnosticsStripConfig,
    ForwardedStripConfig,
    NoiseStripConfig,
    ReplyHeaderStripConfig,
    SignatureStripConfig,
    load_body_strip_config,
)
from training.zendesk.strip_diagnostics import (
    strip_crash_subject_line,
    strip_csat_subject_line,
    strip_diagnostic_noise,
)
from training.zendesk.strip_pipeline import (
    strip_pipeline_run,
    strip_pipeline_run_with_events,
)

# Re-export for callers that imported from body_strip.
__all__ = [
    "BoilerplateStripConfig",
    "BodyStripConfig",
    "DiagnosticsStripConfig",
    "ForwardedStripConfig",
    "NoiseStripConfig",
    "ReplyHeaderStripConfig",
    "SignatureStripConfig",
    "apply_body_strip_to_record",
    "load_body_strip_config",
    "strip_one_text",
    "strip_one_text_with_events",
    "ticket_has_diagnostic_or_crash_noise",
]


def _field_has_diagnostic_noise(text: str, diag: DiagnosticsStripConfig) -> bool:
    n = normalize_text(text)
    _out, ev = strip_diagnostic_noise(n, diag)
    return bool(ev)


def ticket_has_diagnostic_or_crash_noise(
    obj: dict[str, Any], cfg: BodyStripConfig
) -> bool:
    """True if existing diagnostic/crash detectors would strip something (subject or body fields).

    Used by Stage 2 (and any tool that still projects tickets for labeling) to omit entire tickets when ``diagnostics.drop_ticket_if_detected``
    is set. No-op when body strip or diagnostics is disabled.
    """
    if (
        not cfg.enabled
        or not cfg.diagnostics.enabled
        or not cfg.diagnostics.drop_ticket_if_detected
    ):
        return False

    d = cfg.diagnostics
    ticket = obj.get("ticket")
    if isinstance(ticket, dict):
        subj = ticket.get("subject")
        if isinstance(subj, str) and subj.strip():
            s1 = strip_crash_subject_line(subj, d)
            s2 = strip_csat_subject_line(s1, d)
            if s2 != subj:
                return True

        desc = ticket.get("description")
        if isinstance(desc, str) and _field_has_diagnostic_noise(desc, d):
            return True

    comments = obj.get("comments")
    if isinstance(comments, list):
        for c in comments:
            if not isinstance(c, dict):
                continue
            body = c.get("body")
            if isinstance(body, str) and _field_has_diagnostic_noise(body, d):
                return True
    return False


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
        subj = ticket.get("subject")
        if isinstance(subj, str):
            s0 = subj
            s1 = strip_crash_subject_line(s0, cfg.diagnostics)
            s2 = strip_csat_subject_line(s1, cfg.diagnostics)
            if s2 != s0:
                ticket["subject"] = s2
                if verbose_emit:
                    if s1 != s0:
                        verbose_emit(
                            ticket_id, "ticket.subject", "diagnostic", "crash_subject"
                        )
                    if s2 != s1:
                        verbose_emit(
                            ticket_id, "ticket.subject", "diagnostic", "csat_subject"
                        )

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
