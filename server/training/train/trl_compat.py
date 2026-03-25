"""Build TRL ``SFTTrainer`` for Unsloth (CUDA) chat JSONL (``messages`` field).

Maps ``messages`` to a ``text`` column via the tokenizer chat template, then trains on
``text`` (``trl>=0.9`` ``SFTConfig.dataset_text_field``).
"""

from __future__ import annotations

from typing import Any

from training.train.unsloth_compat import ensure_hf_tokenizer


def _map_messages_to_text(
    dataset: Any,
    *,
    field: str,
    tokenizer: Any,
) -> Any:
    """Batched map: one formatted string per row (chat template, no generation prompt)."""

    def _batch(examples: dict) -> dict:
        col = examples[field]
        texts = [
            tokenizer.apply_chat_template(m, tokenize=False, add_generation_prompt=False)
            for m in col
        ]
        return {"text": texts}

    cols = list(dataset.column_names)
    return dataset.map(_batch, batched=True, remove_columns=cols)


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
) -> Any:
    hf_tok = ensure_hf_tokenizer(model_name_for_tokenizer, tokenizer)
    from trl import SFTConfig, SFTTrainer

    train_ds = _map_messages_to_text(train_dataset, field=dataset_text_field, tokenizer=hf_tok)
    eval_ds = (
        _map_messages_to_text(eval_dataset, field=dataset_text_field, tokenizer=hf_tok)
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
