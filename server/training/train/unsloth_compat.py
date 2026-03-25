"""Helpers around Unsloth ``FastLanguageModel`` and configs TRL expects (CUDA)."""

from __future__ import annotations

from typing import Any


def config_use_bfloat16(config: object) -> bool:
    """Infer bf16 training from ``PretrainedConfig`` (or a rare plain dict)."""
    if isinstance(config, dict):
        if config.get("use_bfloat16"):
            return True
        td = config.get("torch_dtype")
        return td is not None and "bfloat16" in str(td).lower()
    if getattr(config, "use_bfloat16", False):
        return True
    td = getattr(config, "torch_dtype", None)
    return td is not None and "bfloat16" in str(td).lower()


def ensure_hf_like_model_config(model: Any) -> None:
    """Ensure TRL can read ``model.config`` (HF object or dict-shaped compat)."""
    cfg = getattr(model, "config", None)
    if cfg is None:
        return
    if not isinstance(cfg, dict):
        if getattr(cfg, "_attn_implementation", None) is None and getattr(cfg, "attn_implementation", None) is not None:
            try:
                cfg._attn_implementation = cfg.attn_implementation  # type: ignore[attr-defined]
            except Exception:
                pass
        return

    obj: Any = type("_HFCompatConfig", (), {})()
    for k, v in cfg.items():
        if isinstance(k, str) and k.isidentifier():
            setattr(obj, k, v)
    if not hasattr(obj, "_attn_implementation"):
        obj._attn_implementation = cfg.get("_attn_implementation") or cfg.get("attn_implementation")
    if not hasattr(obj, "output_router_logits"):
        obj.output_router_logits = bool(cfg.get("output_router_logits", False))
    model.config = obj


def ensure_hf_tokenizer(model_name: str, tokenizer: Any) -> Any:
    """Return a Hugging Face tokenizer suitable for TRL ``processing_class``."""
    from transformers import AutoTokenizer, PreTrainedTokenizerBase
    from transformers.processing_utils import ProcessorMixin

    if isinstance(tokenizer, (PreTrainedTokenizerBase, ProcessorMixin)):
        return tokenizer
    return AutoTokenizer.from_pretrained(model_name)


def fast_language_model() -> Any:
    """``FastLanguageModel`` from Unsloth (CUDA). Requires ``unsloth`` installed."""
    from unsloth import FastLanguageModel

    return FastLanguageModel
