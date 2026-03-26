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
    return {
        "name": endpoint_name,
        "base_url": base_url,
        "api_key": api_key,
        "model": model,
        "parallel": parallel_raw,
        "registry_path": str(reg["path"]),
    }
