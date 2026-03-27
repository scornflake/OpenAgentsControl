"""Prompt when SFT train split loses more than 8% of rows to max_seq filtering."""

from __future__ import annotations

import os
import sys

# Set to 1 / yes / true to proceed without an interactive prompt when drop rate > 8%.
LARGE_TRAIN_DROP_ENV = "SFT_CONTINUE_LARGE_DROP"

_LARGE_DROP_OK = frozenset({"1", "yes", "true"})


def maybe_prompt_large_train_drop(
    *,
    skipped_train: int,
    train_rows_before: int,
    max_seq: int,
) -> None:
    """Exit or prompt if ``skipped_train / train_rows_before`` > 8%."""
    if train_rows_before <= 0:
        return
    rate = skipped_train / train_rows_before
    if rate <= 0.08:
        return

    pct = 100.0 * rate
    print(
        f"SFT: dropping {skipped_train}/{train_rows_before} training examples "
        f"({pct:.1f}%) longer than max_seq={max_seq} tokens.",
        file=sys.stderr,
    )
    env_val = os.environ.get(LARGE_TRAIN_DROP_ENV, "").strip().lower()
    if env_val in _LARGE_DROP_OK:
        return
    if not sys.stdin.isatty():
        print(
            f"SFT: train drop rate exceeds 8%. Set {LARGE_TRAIN_DROP_ENV}=1 to continue "
            "(non-interactive), or run in a terminal and confirm.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    try:
        answer = input("Continue training? [y/N] ")
    except EOFError:
        print(file=sys.stderr)
        raise SystemExit(1) from None
    if answer.strip().lower() not in ("y", "yes"):
        raise SystemExit(1)
