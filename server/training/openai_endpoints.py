"""Shared named OpenAI-compatible endpoint registry loader."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


def _server_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _default_registry_path() -> Path:
    return _server_root() / "config" / "openai_endpoints.yaml"


def _example_registry_path() -> Path:
    return _server_root() / "config" / "openai_endpoints.example.yaml"


def _expand(value: str) -> str:
    return os.path.expandvars(value).strip()


def _parse_rate_limit(
    value: Any,
    *,
    key: str,
    endpoint_name: str,
    reg_path: Path,
) -> int | None:
    """Parse endpoint rate-limit hint.

    Returns:
      - int: finite limit (must be > 0)
      - None: unbounded/infinite
    """
    if value is None:
        return None
    if isinstance(value, bool):
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
            f"(expected positive integer or 'infinite', got {value!r})"
        )
    if isinstance(value, int):
        if value < 1:
            raise SystemExit(
                f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
                f"(expected positive integer or 'infinite', got {value!r})"
            )
        return value
    if isinstance(value, str):
        norm = value.strip().lower().replace(",", "")
        if norm in {"infinite", "inf", "unlimited", "none"}:
            return None
        if norm.isdigit():
            parsed = int(norm)
            if parsed < 1:
                raise SystemExit(
                    f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
                    f"(expected positive integer or 'infinite', got {value!r})"
                )
            return parsed
    raise SystemExit(
        f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
        f"(expected positive integer or 'infinite', got {value!r})"
    )


VALID_COMPLETION_TOKENS_PARAMS = frozenset({"max_tokens", "max_completion_tokens"})


def _parse_proactive_pacing(
    value: Any,
    *,
    endpoint_name: str,
    reg_path: Path,
) -> bool:
    """Whether to apply client-side RPM/TPM pacing before each request (default True).

    When False, rely on exponential backoff after HTTP 429 / rate-limit responses instead.
    Local LM Studio endpoints often keep pacing enabled; OpenAI Cloud may set this False.
    """
    if value is None:
        return True
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        norm = value.strip().lower()
        if norm in {"true", "1", "yes", "on"}:
            return True
        if norm in {"false", "0", "no", "off"}:
            return False
    raise SystemExit(
        f"openai-endpoints: endpoint '{endpoint_name}' has invalid 'proactive_pacing' in {reg_path} "
        f"(expected boolean, got {value!r})"
    )


def _parse_completion_tokens_param(
    value: Any,
    *,
    endpoint_name: str,
    reg_path: Path,
) -> str:
    """Which Chat Completions API field carries the output token budget (server-specific)."""
    if value is None:
        return "max_tokens"
    if isinstance(value, str):
        s = value.strip()
        if s in VALID_COMPLETION_TOKENS_PARAMS:
            return s
    raise SystemExit(
        f"openai-endpoints: endpoint '{endpoint_name}' has invalid 'completion_tokens_param' in {reg_path} "
        f"(expected 'max_tokens' or 'max_completion_tokens', got {value!r})"
    )


def completion_token_limit_kwargs(limit: int, completion_tokens_param: str) -> dict[str, int]:
    """Build kwargs for chat.completions.create for the output token limit."""
    if completion_tokens_param == "max_completion_tokens":
        return {"max_completion_tokens": limit}
    if completion_tokens_param == "max_tokens":
        return {"max_tokens": limit}
    raise ValueError(f"invalid completion_tokens_param: {completion_tokens_param!r}")


def _parse_number(
    value: Any,
    *,
    key: str,
    endpoint_name: str,
    reg_path: Path,
    kind: str,
    minimum: float,
) -> float | None:
    """Parse numeric endpoint hint; returns None when unset."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
            f"(expected {kind} >= {minimum}, got {value!r})"
        )
    if isinstance(value, (int, float)):
        parsed = float(value)
    elif isinstance(value, str):
        try:
            parsed = float(value.strip())
        except ValueError as e:
            raise SystemExit(
                f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
                f"(expected {kind} >= {minimum}, got {value!r})"
            ) from e
    else:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
            f"(expected {kind} >= {minimum}, got {value!r})"
        )
    if parsed < minimum:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' has invalid '{key}' in {reg_path} "
            f"(expected {kind} >= {minimum}, got {value!r})"
        )
    return parsed


def load_openai_endpoints_registry(path: str | Path | None = None) -> dict[str, Any]:
    reg_path = Path(path).resolve() if path is not None else _default_registry_path()
    if not reg_path.is_file():
        msg = f"openai-endpoints: registry not found: {reg_path}"
        if path is None:
            ex_path = _example_registry_path()
            if ex_path.is_file():
                msg += (
                    f"\n  Create it from example: cp {ex_path} {reg_path}"
                )
        raise SystemExit(msg)
    doc = yaml.safe_load(reg_path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise SystemExit(f"openai-endpoints: expected mapping YAML at {reg_path}")
    endpoints = doc.get("endpoints")
    if not isinstance(endpoints, dict) or not endpoints:
        raise SystemExit(
            f"openai-endpoints: expected non-empty 'endpoints' mapping in {reg_path}"
        )
    return {"path": reg_path, "endpoints": endpoints}


def resolve_named_openai_endpoint(
    endpoint_name: str,
    *,
    path: str | Path | None = None,
) -> dict[str, Any]:
    reg = load_openai_endpoints_registry(path=path)
    endpoints = reg["endpoints"]
    entry = endpoints.get(endpoint_name)
    if not isinstance(entry, dict):
        known = ", ".join(sorted(str(k) for k in endpoints.keys()))
        raise SystemExit(
            f"openai-endpoints: unknown endpoint '{endpoint_name}' in {reg['path']}\n"
            f"  Known endpoints: {known}"
        )

    base_url = _expand(str(entry.get("base_url", "")))
    api_key = _expand(str(entry.get("api_key", "")))
    model = _expand(str(entry.get("model", "")))
    parallel_raw = entry.get("parallel", 1)
    rate_limit_rpm = _parse_rate_limit(
        entry.get("rate_limit_rpm"),
        key="rate_limit_rpm",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
    )
    rate_limit_tpm = _parse_rate_limit(
        entry.get("rate_limit_tpm"),
        key="rate_limit_tpm",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
    )
    retry_max_retries_raw = _parse_number(
        entry.get("retry_max_retries"),
        key="retry_max_retries",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
        kind="integer",
        minimum=0.0,
    )
    retry_base_seconds = _parse_number(
        entry.get("retry_base_seconds"),
        key="retry_base_seconds",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
        kind="number",
        minimum=0.0,
    )
    retry_max_seconds = _parse_number(
        entry.get("retry_max_seconds"),
        key="retry_max_seconds",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
        kind="number",
        minimum=0.0,
    )
    retry_jitter_seconds = _parse_number(
        entry.get("retry_jitter_seconds"),
        key="retry_jitter_seconds",
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
        kind="number",
        minimum=0.0,
    )
    retry_max_retries = None
    if retry_max_retries_raw is not None:
        if int(retry_max_retries_raw) != retry_max_retries_raw:
            raise SystemExit(
                f"openai-endpoints: endpoint '{endpoint_name}' has invalid 'retry_max_retries' in {reg['path']} "
                f"(expected integer >= 0, got {retry_max_retries_raw!r})"
            )
        retry_max_retries = int(retry_max_retries_raw)
    if not base_url:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' missing 'base_url' in {reg['path']}"
        )
    if not model:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' missing 'model' in {reg['path']}"
        )
    if not api_key:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' resolved empty 'api_key' in {reg['path']}"
        )
    if isinstance(parallel_raw, bool) or not isinstance(parallel_raw, int) or parallel_raw < 1:
        raise SystemExit(
            f"openai-endpoints: endpoint '{endpoint_name}' has invalid 'parallel' in {reg['path']} "
            f"(expected positive integer, got {parallel_raw!r})"
        )
    completion_tokens_param = _parse_completion_tokens_param(
        entry.get("completion_tokens_param"),
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
    )
    proactive_pacing = _parse_proactive_pacing(
        entry.get("proactive_pacing"),
        endpoint_name=endpoint_name,
        reg_path=reg["path"],
    )
    return {
        "name": endpoint_name,
        "base_url": base_url,
        "api_key": api_key,
        "model": model,
        "parallel": parallel_raw,
        "completion_tokens_param": completion_tokens_param,
        "proactive_pacing": proactive_pacing,
        "rate_limit_rpm": rate_limit_rpm,
        "rate_limit_tpm": rate_limit_tpm,
        "retry_max_retries": retry_max_retries,
        "retry_base_seconds": retry_base_seconds,
        "retry_max_seconds": retry_max_seconds,
        "retry_jitter_seconds": retry_jitter_seconds,
        "registry_path": str(reg["path"]),
    }
