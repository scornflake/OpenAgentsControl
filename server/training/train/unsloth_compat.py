"""Helpers around Unsloth ``FastLanguageModel`` and configs TRL expects (CUDA).

``BaseLoadMode`` values describe **base weight load** (4-bit quantized vs non-quantized float path), not
Hugging Face ``TrainingArguments`` mixed precision (bf16/fp16 AMP). The value ``non_quantized`` is the
non–4-bit branch (``load_in_16bit=True`` in Unsloth); actual trainer AMP follows ``config_use_bfloat16``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

# 4bit = NF4 quantized base; non_quantized = non–4-bit float load (not a torch dtype guarantee).
BaseLoadMode = Literal["4bit", "non_quantized"]

_QWEN35_RE = re.compile(r"qwen3[._-]5")


def is_qwen35_model_id(model_id: str) -> bool:
    """True if ``model_id`` looks like a Qwen3.5 Hugging Face model (org/repo)."""
    return bool(_QWEN35_RE.search(model_id.lower()))


def unsloth_load_kwargs(base_load_mode: BaseLoadMode) -> dict[str, Any]:
    """Keyword args for ``FastLanguageModel.from_pretrained``: 4-bit QLoRA vs non-quantized float load."""
    if base_load_mode == "4bit":
        return {"load_in_4bit": True, "load_in_16bit": False}
    return {"load_in_4bit": False, "load_in_16bit": True}


def infer_default_base_load_mode(base_model: str) -> BaseLoadMode:
    """When ``--base-load`` is omitted: non–4-bit load for Qwen3.5, else 4-bit.

    Rule table with examples: ``docs/training/qwen_models.md`` (Default base_load_mode when omitted).
    """
    return "non_quantized" if is_qwen35_model_id(base_model) else "4bit"


def read_base_load_mode_from_training_run(training_run_path: Path) -> BaseLoadMode | None:
    """Return stored ``base_load_mode`` if ``training_run.json`` is valid; else ``None``.

    Raises ``ValueError`` if the file contains obsolete ``load_precision`` (or other stale keys) without
    a valid ``base_load_mode``.
    """
    if not training_run_path.is_file():
        return None
    try:
        data = json.loads(training_run_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return None
    v = data.get("base_load_mode")
    if v == "4bit" or v == "non_quantized":
        return v
    if data.get("load_precision") is not None:
        raise ValueError(
            f"{training_run_path}: obsolete key 'load_precision'; use 'base_load_mode' "
            f"(4bit|non_quantized). Regenerate artifacts or edit training_run.json."
        )
    return None


def resolve_base_load_mode(
    explicit: str | None,
    *,
    base_model: str,
    prev_adapter_dir: Path | None,
) -> BaseLoadMode:
    """Resolve base load mode: explicit ``--base-load`` wins; else continue manifest; else heuristic."""
    if explicit == "4bit" or explicit == "non_quantized":
        return explicit
    if prev_adapter_dir is not None:
        manifest = prev_adapter_dir.parent / "training_run.json"
        from_manifest = read_base_load_mode_from_training_run(manifest)
        if from_manifest is not None:
            return from_manifest
    return infer_default_base_load_mode(base_model)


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
