from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _mask_secret(value: str, *, head: int = 4, tail: int = 4) -> str:
    """Show only the start/end of a secret for logs (ASCII-safe)."""
    v = value.strip()
    if not v:
        return "(empty)"
    if len(v) <= head + tail:
        return "*" * min(8, len(v))
    return f"{v[:head]}...{v[-tail:]}"


def _mask_email(email: str) -> str:
    if "@" not in email:
        return _mask_secret(email, head=2, tail=0)
    local, _, domain = email.partition("@")
    if len(local) <= 1:
        return f"*@{domain}"
    return f"{local[0]}***@{domain}"


def print_zendesk_connection_banner(cfg: ZendeskConfig) -> None:
    """Log which Zendesk account is used without exposing full credentials."""
    print(f"Zendesk host: {cfg.base_url}", flush=True)
    print(f"API email (masked): {_mask_email(cfg.email)}", flush=True)
    print(f"API token (masked): {_mask_secret(cfg.api_token)}", flush=True)


def load_dotenv_from_repo() -> None:
    """Load `.env` from the repository root (next to `.env.example`). Idempotent."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    root = Path(__file__).resolve().parents[2]
    env_path = root / ".env"
    load_dotenv(env_path, override=False)


@dataclass(frozen=True)
class ZendeskConfig:
    subdomain: str
    email: str
    api_token: str

    @property
    def base_url(self) -> str:
        return f"https://{self.subdomain}.zendesk.com"

    @classmethod
    def from_env(cls) -> ZendeskConfig:
        load_dotenv_from_repo()
        sub = os.environ.get("ZENDESK_SUBDOMAIN", "").strip()
        email = os.environ.get("ZENDESK_EMAIL", "").strip()
        token = os.environ.get("ZENDESK_API_TOKEN", "").strip()
        missing = [n for n, v in [
            ("ZENDESK_SUBDOMAIN", sub),
            ("ZENDESK_EMAIL", email),
            ("ZENDESK_API_TOKEN", token),
        ] if not v]
        if missing:
            raise ValueError(
                "Missing environment variables: " + ", ".join(missing) + ". "
                "Set ZENDESK_SUBDOMAIN, ZENDESK_EMAIL, ZENDESK_API_TOKEN "
                "(e.g. in a .env file copied from .env.example)."
            )
        return cls(subdomain=sub, email=email, api_token=token)
