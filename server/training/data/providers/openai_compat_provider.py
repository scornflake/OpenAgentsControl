"""OpenAI Chat Completions API provider (OpenAI, LM Studio, vLLM, Ollama, etc.)."""

from __future__ import annotations

from typing import Any

from training.data.select_answer_schema import SELECT_ANSWER_JSON_SCHEMA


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

        base_url = oc.get("base_url")
        if not base_url:
            raise SystemExit(
                "select-answers: openai_compat.base_url is required "
                "(e.g. https://api.openai.com/v1 or http://localhost:1234/v1)"
            )

        self._client = openai.OpenAI(
            base_url=base_url,
            api_key=oc.get("api_key", "no-key"),
        )
        self._model: str = oc.get("model", "default")
        self._model_display = self._model

    @property
    def model_display_name(self) -> str:
        return self._model_display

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
            raise RuntimeError(
                f"OpenAI-compatible probe failed: {e}"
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
