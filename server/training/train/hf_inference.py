"""Shared HuggingFace causal LM helpers for chat and offline eval (merged-hf)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

# Qwen3.x merged chat_template.jinja splits assistant content on these literal tags.
_THINK_TAG_OPEN = "\u003cthink\u003e"
_THINK_TAG_CLOSE = "\u003c/think\u003e"
_THINK_BLOCK_RE = re.compile(
    re.escape(_THINK_TAG_OPEN) + r"[\s\S]*?" + re.escape(_THINK_TAG_CLOSE),
    re.DOTALL,
)


def strip_thinking_blocks(text: str) -> str:
    """Remove well-formed <think>…</think> spans only."""
    prev = None
    out = text
    while prev != out:
        prev = out
        out = _THINK_BLOCK_RE.sub("", out)
    return out.strip()


def maybe_strip_thinking_for_display(text: str, *, enable_thinking: bool) -> str:
    if enable_thinking:
        return text
    return strip_thinking_blocks(text)


def load_tokenizer_compat(model_dir: Path, *, tokenizer_cls: Any | None = None) -> Any:
    """Load tokenizer across transformers versions with/without fix_mistral_regex support."""
    if tokenizer_cls is None:
        from transformers import AutoTokenizer as tokenizer_cls
    try:
        return tokenizer_cls.from_pretrained(
            str(model_dir),
            trust_remote_code=True,
            fix_mistral_regex=True,
        )
    except TypeError as e:
        msg = str(e)
        if "fix_mistral_regex" in msg and (
            "multiple values for keyword argument" in msg
            or "unexpected keyword argument" in msg
        ):
            print(
                "hf_inference: tokenizer backend rejected fix_mistral_regex; retrying without it for compatibility.",
                file=sys.stderr,
            )
            return tokenizer_cls.from_pretrained(
                str(model_dir),
                trust_remote_code=True,
            )
        raise


def load_hf_model_and_tokenizer(model_dir: Path, *, label: str = "hf_inference") -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"{label}: loading {model_dir} ...", file=sys.stderr)
    tok = load_tokenizer_compat(model_dir, tokenizer_cls=AutoTokenizer)
    try:
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            load_in_4bit=True,
            device_map="auto",
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"{label}: 4-bit load failed ({e}); trying bfloat16 without quantisation ...", file=sys.stderr)
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
    if getattr(tok, "pad_token", None) is None:
        tok.pad_token = tok.eos_token
    return model, tok


def hf_generate(
    model: Any,
    tok: Any,
    inputs: dict[str, Any],
    *,
    max_new_tokens: int,
    temperature: float,
    repetition_penalty: float,
    top_p: float | None,
) -> Any:
    """Generate continuation tokens. ``temperature == 0`` uses greedy decoding."""
    import torch

    kwargs: dict[str, Any] = {
        **inputs,
        "max_new_tokens": max_new_tokens,
        "pad_token_id": tok.pad_token_id,
        "repetition_penalty": repetition_penalty,
    }
    if temperature <= 0.0:
        kwargs["do_sample"] = False
    else:
        kwargs["do_sample"] = True
        kwargs["temperature"] = temperature
        if top_p is not None:
            kwargs["top_p"] = top_p
    with torch.inference_mode():
        return model.generate(**kwargs)


def generate_reply_from_messages(
    *,
    model: Any,
    tok: Any,
    messages: list[dict[str, str]],
    max_new_tokens: int,
    temperature: float,
    enable_thinking: bool,
    repetition_penalty: float,
    top_p: float | None,
) -> str:
    from training.train.chat_template_compat import apply_chat_template_with_thinking

    prompt = apply_chat_template_with_thinking(
        tok,
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=enable_thinking,
    )
    inputs = tok(prompt, return_tensors="pt")
    dev = next(model.parameters()).device
    inputs = {k: v.to(dev) for k, v in inputs.items()}
    prompt_len = inputs["input_ids"].shape[1]
    out_ids = hf_generate(
        model,
        tok,
        inputs,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        repetition_penalty=repetition_penalty,
        top_p=top_p,
    )
    new_tokens = out_ids[0, prompt_len:]
    raw = tok.decode(new_tokens, skip_special_tokens=True).strip()
    return maybe_strip_thinking_for_display(raw, enable_thinking=enable_thinking)
