"""HTTP client: GET /api/customer/ and /api/sales/ only."""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlencode

import httpx

from swb_readonly.envutil import load_swb_env
from swb_readonly.models import (
    Customer,
    CustomerListResponse,
    PurchaseHistory,
    SalesListResponse,
)


class SWBAPIError(Exception):
    def __init__(self, message: str, *, status_code: int | None = None, body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class SWBReadonlyClient:
    """
    Read-only SWB API client (Django `Authorization: Token …`).

    Loads `skills/.env` via dotenv when constructed unless `load_env=False`.
    """

    def __init__(
        self,
        *,
        base_url: str | None = None,
        token: str | None = None,
        load_env: bool = True,
        env_file: str | os.PathLike[str] | None = None,
        timeout: float = 30.0,
    ) -> None:
        if load_env:
            from pathlib import Path

            load_swb_env(Path(env_file) if env_file is not None else None)

        self._base_url = (base_url or os.environ.get("SWB_API_BASE") or "").strip().rstrip("/")
        self._token = (token or os.environ.get("SWB_API_TOKEN") or "").strip()
        if not self._base_url:
            raise SWBAPIError(
                "SWB_API_BASE is not set. Add it to skills/.env (see .env.example)."
            )
        if not self._token:
            raise SWBAPIError(
                "SWB_API_TOKEN is not set. Add it to skills/.env (see .env.example)."
            )

        self._client = httpx.Client(
            base_url=self._base_url,
            headers={
                "Authorization": f"Token {self._token}",
                "Content-Type": "application/json",
            },
            timeout=timeout,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> SWBReadonlyClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def search_customers(self, email_partial: str) -> list[Customer]:
        """GET /api/customer/?email_partial=…"""
        q = email_partial.strip()
        if not q:
            raise SWBAPIError("email_partial must be non-empty")
        url = f"/api/customer/?{urlencode({'email_partial': q})}"
        data = self._get_json(url)
        return CustomerListResponse.model_validate(data).results

    def list_sales(self, customer_email: str) -> list[PurchaseHistory]:
        """GET /api/sales/?customer__email=…"""
        q = customer_email.strip()
        if not q:
            raise SWBAPIError("customer_email must be non-empty")
        url = f"/api/sales/?{urlencode({'customer__email': q})}"
        data = self._get_json(url)
        return SalesListResponse.model_validate(data).results

    def _get_json(self, url: str) -> Any:
        r = self._client.get(url)
        if r.status_code >= 400:
            raise SWBAPIError(
                f"SWB API error: {r.status_code} {r.reason_phrase}",
                status_code=r.status_code,
                body=r.text[:2000] if r.text else None,
            )
        return r.json()
