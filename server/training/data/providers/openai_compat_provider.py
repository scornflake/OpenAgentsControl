"""OpenAI-compatible API provider (LM Studio, vLLM, Ollama, etc.)."""

from __future__ import annotations

from typing import Any


class OpenAICompatProvider:
    """Call any server that exposes an OpenAI-compatible ``/v1/completions`` endpoint."""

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
                "(e.g. http://localhost:1234/v1)"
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

    def probe(self, gen_cfg: dict[str, Any]) -> None:
        try:
            resp = self._client.completions.create(
                model=self._model,
                prompt="Reply with the single word OK.\n",
                max_tokens=min(32, gen_cfg.get("max_tokens", 512)),
                temperature=0.0,
            )
        except Exception as e:
            raise RuntimeError(
                f"OpenAI-compatible probe failed: {e}"
            ) from e

        if not resp.choices:
            raise RuntimeError(f"Probe returned no choices: {resp!r}")

    def query(self, prompt: str, gen_cfg: dict[str, Any]) -> str:
        # Do not use stop sequences that match blank lines inside the four-line
        # ANSWERED/BEST/CONFIDENCE/REASON contract — that truncates completions.
        resp = self._client.completions.create(
            model=self._model,
            prompt=prompt,
            max_tokens=gen_cfg.get("max_tokens", 512),
            temperature=gen_cfg.get("temperature", 0.1),
        )
        return resp.choices[0].text.strip()
