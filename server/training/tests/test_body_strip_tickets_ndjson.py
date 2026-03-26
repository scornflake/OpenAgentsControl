"""Integration tests: body strip against committed `assets/tickets.ndjson`.

Fails fast (AssertionError) if the asset is missing or has fewer than 3000 non-empty lines.

Post-strip rules are enforced by ``violations_post_strip`` in ``strip_violations`` (single source
with ``zendesk_body_strip.yaml``).
"""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from training.zendesk.body_strip import (
    BodyStripConfig,
    apply_body_strip_to_record,
    load_body_strip_config,
    strip_one_text,
)
from training.zendesk.fields_config import ProjectionError, validate_line_roundtrip
from training.zendesk.strip_violations import violations_post_strip

_HERE = Path(__file__).resolve().parent
_ASSET = _HERE / "assets" / "tickets.ndjson"
_BODY_STRIP_CONFIG = _HERE.parents[1] / "config" / "zendesk_body_strip.yaml"

_MIN_NONEMPTY_LINES = 3000

_FAIL_COPY_MSG = (
    "Copy server/data/processed/tickets.ndjson to "
    "server/training/tests/assets/tickets.ndjson "
    f"(must be at least {_MIN_NONEMPTY_LINES} non-empty lines)."
)


def _count_nonempty_lines(path: Path) -> int:
    n = 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                n += 1
    return n


def _ticket_id_from_record(obj: dict) -> int:
    t = obj.get("ticket")
    if isinstance(t, dict) and type(t.get("id")) is int:
        return t["id"]
    return -1


def _iter_nonempty_ndjson_lines(path: Path):
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            yield line_no, line


def _assert_post_strip_text_clean(tc: unittest.TestCase, text: str, ctx: str, cfg: BodyStripConfig) -> None:
    bad = violations_post_strip(text, cfg.violations)
    if bad:
        tc.fail(f"{ctx}: " + "; ".join(bad))


class BodyStripTicketsNdjsonTests(unittest.TestCase):
    cfg: BodyStripConfig
    asset_path: Path

    @classmethod
    def setUpClass(cls) -> None:
        cls.asset_path = _ASSET
        if not cls.asset_path.is_file():
            raise AssertionError(_FAIL_COPY_MSG)
        nlines = _count_nonempty_lines(cls.asset_path)
        if nlines < _MIN_NONEMPTY_LINES:
            raise AssertionError(f"{_FAIL_COPY_MSG} (found {nlines} non-empty lines)")
        cls.cfg = load_body_strip_config(_BODY_STRIP_CONFIG)

    def test_strip_one_text_per_ticket_description_then_comments_in_order(self) -> None:
        """For each ticket: run strip_one_text on description, then each comment body in index order."""
        for line_no, raw in _iter_nonempty_ndjson_lines(self.asset_path):
            with self.subTest(line=line_no):
                obj = json.loads(raw)
                self.assertIsInstance(obj, dict)
                tid = _ticket_id_from_record(obj)
                ticket = obj.get("ticket")
                if isinstance(ticket, dict):
                    desc = ticket.get("description")
                    if isinstance(desc, str):
                        once = strip_one_text(desc, self.cfg)
                        self.assertIsInstance(once, str, msg=f"ticket_id={tid} field=ticket.description line={line_no}")
                comments = obj.get("comments")
                if isinstance(comments, list):
                    for i, c in enumerate(comments):
                        if not isinstance(c, dict):
                            continue
                        body = c.get("body")
                        if not isinstance(body, str):
                            continue
                        with self.subTest(line=line_no, ticket_id=tid, comment_index=i):
                            once = strip_one_text(body, self.cfg)
                            self.assertIsInstance(once, str, msg=f"ticket_id={tid} field=comments[{i}].body line={line_no}")

    def test_apply_body_strip_roundtrip_compact_json_line(self) -> None:
        """Deep copy each record, apply_body_strip_to_record, serialize like Stage 2, validate_line_roundtrip."""
        for line_no, raw in _iter_nonempty_ndjson_lines(self.asset_path):
            with self.subTest(line=line_no):
                obj = json.loads(raw)
                self.assertIsInstance(obj, dict)
                rec = copy.deepcopy(obj)
                tid = _ticket_id_from_record(rec)
                apply_body_strip_to_record(rec, self.cfg, ticket_id=tid)
                line_out = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
                try:
                    validate_line_roundtrip(line_out)
                except ProjectionError as e:
                    self.fail(f"line={line_no} ticket_id={tid}: {e}")

    def test_temp_ndjson_mirror_validates_every_line(self) -> None:
        """Write processed lines to a temp file and re-validate (mirrors Stage 2 output)."""
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "out.ndjson"
            with out_path.open("w", encoding="utf-8", newline="\n") as fh:
                for line_no, raw in _iter_nonempty_ndjson_lines(self.asset_path):
                    obj = json.loads(raw)
                    self.assertIsInstance(obj, dict)
                    rec = copy.deepcopy(obj)
                    tid = _ticket_id_from_record(rec)
                    apply_body_strip_to_record(rec, self.cfg, ticket_id=tid)
                    line_out = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
                    validate_line_roundtrip(line_out)
                    fh.write(line_out)
                    fh.write("\n")
            with out_path.open(encoding="utf-8") as fh:
                for line_no, line in enumerate(fh, 1):
                    line = line.rstrip("\n")
                    if not line:
                        continue
                    with self.subTest(temp_line=line_no):
                        validate_line_roundtrip(line)

    def test_post_strip_no_signature_markers_in_description_and_comments(self) -> None:
        """After apply_body_strip, FAIL if violations_post_strip reports any remaining removal targets."""
        for line_no, raw in _iter_nonempty_ndjson_lines(self.asset_path):
            obj = json.loads(raw)
            self.assertIsInstance(obj, dict)
            rec = copy.deepcopy(obj)
            tid = _ticket_id_from_record(rec)
            apply_body_strip_to_record(rec, self.cfg, ticket_id=tid)
            ticket = rec.get("ticket")
            if isinstance(ticket, dict):
                desc = ticket.get("description")
                if isinstance(desc, str):
                    with self.subTest(line=line_no, ticket_id=tid, field="ticket.description"):
                        _assert_post_strip_text_clean(
                            self,
                            desc,
                            f"ndjson line={line_no} ticket_id={tid} ticket.description",
                            self.cfg,
                        )
            comments = rec.get("comments")
            if isinstance(comments, list):
                for i, c in enumerate(comments):
                    if not isinstance(c, dict):
                        continue
                    body = c.get("body")
                    if not isinstance(body, str):
                        continue
                    with self.subTest(line=line_no, ticket_id=tid, field=f"comments[{i}].body"):
                        _assert_post_strip_text_clean(
                            self,
                            body,
                            f"ndjson line={line_no} ticket_id={tid} comments[{i}].body",
                            self.cfg,
                        )


if __name__ == "__main__":
    unittest.main()
