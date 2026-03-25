"""Build TRL ``SFTTrainer`` for Unsloth (CUDA) chat JSONL (``messages`` field).

Uses ``SFTConfig`` + ``processing_class`` + ``formatting_func`` (``trl>=0.9``).
"""

from __future__ import annotations

from typing import Any

from training.train.unsloth_compat import ensure_hf_tokenizer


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

    # Unsloth requires an explicit formatting_func when the dataset field is a list of
    # message dicts (chat format). Apply the tokenizer's chat template here so Unsloth
    # receives fully-formatted strings rather than raw dicts.
    # NOTE: Unsloth probes with a single example (next(iter(dataset))), so examples[field]
    # is a bare message list in that case; during batch mapping it's a list-of-lists.
    _field = dataset_text_field

    def formatting_func(examples: dict) -> list[str]:
        msgs = examples[_field]
        if msgs and isinstance(msgs[0], dict):
            return [hf_tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)]
        return [
            hf_tok.apply_chat_template(m, tokenize=False, add_generation_prompt=False)
            for m in msgs
        ]

    sft_args = SFTConfig(
        **training_args_kwargs,
        max_length=max_seq_length,
    )
    return SFTTrainer(
        model=model,
        processing_class=hf_tok,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        args=sft_args,
        formatting_func=formatting_func,
    )
