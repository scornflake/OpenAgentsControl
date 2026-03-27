"""Tests for SFT max_seq filtering and large-drop prompt."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from datasets import Dataset

from training.train.sft_large_drop import LARGE_TRAIN_DROP_ENV, maybe_prompt_large_train_drop
from training.train.trl_compat import filter_dataset_by_chat_token_length


class _FakeTokenizer:
    """Token length = len(chat-templated string)."""

    def apply_chat_template(
        self,
        messages: list,
        *,
        tokenize: bool = False,
        add_generation_prompt: bool = False,
    ) -> str:
        return "".join(m.get("content", "") for m in messages)

    def encode(self, text: str) -> list[int]:
        return list(range(len(text)))


class _FakeProcessor:
    """Mimics HF ProcessorMixin: template on self, encode on .tokenizer."""

    def __init__(self, inner: _FakeTokenizer) -> None:
        self.tokenizer = inner

    def apply_chat_template(
        self,
        messages: list,
        *,
        tokenize: bool = False,
        add_generation_prompt: bool = False,
    ) -> str:
        return self.tokenizer.apply_chat_template(
            messages,
            tokenize=tokenize,
            add_generation_prompt=add_generation_prompt,
        )


def test_filter_dataset_by_chat_token_length_keeps_short_drops_long() -> None:
    tok = _FakeTokenizer()
    ds = Dataset.from_dict(
        {
            "messages": [
                [{"role": "user", "content": "ab"}],
                [{"role": "user", "content": "x" * 100}],
            ]
        }
    )
    out, skipped = filter_dataset_by_chat_token_length(
        ds,
        tokenizer=tok,
        field="messages",
        max_seq_length=50,
    )
    assert len(out) == 1
    assert skipped == 1
    assert out[0]["messages"][0]["content"] == "ab"


def test_filter_dataset_by_chat_token_length_unwraps_processor_tokenizer() -> None:
    inner = _FakeTokenizer()
    proc = _FakeProcessor(inner)
    ds = Dataset.from_dict(
        {
            "messages": [
                [{"role": "user", "content": "ab"}],
                [{"role": "user", "content": "x" * 100}],
            ]
        }
    )
    out, skipped = filter_dataset_by_chat_token_length(
        ds,
        tokenizer=proc,
        field="messages",
        max_seq_length=50,
    )
    assert len(out) == 1
    assert skipped == 1


def test_maybe_prompt_large_train_drop_noop_under_threshold() -> None:
    maybe_prompt_large_train_drop(skipped_train=3, train_rows_before=100, max_seq=4096)


def test_maybe_prompt_large_train_drop_exits_noninteractive_without_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(LARGE_TRAIN_DROP_ENV, raising=False)
    with patch("training.train.sft_large_drop.sys.stdin") as stdin:
        stdin.isatty.return_value = False
        with pytest.raises(SystemExit) as ei:
            maybe_prompt_large_train_drop(skipped_train=10, train_rows_before=100, max_seq=4096)
        assert ei.value.code == 1


def test_maybe_prompt_large_train_drop_noninteractive_with_env_ok(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(LARGE_TRAIN_DROP_ENV, "1")
    with patch("training.train.sft_large_drop.sys.stdin") as stdin:
        stdin.isatty.return_value = False
        maybe_prompt_large_train_drop(skipped_train=10, train_rows_before=100, max_seq=4096)


def test_maybe_prompt_large_train_drop_interactive_yes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(LARGE_TRAIN_DROP_ENV, raising=False)
    with (
        patch("training.train.sft_large_drop.sys.stdin") as stdin,
        patch("training.train.sft_large_drop.input", return_value="y"),
    ):
        stdin.isatty.return_value = True
        maybe_prompt_large_train_drop(skipped_train=10, train_rows_before=100, max_seq=4096)


def test_maybe_prompt_large_train_drop_interactive_no(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(LARGE_TRAIN_DROP_ENV, raising=False)
    with (
        patch("training.train.sft_large_drop.sys.stdin") as stdin,
        patch("training.train.sft_large_drop.input", return_value="n"),
    ):
        stdin.isatty.return_value = True
        with pytest.raises(SystemExit) as ei:
            maybe_prompt_large_train_drop(skipped_train=10, train_rows_before=100, max_seq=4096)
        assert ei.value.code == 1
