"""Build TRL ``SFTTrainer`` for Unsloth (CUDA) chat JSONL (``messages`` field).

Maps ``messages`` to a ``text`` column via the tokenizer chat template, then trains on
``text`` (``trl>=0.9`` ``SFTConfig.dataset_text_field``).
"""

from __future__ import annotations

from typing import Any

from training.train.chat_template_compat import apply_chat_template_with_thinking
from training.train.unsloth_compat import ensure_hf_tokenizer


def _plain_text_token_length(processing_or_tokenizer: Any, text: str) -> int:
    """Token count for a chat-templated string.

    Unsloth may return a ``ProcessorMixin`` (e.g. ``Qwen3VLProcessor``) from
    ``ensure_hf_tokenizer``: it has ``apply_chat_template`` but plain-text
    encoding lives on ``.tokenizer``. TRL tokenizes text the same way for SFT.
    """
    inner = getattr(processing_or_tokenizer, "tokenizer", None)
    if inner is not None and hasattr(inner, "encode"):
        return len(inner.encode(text))
    if hasattr(processing_or_tokenizer, "encode"):
        return len(processing_or_tokenizer.encode(text))
    raise TypeError(
        f"Cannot compute token length: {type(processing_or_tokenizer).__name__} "
        "has no .encode and no .tokenizer.encode"
    )


def filter_dataset_by_chat_token_length(
    dataset: Any,
    *,
    tokenizer: Any,
    field: str,
    max_seq_length: int,
    enable_thinking: bool = False,
) -> tuple[Any, int]:
    """Drop rows whose chat-templated token length exceeds ``max_seq_length``.

    Uses the same ``apply_chat_template`` + ``encode`` path as training (see
    ``_map_messages_to_text``). Callers must pass the HF tokenizer from
    ``ensure_hf_tokenizer`` so lengths match ``SFTTrainer`` tokenization.
    """

    n_before = len(dataset)

    def _keep(example: dict) -> bool:
        messages = example[field]
        text = apply_chat_template_with_thinking(
            tokenizer,
            messages,
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=enable_thinking,
        )
        return _plain_text_token_length(tokenizer, text) <= max_seq_length

    filtered = dataset.filter(_keep)
    skipped = n_before - len(filtered)
    return filtered, skipped


def _map_messages_to_text(
    dataset: Any,
    *,
    field: str,
    tokenizer: Any,
    enable_thinking: bool = False,
) -> Any:
    """Batched map: one formatted string per row (chat template, no generation prompt)."""

    def _batch(examples: dict) -> dict:
        col = examples[field]
        texts = [
            apply_chat_template_with_thinking(
                tokenizer,
                m,
                tokenize=False,
                add_generation_prompt=False,
                enable_thinking=enable_thinking,
            )
            for m in col
        ]
        return {"text": texts}

    cols = list(dataset.column_names)
    return dataset.map(_batch, batched=True, remove_columns=cols, load_from_cache_file=False)


def build_sft_trainer(
    *,
    model: Any,
    tokenizer: Any,
    model_name_for_tokenizer: str,
    train_dataset: Any,
    eval_dataset: Any,
    training_args_kwargs: dict,
    max_seq_length: int,
    dataset_text_field: str = "messages",
    enable_thinking: bool = False,
) -> Any:
    """Build ``SFTTrainer``. ``train_dataset`` / ``eval_dataset`` must already exclude
    any row whose chat-templated length exceeds ``max_seq_length`` (see
    ``filter_dataset_by_chat_token_length`` in ``sft.py``).
    """
    hf_tok = ensure_hf_tokenizer(model_name_for_tokenizer, tokenizer)
    from trl import SFTConfig, SFTTrainer

    train_ds = _map_messages_to_text(
        train_dataset,
        field=dataset_text_field,
        tokenizer=hf_tok,
        enable_thinking=enable_thinking,
    )
    eval_ds = (
        _map_messages_to_text(
            eval_dataset,
            field=dataset_text_field,
            tokenizer=hf_tok,
            enable_thinking=enable_thinking,
        )
        if eval_dataset is not None
        else None
    )

    sft_args = SFTConfig(
        **training_args_kwargs,
        max_length=max_seq_length,
        dataset_text_field="text",
        # Prefer padded batches: Unsloth can enable padding-free automatically; with FA2 unavailable
        # (Xformers path) the flattened batch + checkpointed backward can OOM on ~24GB at long context.
        packing=False,
        padding_free=False,
    )
    return SFTTrainer(
        model=model,
        processing_class=hf_tok,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        args=sft_args,
    )
