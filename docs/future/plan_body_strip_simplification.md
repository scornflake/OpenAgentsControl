# Future plan: body strip pipeline simplification (deferred refactor §7)

## Goal

Evaluate whether `training.zendesk.body_strip` multi-pass signature/trailer logic can be **simplified** without losing quality on real Zendesk threads.

## Current behavior

`strip_one_text` chains delimiter-based signatures, line-start trailers, substring trailers, and multiple tail passes (`body_strip.py`). This is tuned for real footers and email-style signatures.

## Proposed directions

1. **Metrics:** Sample before/after strip stats (length delta, failure cases) on a held-out ticket set.
2. **Alternatives:** Compare to lighter approaches (e.g. library heuristics, fewer passes, single-pass regex) on the same corpus.
3. **Config:** If simplification wins, collapse YAML knobs that become redundant.

## Risks

Over-simplifying can leave signatures in training targets or remove content incorrectly—validate with human spot-checks on edge tickets (long threads, HTML-heavy bodies).

## Out of scope for the main training refactor

Deferred until there is bandwidth for data-quality evaluation.
