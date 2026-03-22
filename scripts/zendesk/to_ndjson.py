from __future__ import annotations

import argparse

# When implemented: load each raw_zendesk JSON, skip if
# scripts.zendesk.spam.should_skip_stored_export(record) (same rules as pull).


def run_to_ndjson(args: argparse.Namespace) -> int:
    print(
        "to-ndjson: not implemented yet. "
        f"Would read from {args.data_dir!r} and write NDJSON to {args.output!r}."
    )
    return 1
