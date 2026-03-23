from __future__ import annotations

import asyncio
import os
import time
from typing import Any
from urllib.parse import urlencode

import httpx

from training.zendesk.config import ZendeskConfig


def _rate_limit_watermark() -> int:
    raw = os.environ.get("ZENDESK_RATE_LIMIT_WATERMARK", "").strip()
    if raw.isdigit():
        return max(0, int(raw))
    return 5


def _retry_after_seconds(header_val: str | None) -> float:
    if not header_val:
        return 10.0
    try:
        return max(0.0, float(str(header_val).strip()))
    except ValueError:
        return 10.0


def _pace_fallback_seconds() -> float:
    raw = os.environ.get("ZENDESK_RATE_LIMIT_PACE_FALLBACK_SEC", "").strip()
    if raw:
        try:
            return max(0.0, float(raw))
        except ValueError:
            pass
    return 60.0


def _header_int(headers: httpx.Headers, *names: str) -> int | None:
    for name in names:
        v = headers.get(name)
        if v is None:
            continue
        s = str(v).strip()
        if s.isdigit():
            return int(s)
    return None


def pace_after_success_sync(
    response: httpx.Response,
    *,
    watermark: int,
    fallback_sleep: float,
) -> None:
    """
    If Zendesk reports rate limit remaining at or below the watermark, sleep until reset.

    Uses X-Rate-Limit-Remaining / ratelimit-remaining and ratelimit-reset (seconds) per
    https://developer.zendesk.com/api-reference/introduction/rate-limits/
    """
    remaining = _header_int(
        response.headers,
        "x-rate-limit-remaining",
        "ratelimit-remaining",
    )
    if remaining is None:
        return
    if remaining > watermark:
        return
    reset_sec = _header_int(response.headers, "ratelimit-reset")
    wait = float(reset_sec) if reset_sec is not None else fallback_sleep
    if wait > 0:
        time.sleep(wait)


async def pace_after_success_async(
    response: httpx.Response,
    *,
    watermark: int,
    fallback_sleep: float,
) -> None:
    remaining = _header_int(
        response.headers,
        "x-rate-limit-remaining",
        "ratelimit-remaining",
    )
    if remaining is None:
        return
    if remaining > watermark:
        return
    reset_sec = _header_int(response.headers, "ratelimit-reset")
    wait = float(reset_sec) if reset_sec is not None else fallback_sleep
    if wait > 0:
        await asyncio.sleep(wait)


class ZendeskClient:
    """
    Zendesk Support API client: basic auth, 429 / Retry-After, and proactive pacing from
    X-Rate-Limit-Remaining / ratelimit-* headers when remaining is low.

    Incremental export is limited to ~10 requests/minute; callers should throttle
    between incremental calls.
    """

    def __init__(self, config: ZendeskConfig, timeout: float = 60.0) -> None:
        self._timeout = timeout
        self._watermark = _rate_limit_watermark()
        self._pace_fallback = _pace_fallback_seconds()
        self._client = httpx.Client(
            base_url=config.base_url,
            auth=(f"{config.email}/token", config.api_token),
            headers={"Accept": "application/json"},
            timeout=timeout,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> ZendeskClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def _get(self, path_or_absolute_url: str) -> httpx.Response:
        while True:
            r = self._client.get(path_or_absolute_url)
            if r.status_code == 429:
                wait = _retry_after_seconds(r.headers.get("Retry-After"))
                time.sleep(wait)
                continue
            r.raise_for_status()
            pace_after_success_sync(
                r,
                watermark=self._watermark,
                fallback_sleep=self._pace_fallback,
            )
            return r

    def get_ticket(self, ticket_id: int) -> dict[str, Any]:
        r = self._get(f"/api/v2/tickets/{ticket_id}.json")
        return r.json()

    def incremental_tickets_page(self, start_time: int) -> dict[str, Any]:
        """Time-based incremental ticket export (one page)."""
        r = self._get(f"/api/v2/incremental/tickets.json?start_time={start_time}")
        return r.json()

    def incremental_tickets_page_url(self, next_page_url: str) -> dict[str, Any]:
        r = self._get(next_page_url)
        return r.json()

    def list_comments(self, ticket_id: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        url: str | None = f"/api/v2/tickets/{ticket_id}/comments.json"
        while url:
            r = self._get(url)
            body = r.json()
            out.extend(body.get("comments", []))
            nxt = body.get("next_page")
            url = nxt if isinstance(nxt, str) else None
        return out

    def list_users_by_roles(self, roles: tuple[str, ...] = ("agent", "admin")) -> list[dict[str, Any]]:
        """
        Paginated GET /api/v2/users with role[]=... filters (default: agent + admin).
        """
        qs = urlencode([("role[]", r) for r in roles])
        url: str | None = f"/api/v2/users?{qs}"
        out: list[dict[str, Any]] = []
        while url:
            r = self._get(url)
            body = r.json()
            users = body.get("users")
            if isinstance(users, list):
                out.extend(u for u in users if isinstance(u, dict))
            nxt = body.get("next_page")
            url = nxt if isinstance(nxt, str) else None
        return out


class ZendeskAsyncClient:
    """Async Zendesk client with the same auth, 429 handling, and header-based pacing as ZendeskClient."""

    def __init__(self, config: ZendeskConfig, timeout: float = 60.0) -> None:
        self._timeout = timeout
        self._watermark = _rate_limit_watermark()
        self._pace_fallback = _pace_fallback_seconds()
        self._pace_lock = asyncio.Lock()
        self._paced_until: float = 0.0
        self._client = httpx.AsyncClient(
            base_url=config.base_url,
            auth=(f"{config.email}/token", config.api_token),
            headers={"Accept": "application/json"},
            timeout=timeout,
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> ZendeskAsyncClient:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()

    async def _get(self, path_or_absolute_url: str) -> httpx.Response:
        while True:
            r = await self._client.get(path_or_absolute_url)
            if r.status_code == 429:
                wait = _retry_after_seconds(r.headers.get("Retry-After"))
                await asyncio.sleep(wait)
                continue
            r.raise_for_status()
            await self._coordinated_pace(r)
            return r

    async def _coordinated_pace(self, response: httpx.Response) -> None:
        """Sleep when rate-limit remaining is low, coordinating across concurrent tasks."""
        remaining = _header_int(
            response.headers,
            "x-rate-limit-remaining",
            "ratelimit-remaining",
        )
        if remaining is None or remaining > self._watermark:
            return
        async with self._pace_lock:
            now = asyncio.get_running_loop().time()
            if now < self._paced_until:
                return
            reset_sec = _header_int(response.headers, "ratelimit-reset")
            wait = float(reset_sec) if reset_sec is not None else self._pace_fallback
            if wait > 0:
                self._paced_until = now + wait
                await asyncio.sleep(wait)

    async def get_ticket(self, ticket_id: int) -> dict[str, Any]:
        r = await self._get(f"/api/v2/tickets/{ticket_id}.json")
        return r.json()

    async def incremental_tickets_page(self, start_time: int) -> dict[str, Any]:
        r = await self._get(f"/api/v2/incremental/tickets.json?start_time={start_time}")
        return r.json()

    async def incremental_tickets_page_url(self, next_page_url: str) -> dict[str, Any]:
        r = await self._get(next_page_url)
        return r.json()

    async def list_comments(self, ticket_id: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        url: str | None = f"/api/v2/tickets/{ticket_id}/comments.json"
        while url:
            r = await self._get(url)
            body = r.json()
            out.extend(body.get("comments", []))
            nxt = body.get("next_page")
            url = nxt if isinstance(nxt, str) else None
        return out
