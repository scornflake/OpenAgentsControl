"""Compatibility wrapper for tokenizer ``apply_chat_template`` options."""

from __future__ import annotations

import inspect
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
    )


def _call_kwargs(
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
        chat_template_kwargs={"enable_thinking": enable_thinking},
    )


def _detect_thinking_strategy(tokenizer: Any) -> str:
    """Best-effort one-time detection for thinking-capable chat templates."""
    method = getattr(tokenizer, "apply_chat_template", None)
    if method is None:
        return "plain"

    try:
        sig = inspect.signature(method)
    except (TypeError, ValueError):
        sig = None

    if sig is not None:
        params = sig.parameters
        if "enable_thinking" in params:
            return "direct"
        if "chat_template_kwargs" in params:
            return "kwargs"

    probe_messages = [{"role": "user", "content": "probe"}]
    try:
        _call_direct(
            tokenizer,
            probe_messages,
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=False,
        )
        return "direct"
    except TypeError:
        pass
    except Exception:
        # The tokenizer accepted the flag but template rendering failed for another reason.
        return "direct"

    try:
        _call_kwargs(
            tokenizer,
            probe_messages,
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=False,
        )
        return "kwargs"
    except TypeError:
        return "plain"
    except Exception:
        return "kwargs"


def apply_chat_template_with_thinking(
    tokenizer: Any,
    messages: list[dict[str, Any]],
    *,
    tokenize: bool,
    add_generation_prompt: bool,
    enable_thinking: bool,
) -> Any:
    strategy = getattr(tokenizer, "_support_trainer_chat_template_thinking_strategy", None)
    if not isinstance(strategy, str):
        strategy = _detect_thinking_strategy(tokenizer)
        try:
            setattr(tokenizer, "_support_trainer_chat_template_thinking_strategy", strategy)
        except Exception:
            pass

    if strategy == "direct":
        return _call_direct(
            tokenizer,
            messages,
            tokenize=tokenize,
            add_generation_prompt=add_generation_prompt,
            enable_thinking=enable_thinking,
        )
    if strategy == "kwargs":
        return _call_kwargs(
            tokenizer,
            messages,
            tokenize=tokenize,
            add_generation_prompt=add_generation_prompt,
            enable_thinking=enable_thinking,
        )
    return _call_plain(
        tokenizer,
        messages,
        tokenize=tokenize,
        add_generation_prompt=add_generation_prompt,
    )
