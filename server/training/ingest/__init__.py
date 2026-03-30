"""training.ingest — per-comment normalization pipeline (Phase 1).

Public API re-exported here for convenient import::

    from training.ingest import (
        NormalizedComment,
        NormalizedTicket,
        NormalizerConfig,
        normalize_comment,
        normalize_ticket,
    )
"""

from training.ingest.normalize import (
    NormalizedComment,
    NormalizedTicket,
    NormalizerConfig,
    normalize_comment,
    normalize_ticket,
)

__all__ = [
    "NormalizedComment",
    "NormalizedTicket",
    "NormalizerConfig",
    "normalize_comment",
    "normalize_ticket",
]
