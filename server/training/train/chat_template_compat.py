"""Compatibility wrapper for tokenizer ``apply_chat_template`` options."""

from __future__ import annotations

from typing import Any


def _call_plain(
    tokenizer: Any,
    messages: list[dict[str, Any]],
    *,
    tokenize: bool,
    add_generation_prompt: bool,
) -> Any:
    return tokenizer.apply_chat_template(
        messages,
        tokenize=tokenize,
        add_generation_prompt=add_generation_prompt,
    )


def _call_direct(
    tokenizer: Any,
    messages: list[dict[str, Any]],
    *,
    tokenize: bool,
    add_generation_prompt: bool,
    enable_thinking: bool,
) -> Any:
    return tokenizer.apply_chat_template(
        messages,
        tokenize=tokenize,
        add_generation_prompt=add_generation_prompt,
        enable_thinking=enable_thinking,
        chat_template_kwargs={"enable_thinking": enable_thinking},  # extra safety
    )


def apply_chat_template_with_thinking(
    tokenizer: Any,
    messages: list[dict[str, Any]],
    *,
    tokenize: bool,
    add_generation_prompt: bool,
    enable_thinking: bool,
) -> Any:
    try:
        return _call_direct(
            tokenizer,
            messages,
            tokenize=tokenize,
            add_generation_prompt=add_generation_prompt,
            enable_thinking=enable_thinking,
        )
    except TypeError:
        return _call_plain(
            tokenizer,
            messages,
            tokenize=tokenize,
            add_generation_prompt=add_generation_prompt,
        )
