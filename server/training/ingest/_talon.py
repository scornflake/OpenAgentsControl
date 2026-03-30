"""Talon-based quoted-reply and signature stripping for the ingest pipeline.

Step 2 of the per-comment pipeline.  Removes quoted historical replies (the
``> On … wrote:`` blocks common in email-sourced Zendesk tickets) and trailing
email signatures using Mailgun Talon.

Dependency notes
----------------
``talon`` requires ``cchardet`` and ``chardet`` at import time, but those
packages fail to build from source on many Linux environments.  This module
injects a thin compatibility shim backed by ``charset_normalizer`` (which *is*
available) before importing talon.  The shim exposes ``detect(bytes) -> dict``
which is the only cchardet/chardet API surface talon uses internally.

If talon is unavailable for any reason, ``strip_talon`` returns the input
unchanged and ``TALON_AVAILABLE`` is set to ``False`` so callers can log a
warning if desired.
"""

from __future__ import annotations

import logging
import sys
import types

logger = logging.getLogger(__name__)

TALON_AVAILABLE: bool = False

# ---------------------------------------------------------------------------
# Inject charset_normalizer shim before importing talon
# ---------------------------------------------------------------------------
def _inject_charset_shim() -> None:
    """Insert compatibility shims for cchardet and chardet using charset_normalizer."""
    try:
        from charset_normalizer import detect as _detect
    except ImportError:
        return

    for mod_name in ("cchardet", "chardet"):
        if mod_name not in sys.modules:
            shim = types.ModuleType(mod_name)
            shim.detect = _detect  # type: ignore[attr-defined]
            sys.modules[mod_name] = shim


def _try_load_talon() -> bool:
    _inject_charset_shim()
    try:
        import talon as _talon_mod

        _talon_mod.init()
        return True
    except Exception as exc:  # pragma: no cover
        logger.warning("talon unavailable (%s); quoted-reply stripping disabled.", exc)
        return False


TALON_AVAILABLE = _try_load_talon()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def strip_talon(text: str) -> str:
    """Remove quoted replies and email signatures from *text* using Talon.

    Uses ``talon.quotations.extract_from_plain`` which handles both:
    - Quoted-reply blocks (``> On … wrote:`` patterns).
    - Common email signatures (via heuristics + optional ML).

    Returns the original *text* unchanged if Talon is not available or if the
    input is empty.
    """
    if not TALON_AVAILABLE or not text:
        return text

    from talon import quotations  # local import; talon already initialised above

    result = quotations.extract_from_plain(text)
    # talon may return None for empty/degenerate inputs
    if result is None:
        return text
    return result
