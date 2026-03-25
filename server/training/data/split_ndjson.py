"""Hash-based train/val/test assignment by ticket id (used by ``export-sft``)."""

from __future__ import annotations

import hashlib
from typing import Literal

SplitName = Literal["train", "val", "test"]


def assign_split(ticket_id: int, seed: str, train: float, val: float, test: float) -> SplitName:
    if abs(train + val + test - 1.0) > 1e-9:
        raise ValueError(f"ratios must sum to 1.0, got train={train} val={val} test={test}")
    h = hashlib.sha256(f"{seed}:{ticket_id}".encode()).digest()
    u = int.from_bytes(h[:8], "big") / float(2**64)
    if u < train:
        return "train"
    if u < train + val:
        return "val"
    return "test"
