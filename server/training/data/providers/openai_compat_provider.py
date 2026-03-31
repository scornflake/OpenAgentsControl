"""OpenAI Chat Completions API provider (OpenAI, LM Studio, vLLM, Ollama, etc.)."""

from __future__ import annotations

import random
import threading
import time
from typing import Any

from training.openai_endpoints import completion_token_limit_kwargs, resolve_named_openai_endpoint
from training.data.quality_schema import QUALITY_JSON_SCHEMA
from training.data.providers.structured_output import StructuredOutputKind
from training.data.select_answer_schema import SELECT_ANSWER_JSON_SCHEMA

# OpenAI rate limits guide (TPM/RPM, backoff, sizing max_tokens):
# https://developers.openai.com/api/docs/guides/rate-limits


def estimate_request_tokens_for_openai_pacing(system: str, user: str, gen_cfg: dict[str, Any]) -> int:
    """Heuristic token demand for client-side TPM *pacing* (approximation, not API token counts).

    The OpenAI guide states that limits account for the **maximum** of ``max_tokens`` and the
    estimated tokens from the **character count of the request**, and recommends setting
    ``max_tokens`` close to expected completion size. For a conservative sliding-window
    **total** estimate we use::

        prompt_est + max(max_tokens, 1)

    where ``prompt_est`` is ``(len(system) + len(user)) // 4`` (chars≠tokens; rough scale).

    See: https://developers.openai.com/api/docs/guides/rate-limits
    """
    prompt_est = max(1, (len(system) + len(user)) // 4)
    out_ceiling = max(1, int(gen_cfg.get("max_tokens", 512)))
    # Doc: size max_tokens near real completions to avoid inflating the output ceiling term.
    return max(1, prompt_est + out_ceiling)


class LlmQueryError(RuntimeError):
    """Raised when a completion request fails after retries."""

    def __init__(
        self,
        message: str,
        *,
        error_type: str,
        http_status: int | None,
        retry_attempts: int,
        final_reason: str,
        rate_limited: bool,
    ) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.http_status = http_status
        self.retry_attempts = retry_attempts
        self.final_reason = final_reason
        self.rate_limited = rate_limited


def _openai_compat_error_hints(exc: BaseException) -> str:
    """Append context for common LM Studio / local OpenAI-compat failures."""
    text = f"{type(exc).__name__}: {exc}".lower()
    hints: list[str] = []
    if any(
        s in text
        for s in (
            "connection refused",
            "failed to establish",
            "name or service not known",
            "nodename nor servname",
            "timed out",
            "timeout",
            "unreachable",
            "no route to host",
            "network is unreachable",
        )
    ):
        hints.append(
            "If LM Studio runs on Windows and you run select-answers from WSL2, "
            "`http://localhost:1234` targets Linux, not the Windows host. "
            "Set `openai_compat.base_url` to `http://<windows-host-ip>:1234/v1` "
            "(often the `nameserver` line in `/etc/resolv.conf`; or enable WSL mirrored networking)."
        )
    if "401" in text or "403" in text or "invalid api key" in text or "incorrect api key" in text:
        hints.append("Check `openai_compat.api_key` matches what the server expects (LM Studio often accepts any non-empty string).")
    if "404" in text or "model" in text and ("not found" in text or "does not exist" in text):
        hints.append(
            "Check `openai_compat.model` matches a model id from `GET <base_url>/models` exactly "
            "(LM Studio: load the model and copy the id from the UI or /v1/models)."
        )
    if "json_schema" in text or "response_format" in text or "structured" in text:
        hints.append(
            "This client uses OpenAI-style `response_format.type=json_schema` (strict). "
            "LM Studio needs a model that supports structured output; start the local server from the Developer tab. "
            "See https://lmstudio.ai/docs/developer/openai-compat/structured-output"
        )
    if not hints:
        return ""
    return "\n  " + "\n  ".join(hints)


class OpenAICompatProvider:
    """Call any server that exposes OpenAI-compatible ``/v1/chat/completions`` with JSON schema output."""

    def __init__(self, cfg: dict[str, Any]) -> None:
        try:
            import openai
        except ImportError:
            raise SystemExit(
                "select-answers: the 'openai' package is required for "
                "provider: openai_compat.\n"
                "  Install it with:  pip install openai"
            )

        oc = cfg.get("openai_compat", {})
        if not isinstance(oc, dict):
            oc = {}

        endpoint_name = oc.get("endpoint")
        parallel = 1
        rate_limit_rpm: int | None = None
        rate_limit_tpm: int | None = None
        retry_max_retries: int | None = None
        retry_base_seconds: float | None = None
        retry_max_seconds: float | None = None
        retry_jitter_seconds: float | None = None
        completion_tokens_param = "max_tokens"
        proactive_pacing = True
        if isinstance(endpoint_name, str) and endpoint_name.strip():
            resolved = resolve_named_openai_endpoint(endpoint_name.strip())
            oc = {
                "base_url": resolved["base_url"],
                "api_key": resolved["api_key"],
                "model": resolved["model"],
            }
            parallel = int(resolved["parallel"])
            rate_limit_rpm = resolved.get("rate_limit_rpm")
            rate_limit_tpm = resolved.get("rate_limit_tpm")
            retry_max_retries = resolved.get("retry_max_retries")
            retry_base_seconds = resolved.get("retry_base_seconds")
            retry_max_seconds = resolved.get("retry_max_seconds")
            retry_jitter_seconds = resolved.get("retry_jitter_seconds")
            completion_tokens_param = str(resolved.get("completion_tokens_param", "max_tokens"))
            proactive_pacing = bool(resolved.get("proactive_pacing", True))

        base_url = oc.get("base_url")
        if not base_url:
            raise SystemExit(
                "select-answers: openai_compat.base_url is required "
                "(or set openai_compat.endpoint to a name from config/openai_endpoints.yaml)"
            )

        if isinstance(oc.get("proactive_pacing"), bool):
            proactive_pacing = oc["proactive_pacing"]

        self._client = openai.OpenAI(
            base_url=base_url,
            api_key=oc.get("api_key", "no-key"),
        )
        self._model: str = oc.get("model", "default")
        self._model_display = self._model
        self._max_parallel = parallel
        self._rate_limit_rpm = rate_limit_rpm
        self._rate_limit_tpm = rate_limit_tpm
        self._retry_max_retries = retry_max_retries
        self._retry_base_seconds = retry_base_seconds
        self._retry_max_seconds = retry_max_seconds
        self._retry_jitter_seconds = retry_jitter_seconds
        self._next_request_at = 0.0
        self._token_events: list[tuple[float, int]] = []
        self._lock = threading.Lock()
        self._total_retries = 0
        self._total_rate_limit_events = 0
        self._total_backoff_seconds = 0.0
        self._total_pacing_wait_seconds = 0.0
        self._completion_tokens_param = completion_tokens_param
        self._last_pacer_log_at = 0.0
        self._proactive_pacing = proactive_pacing

    @property
    def model_display_name(self) -> str:
        return self._model_display

    @property
    def max_parallel_requests(self) -> int:
        return self._max_parallel

    @property
    def configured_rate_limit_rpm(self) -> int | None:
        return self._rate_limit_rpm

    @property
    def configured_rate_limit_tpm(self) -> int | None:
        return self._rate_limit_tpm

    @property
    def proactive_pacing_enabled(self) -> bool:
        return self._proactive_pacing

    @property
    def total_retry_attempts(self) -> int:
        with self._lock:
            return self._total_retries

    @property
    def total_rate_limit_events(self) -> int:
        with self._lock:
            return self._total_rate_limit_events

    @property
    def total_backoff_seconds(self) -> float:
        with self._lock:
            return self._total_backoff_seconds

    @property
    def total_pacing_wait_seconds(self) -> float:
        with self._lock:
            return self._total_pacing_wait_seconds

    def _response_format(self, output_kind: StructuredOutputKind) -> dict[str, Any]:
        if output_kind is StructuredOutputKind.SELECT_ANSWER:
            schema = SELECT_ANSWER_JSON_SCHEMA
            name = "select_answer"
        elif output_kind is StructuredOutputKind.QUESTION_QUALITY:
            schema = QUALITY_JSON_SCHEMA
            name = "question_quality"
        else:
            raise ValueError(f"unknown StructuredOutputKind: {output_kind!r}")
        return {
            "type": "json_schema",
            "json_schema": {
                "name": name,
                "strict": True,
                "schema": schema,
            },
        }

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        system = "Connectivity probe for JSON-schema output."
        user = (
            "Respond with JSON only: answered=false, comment_idx=0, "
            "confidence=low, reasoning=probe, ticket_summary=probe, comments_summary=probe."
        )
        try:
            tok = completion_token_limit_kwargs(
                min(256, int(gen_cfg.get("max_tokens", 512))),
                self._completion_tokens_param,
            )
            resp = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.0,
                response_format=self._response_format(StructuredOutputKind.SELECT_ANSWER),
                **tok,
            )
        except Exception as e:
            extra = _openai_compat_error_hints(e)
            raise RuntimeError(
                f"OpenAI-compatible probe failed: {e}{extra}"
            ) from e

        if not resp.choices:
            raise RuntimeError(f"Probe returned no choices: {resp!r}")
        content = resp.choices[0].message.content
        if not content or not content.strip():
            raise RuntimeError(f"Probe returned empty content: {resp!r}")

    def _estimate_request_tokens(self, system: str, user: str, gen_cfg: dict[str, Any]) -> int:
        return estimate_request_tokens_for_openai_pacing(system, user, gen_cfg)

    def _sleep_for_pacing(self, *, system: str, user: str, gen_cfg: dict[str, Any]) -> None:
        if not self._proactive_pacing:
            return
        if self._rate_limit_rpm is None and self._rate_limit_tpm is None:
            return
        while True:
            wait_s = 0.0
            reason = ""
            now = time.monotonic()
            req_tokens = self._estimate_request_tokens(system, user, gen_cfg)
            with self._lock:
                rpm_wait = 0.0
                if self._rate_limit_rpm is not None:
                    rpm_wait = max(0.0, self._next_request_at - now)

                tpm_wait = 0.0
                if self._rate_limit_tpm is not None:
                    cutoff = now - 60.0
                    self._token_events = [(t, tok) for (t, tok) in self._token_events if t >= cutoff]
                    used = sum(tok for _, tok in self._token_events)
                    if used + req_tokens > self._rate_limit_tpm:
                        earliest_t = self._token_events[0][0] if self._token_events else now
                        tpm_wait = max(0.0, (earliest_t + 60.0) - now)
                        reason = "TPM pacing"

                wait_s = max(rpm_wait, tpm_wait)

                if wait_s <= 0:
                    # Commit RPM and TPM only when we are actually proceeding to the HTTP call.
                    if self._rate_limit_rpm is not None:
                        self._next_request_at = max(self._next_request_at, now) + (
                            60.0 / self._rate_limit_rpm
                        )
                    if self._rate_limit_tpm is not None:
                        self._token_events.append((now, req_tokens))
                    return

                self._total_pacing_wait_seconds += wait_s
                if not reason:
                    reason = "RPM pacing"
            should_log = False
            now_for_log = time.monotonic()
            with self._lock:
                if now_for_log - self._last_pacer_log_at >= 2.0:
                    self._last_pacer_log_at = now_for_log
                    should_log = True
            if should_log:
                print(
                    f"  RATE LIMIT PACER: waiting {wait_s:.2f}s due to {reason} (configured endpoint limit).",
                    flush=True,
                )
            time.sleep(wait_s)

    def _extract_http_status(self, exc: BaseException) -> int | None:
        status = getattr(exc, "status_code", None)
        if isinstance(status, int):
            return status
        resp = getattr(exc, "response", None)
        code = getattr(resp, "status_code", None)
        return code if isinstance(code, int) else None

    def _extract_retry_after(self, exc: BaseException) -> float | None:
        resp = getattr(exc, "response", None)
        headers = getattr(resp, "headers", None)
        if headers is None:
            return None
        raw = headers.get("retry-after") or headers.get("Retry-After")
        if raw is None:
            return None
        try:
            val = float(str(raw).strip())
        except ValueError:
            return None
        return val if val > 0 else None

    def _classify_retry(self, exc: BaseException) -> tuple[bool, bool, str, int | None, float | None]:
        text = f"{type(exc).__name__}: {exc}".lower()
        status = self._extract_http_status(exc)
        retry_after_s = self._extract_retry_after(exc)
        is_rate_limit = status == 429 or "rate limit" in text or "too many requests" in text
        retryable = False
        reason = "fatal API error"

        if is_rate_limit:
            retryable = True
            reason = "rate limit"
        elif status is not None and 500 <= status <= 599:
            retryable = True
            reason = f"http {status}"
        elif any(tok in text for tok in ("timeout", "timed out", "connection reset", "connection aborted")):
            retryable = True
            reason = "network timeout/connection error"
        elif status == 400 and (
            "could not parse the json body of your request" in text
            or "malformed json" in text
            or "invalid json" in text
        ):
            retryable = True
            reason = "transient malformed-json 400"

        return retryable, is_rate_limit, reason, status, retry_after_s

    def _retry_settings(self) -> tuple[int, float, float, float]:
        attempts = int(self._retry_max_retries if self._retry_max_retries is not None else 4)
        base = float(self._retry_base_seconds if self._retry_base_seconds is not None else 1.0)
        cap = float(self._retry_max_seconds if self._retry_max_seconds is not None else 20.0)
        jitter = float(self._retry_jitter_seconds if self._retry_jitter_seconds is not None else 0.5)
        return max(0, attempts), max(0.0, base), max(0.0, cap), max(0.0, jitter)

    def query(
        self,
        system: str,
        user: str,
        gen_cfg: dict[str, Any],
        output_kind: StructuredOutputKind,
    ) -> str:
        max_retries, base_backoff, max_backoff, jitter = self._retry_settings()
        attempts = 0
        while True:
            attempts += 1
            self._sleep_for_pacing(system=system, user=user, gen_cfg=gen_cfg)
            try:
                tok = completion_token_limit_kwargs(
                    int(gen_cfg.get("max_tokens", 512)),
                    self._completion_tokens_param,
                )
                resp = self._client.chat.completions.create(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=gen_cfg.get("temperature", 0.1),
                    response_format=self._response_format(output_kind),
                    **tok,
                )
                if not resp.choices:
                    raise RuntimeError(f"Completion returned no choices: {resp!r}")
                content = resp.choices[0].message.content
                if content is None:
                    raise RuntimeError(f"Completion returned no message content: {resp!r}")
                return content.strip()
            except Exception as e:
                # Rate limits: prefer exponential backoff + jitter (OpenAI API rate limits guide).
                retryable, is_rate_limit, reason, status, retry_after_s = self._classify_retry(e)
                if not retryable or attempts > (max_retries + 1):
                    extra = _openai_compat_error_hints(e)
                    raise LlmQueryError(
                        f"OpenAI-compatible completion failed after {attempts - 1} retries: {e}{extra}",
                        error_type=type(e).__name__,
                        http_status=status,
                        retry_attempts=max(0, attempts - 1),
                        final_reason=reason,
                        rate_limited=is_rate_limit,
                    ) from e

                backoff = min(max_backoff, base_backoff * (2 ** (attempts - 1)))
                backoff = backoff + random.uniform(0.0, jitter)
                if retry_after_s is not None:
                    backoff = max(backoff, retry_after_s)
                with self._lock:
                    self._total_retries += 1
                    self._total_backoff_seconds += backoff
                    if is_rate_limit:
                        self._total_rate_limit_events += 1
                print(
                    f"  THROTTLE/RETRY: {reason} (status={status}) attempt {attempts}/{max_retries + 1}; "
                    f"sleeping {backoff:.2f}s before retry.",
                    flush=True,
                )
                time.sleep(backoff)

    def query_text(self, system: str, user: str, gen_cfg: dict[str, Any]) -> str:
        """Plain-text chat completion — no JSON schema response_format."""
        max_retries, base_backoff, max_backoff, jitter = self._retry_settings()
        attempts = 0
        while True:
            attempts += 1
            self._sleep_for_pacing(system=system, user=user, gen_cfg=gen_cfg)
            try:
                tok = completion_token_limit_kwargs(
                    int(gen_cfg.get("max_tokens", 512)),
                    self._completion_tokens_param,
                )
                resp = self._client.chat.completions.create(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=gen_cfg.get("temperature", 0.1),
                    **tok,
                )
                if not resp.choices:
                    raise RuntimeError(f"Completion returned no choices: {resp!r}")
                content = resp.choices[0].message.content
                if content is None:
                    raise RuntimeError(f"Completion returned no message content: {resp!r}")
                return content.strip()
            except Exception as e:
                retryable, is_rate_limit, reason, status, retry_after_s = self._classify_retry(e)
                if not retryable or attempts > (max_retries + 1):
                    extra = _openai_compat_error_hints(e)
                    raise LlmQueryError(
                        f"OpenAI-compatible completion failed after {attempts - 1} retries: {e}{extra}",
                        error_type=type(e).__name__,
                        http_status=status,
                        retry_attempts=max(0, attempts - 1),
                        final_reason=reason,
                        rate_limited=is_rate_limit,
                    ) from e

                backoff = min(max_backoff, base_backoff * (2 ** (attempts - 1)))
                backoff = backoff + random.uniform(0.0, jitter)
                if retry_after_s is not None:
                    backoff = max(backoff, retry_after_s)
                with self._lock:
                    self._total_retries += 1
                    self._total_backoff_seconds += backoff
                    if is_rate_limit:
                        self._total_rate_limit_events += 1
                print(
                    f"  THROTTLE/RETRY: {reason} (status={status}) attempt {attempts}/{max_retries + 1}; "
                    f"sleeping {backoff:.2f}s before retry.",
                    flush=True,
                )
                time.sleep(backoff)
