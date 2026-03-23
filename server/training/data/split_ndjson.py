"""Stage 3: split stage-2 NDJSON into train, validation, and test shards."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Literal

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


def _validate_record(line: str, line_no: int) -> dict[str, Any]:
    if "\n" in line or "\r" in line:
        raise ValueError(f"line {line_no}: embedded newline in record")
    try:
        obj = json.loads(line)
    except json.JSONDecodeError as e:
        raise ValueError(f"line {line_no}: invalid JSON: {e}") from e
    if not isinstance(obj, dict):
        raise ValueError(f"line {line_no}: root must be a JSON object")
    ticket = obj.get("ticket")
    if not isinstance(ticket, dict):
        raise ValueError(f"line {line_no}: missing or invalid ticket object")
    tid = ticket.get("id")
    if type(tid) is not int:
        raise ValueError(f"line {line_no}: ticket.id must be an integer")
    return obj


def run_split_ndjson(
    *,
    input_path: Path,
    out_train: Path,
    out_val: Path,
    out_test: Path,
    seed: str,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
) -> int:
    if not input_path.is_file():
        print(f"data split: input not found: {input_path}", file=sys.stderr)
        return 1

    if abs(train_ratio + val_ratio + test_ratio - 1.0) > 1e-9:
        print(
            f"data split: train/val/test ratios must sum to 1.0, got "
            f"{train_ratio} + {val_ratio} + {test_ratio}",
            file=sys.stderr,
        )
        return 1

    raw_lines: list[str] = []
    seen_ids: set[int] = set()
    line_no = 0
    try:
        with input_path.open("r", encoding="utf-8", newline="\n") as fh:
            for raw in fh:
                line_no += 1
                raw = raw.rstrip("\n\r")
                if not raw.strip():
                    continue
                try:
                    rec = _validate_record(raw, line_no)
                except ValueError as e:
                    print(f"data split: abort {input_path}: {e}", file=sys.stderr)
                    return 1
                tid = rec["ticket"]["id"]
                if tid in seen_ids:
                    print(
                        f"data split: abort line {line_no}: duplicate ticket id {tid}",
                        file=sys.stderr,
                    )
                    return 1
                seen_ids.add(tid)
                raw_lines.append(raw)
    except OSError as e:
        print(f"data split: abort reading {input_path}: {e}", file=sys.stderr)
        return 1

    if not raw_lines:
        print(f"data split: abort: no records in {input_path}", file=sys.stderr)
        return 1

    buckets: dict[SplitName, list[str]] = {"train": [], "val": [], "test": []}
    for raw in raw_lines:
        obj = json.loads(raw)
        tid = obj["ticket"]["id"]
        name = assign_split(tid, seed, train_ratio, val_ratio, test_ratio)
        buckets[name].append(raw)

    out_map: dict[SplitName, Path] = {
        "train": out_train,
        "val": out_val,
        "test": out_test,
    }

    for name, path in out_map.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            suffix=f".{name}.ndjson.tmp",
            prefix="split_",
            dir=str(path.parent),
            text=True,
        )
        tmp_p = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out_fh:
                for raw in buckets[name]:
                    out_fh.write(raw)
                    out_fh.write("\n")
            os.replace(tmp_p, path)
        except OSError as e:
            print(f"data split: abort writing {path}: {e}", file=sys.stderr)
            return 1
        finally:
            if tmp_p.exists():
                try:
                    tmp_p.unlink()
                except OSError:
                    pass

    print(
        "data split: "
        f"train={len(buckets['train'])} -> {out_train}; "
        f"val={len(buckets['val'])} -> {out_val}; "
        f"test={len(buckets['test'])} -> {out_test}; "
        f"seed={seed!r}"
    )
    return 0
