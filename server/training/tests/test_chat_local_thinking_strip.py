from __future__ import annotations

import unittest

from training.train.chat_local import _append_chat_system_extra
from training.train.hf_inference import (
    maybe_strip_thinking_for_display,
    strip_thinking_blocks,
)

_O = "\u003cthink\u003e"
_C = "\u003c/think\u003e"


class ChatLocalThinkingStripTests(unittest.TestCase):
    def test_strip_no_tags(self) -> None:
        self.assertEqual(strip_thinking_blocks("hello world"), "hello world")

    def test_strip_single_block(self) -> None:
        raw = f"before {_O}reason{_C} after"
        self.assertEqual(strip_thinking_blocks(raw), "before  after")

    def test_strip_multiple_blocks(self) -> None:
        raw = f"a {_O}1{_C} b {_O}2{_C} c"
        self.assertEqual(strip_thinking_blocks(raw), "a  b  c")

    def test_strip_multiline_block(self) -> None:
        raw = f"start{_O}\nline1\nline2{_C}end"
        self.assertEqual(strip_thinking_blocks(raw), "startend")

    def test_unclosed_open_not_stripped(self) -> None:
        raw = f"keep {_O} no close tag here"
        self.assertEqual(strip_thinking_blocks(raw), raw.strip())

    def test_maybe_strip_respects_enable_thinking(self) -> None:
        raw = f"{_O}secret{_C}visible"
        self.assertEqual(maybe_strip_thinking_for_display(raw, enable_thinking=True), raw)
        self.assertEqual(maybe_strip_thinking_for_display(raw, enable_thinking=False), "visible")

    def test_append_chat_system_extra_empty(self) -> None:
        self.assertEqual(_append_chat_system_extra("base", ""), "base")
        self.assertEqual(_append_chat_system_extra("base", "   "), "base")

    def test_append_chat_system_extra_merges(self) -> None:
        self.assertEqual(_append_chat_system_extra("base\n", "extra"), "base\n\nextra")


if __name__ == "__main__":
    unittest.main()
