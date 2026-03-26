# Body-strip integration test asset

## `tickets.ndjson`

This file is a **manual copy** of Stage 2 output:

- **Source:** `server/data/processed/tickets.ndjson` (from `python -m training.zendesk to-ndjson …`)

Refresh when you need the corpus to reflect a newer Zendesk export:

```bash
cp server/data/processed/tickets.ndjson server/training/tests/assets/tickets.ndjson
```

## Requirements

Integration tests require **at least 3000** non-empty lines. If the file is missing or too short, tests **fail** with instructions to copy the source file above.

`test_post_strip_no_signature_markers_in_description_and_comments` **fails** if, **after** `apply_body_strip_to_record`, anything listed under **`_POST_STRIP_REMOVAL_TARGETS`** in [`test_body_strip_tickets_ndjson.py`](../test_body_strip_tickets_ndjson.py) is still present. That block documents removal targets (marketing `**` lines, tail salutations / Thanks+name patterns, Follow Us, footer links, etc.) — all are things we **want stripped**; a failing test means the stripper or the corpus needs updating. Tighten [`zendesk_body_strip.yaml`](../../../config/zendesk_body_strip.yaml) or refresh this NDJSON from a new Stage 2 run when tests fail.

Committing this file makes CI and other clones self-contained; it is large by design.
