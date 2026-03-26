"""OpenAI Chat Completions API provider (OpenAI, LM Studio, vLLM, Ollama, etc.)."""

from __future__ import annotations

from typing import Any

from training.openai_endpoints import resolve_named_openai_endpoint
from training.data.select_answer_schema import SELECT_ANSWER_JSON_SCHEMA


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
        if isinstance(endpoint_name, str) and endpoint_name.strip():
            resolved = resolve_named_openai_endpoint(endpoint_name.strip())
            oc = {
                "base_url": resolved["base_url"],
                "api_key": resolved["api_key"],
                "model": resolved["model"],
            }
            parallel = int(resolved["parallel"])

        base_url = oc.get("base_url")
        if not base_url:
            raise SystemExit(
                "select-answers: openai_compat.base_url is required "
                "(or set openai_compat.endpoint to a name from config/openai_endpoints.yaml)"
            )

        self._client = openai.OpenAI(
            base_url=base_url,
            api_key=oc.get("api_key", "no-key"),
        )
        self._model: str = oc.get("model", "default")
        self._model_display = self._model
        self._max_parallel = parallel

    @property
    def model_display_name(self) -> str:
        return self._model_display

    @property
    def max_parallel_requests(self) -> int:
        return self._max_parallel

    def _response_format(self) -> dict[str, Any]:
        return {
            "type": "json_schema",
            "json_schema": {
                "name": "select_answer",
                "strict": True,
                "schema": SELECT_ANSWER_JSON_SCHEMA,
            },
        }

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        system = "Connectivity probe for JSON-schema output."
        user = (
            "Respond with JSON only: answered=false, comment_idx=0, "
            "confidence=low, reasoning=probe, ticket_summary=probe, comments_summary=probe."
        )
        try:
            resp = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                max_tokens=min(256, gen_cfg.get("max_tokens", 512)),
                temperature=0.0,
                response_format=self._response_format(),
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

    def query(self, system: str, user: str, gen_cfg: dict[str, Any]) -> str:
        resp = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=gen_cfg.get("max_tokens", 512),
            temperature=gen_cfg.get("temperature", 0.1),
            response_format=self._response_format(),
        )
        if not resp.choices:
            raise RuntimeError(f"Completion returned no choices: {resp!r}")
        content = resp.choices[0].message.content
        if content is None:
            raise RuntimeError(f"Completion returned no message content: {resp!r}")
        return content.strip()
