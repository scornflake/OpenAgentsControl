"""Tests for OpenAI-compat pacing, estimation, and retry behavior."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from training.data.providers.openai_compat_provider import (
    OpenAICompatProvider,
    estimate_request_tokens_for_openai_pacing,
)


def _resolved_endpoint(**overrides: object) -> dict:
    base = {
        "base_url": "http://127.0.0.1:9/v1",
        "api_key": "k",
        "model": "m",
        "parallel": 1,
        "rate_limit_rpm": None,
        "rate_limit_tpm": None,
        "retry_max_retries": 4,
        "retry_base_seconds": 1.0,
        "retry_max_seconds": 20.0,
        "retry_jitter_seconds": 0.5,
        "completion_tokens_param": "max_tokens",
        "proactive_pacing": True,
    }
    base.update(overrides)
    return base


def test_estimate_request_tokens_for_openai_pacing_sums_prompt_and_ceiling() -> None:
    system = "a" * 400
    user = "b" * 400
    gen = {"max_tokens": 100}
    # (400+400)//4 = 200; + 100 = 300
    assert estimate_request_tokens_for_openai_pacing(system, user, gen) == 300


def test_estimate_request_tokens_minimum_output() -> None:
    assert (
        estimate_request_tokens_for_openai_pacing("", "", {"max_tokens": 1}) >= 2
    )  # prompt_est 1 + out 1


@patch("openai.OpenAI")
@patch("training.data.providers.openai_compat_provider.resolve_named_openai_endpoint")
def test_proactive_pacing_false_skips_pre_request_sleep(
    mock_resolve: MagicMock, mock_openai_cls: MagicMock
) -> None:
    mock_resolve.return_value = _resolved_endpoint(
        rate_limit_rpm=60,
        rate_limit_tpm=100,
        proactive_pacing=False,
    )
    mock_openai_cls.return_value = MagicMock()
    p = OpenAICompatProvider({"openai_compat": {"endpoint": "e"}})
    assert p.proactive_pacing_enabled is False
    p._sleep_for_pacing(system="x" * 10000, user="", gen_cfg={"max_tokens": 2048})
    assert p.total_pacing_wait_seconds == 0.0


@patch("openai.OpenAI")
@patch("training.data.providers.openai_compat_provider.resolve_named_openai_endpoint")
@patch("training.data.providers.openai_compat_provider.time.sleep", autospec=True)
@patch("training.data.providers.openai_compat_provider.time.monotonic")
def test_rpm_slot_committed_only_when_no_wait(
    mock_mono: MagicMock,
    mock_sleep: MagicMock,
    mock_resolve: MagicMock,
    mock_openai_cls: MagicMock,
) -> None:
    """RPM reservation runs when wait_s == 0; a second call before the slot must sleep."""
    mock_resolve.return_value = _resolved_endpoint(
        rate_limit_rpm=60,
        rate_limit_tpm=None,
        proactive_pacing=True,
    )
    mock_openai_cls.return_value = MagicMock()
    p = OpenAICompatProvider({"openai_compat": {"endpoint": "e"}})
    t = [0.0]
    mock_mono.side_effect = lambda: t[0]

    def _advance(dur: float) -> None:
        t[0] += dur

    mock_sleep.side_effect = _advance

    p._sleep_for_pacing(system="a", user="b", gen_cfg={"max_tokens": 32})
    assert p._next_request_at == 1.0
    mock_sleep.reset_mock()
    p._sleep_for_pacing(system="a", user="b", gen_cfg={"max_tokens": 32})
    assert mock_sleep.called


@patch("openai.OpenAI")
@patch("training.data.providers.openai_compat_provider.resolve_named_openai_endpoint")
@patch("training.data.providers.openai_compat_provider.time.sleep", autospec=True)
@patch("training.data.providers.openai_compat_provider.random.uniform", return_value=0.0)
def test_query_retries_on_429_with_backoff(
    _mock_uniform: MagicMock,
    mock_sleep: MagicMock,
    mock_resolve: MagicMock,
    mock_openai_cls: MagicMock,
) -> None:
    mock_resolve.return_value = _resolved_endpoint(
        proactive_pacing=False,
    )
    client = MagicMock()
    err429 = Exception("429")
    err429.status_code = 429
    client.chat.completions.create.side_effect = [err429, err429, _ok_response("done")]
    mock_openai_cls.return_value = client
    from training.data.providers.structured_output import StructuredOutputKind

    p = OpenAICompatProvider({"openai_compat": {"endpoint": "e"}})
    out = p.query("s", "u", {"max_tokens": 32, "temperature": 0.0}, StructuredOutputKind.SELECT_ANSWER)
    assert out == "done"
    assert mock_sleep.call_count == 2
    assert p.total_retry_attempts == 2
    assert p.total_rate_limit_events == 2


def _ok_response(content: str) -> MagicMock:
    msg = MagicMock()
    msg.content = content
    ch = MagicMock()
    ch.message = msg
    resp = MagicMock()
    resp.choices = [ch]
    return resp
