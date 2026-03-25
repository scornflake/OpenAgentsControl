"""Helpers around Unsloth ``FastLanguageModel`` and configs TRL expects (CUDA)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

LoadPrecision = Literal["4bit", "bf16"]

_QWEN35_RE = re.compile(r"qwen3[._-]5")


def is_qwen35_model_id(model_id: str) -> bool:
    """True if ``model_id`` looks like a Qwen3.5 Hugging Face model (org/repo)."""
    return bool(_QWEN35_RE.search(model_id.lower()))


def unsloth_load_kwargs(load_precision: LoadPrecision) -> dict[str, Any]:
    """Keyword args for ``FastLanguageModel.from_pretrained`` (4-bit QLoRA vs bf16 LoRA load)."""
    if load_precision == "4bit":
        return {"load_in_4bit": True, "load_in_16bit": False}
    return {"load_in_4bit": False, "load_in_16bit": True}


def infer_default_load_precision(base_model: str) -> LoadPrecision:
    """When ``--precision`` is omitted: bf16 for Qwen3.5 (Unsloth recommendation), else 4-bit."""
    return "bf16" if is_qwen35_model_id(base_model) else "4bit"


def read_load_precision_from_training_run(training_run_path: Path) -> LoadPrecision | None:
    """Return stored ``load_precision`` if ``training_run.json`` is valid; else ``None``."""
    if not training_run_path.is_file():
        return None
    try:
        data = json.loads(training_run_path.read_text(encoding="utf-8"))
        v = data.get("load_precision")
        if v == "4bit" or v == "bf16":
            return v
    except (OSError, json.JSONDecodeError, TypeError):
        pass
    return None


def resolve_load_precision(
    explicit: str | None,
    *,
    base_model: str,
    prev_adapter_dir: Path | None,
) -> LoadPrecision:
    """Resolve final load precision: explicit flag wins; else continue manifest; else heuristic."""
    if explicit == "4bit" or explicit == "bf16":
        return explicit
    if prev_adapter_dir is not None:
        manifest = prev_adapter_dir.parent / "training_run.json"
        from_manifest = read_load_precision_from_training_run(manifest)
        if from_manifest is not None:
            return from_manifest
    return infer_default_load_precision(base_model)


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
