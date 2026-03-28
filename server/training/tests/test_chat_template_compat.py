from __future__ import annotations

import unittest

from training.train.chat_template_compat import apply_chat_template_with_thinking


class _DirectTokenizer:
    def apply_chat_template(
        self,
        messages: list[dict[str, str]],
        *,
        tokenize: bool = False,
        add_generation_prompt: bool = False,
        enable_thinking: bool = False,
    ) -> str:
        suffix = "|thinking" if enable_thinking else "|plain"
        return "".join(str(m.get("content", "")) for m in messages) + suffix


class _KwargsTokenizer:
    def apply_chat_template(
        self,
        messages: list[dict[str, str]],
        *,
        tokenize: bool = False,
        add_generation_prompt: bool = False,
        chat_template_kwargs: dict[str, bool] | None = None,
    ) -> str:
        enabled = bool((chat_template_kwargs or {}).get("enable_thinking"))
        suffix = "|thinking" if enabled else "|plain"
        return "".join(str(m.get("content", "")) for m in messages) + suffix


class _PlainTokenizer:
    def apply_chat_template(
        self,
        messages: list[dict[str, str]],
        *,
        tokenize: bool = False,
        add_generation_prompt: bool = False,
    ) -> str:
        return "".join(str(m.get("content", "")) for m in messages) + "|plain"


class ChatTemplateCompatTests(unittest.TestCase):
    def test_direct_enable_thinking(self) -> None:
        tok = _DirectTokenizer()
        out = apply_chat_template_with_thinking(
            tok,
            [{"role": "user", "content": "hello"}],
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=True,
        )
        self.assertEqual(out, "hello|thinking")

    def test_chat_template_kwargs_enable_thinking(self) -> None:
        tok = _KwargsTokenizer()
        out = apply_chat_template_with_thinking(
            tok,
            [{"role": "user", "content": "hello"}],
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=True,
        )
        self.assertEqual(out, "hello|thinking")

    def test_plain_fallback_ignores_enable_thinking(self) -> None:
        tok = _PlainTokenizer()
        out = apply_chat_template_with_thinking(
            tok,
            [{"role": "user", "content": "hello"}],
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=True,
        )
        self.assertEqual(out, "hello|plain")


if __name__ == "__main__":
    unittest.main()
