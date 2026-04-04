"""MCP server (stdio): read-only SWB API — customers, sales, licenses."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from swb_readonly.cli import _licenses_payload
from swb_readonly.client import SWBReadonlyClient
from swb_readonly.envutil import load_swb_env

load_swb_env()

mcp = FastMCP("swb-readonly")


@mcp.tool()
def search_customers(email_partial: str) -> list[dict]:
    """Find customers by email fragment (GET /api/customer/?email_partial=…)."""
    with SWBReadonlyClient(load_env=False) as client:
        rows = client.search_customers(email_partial)
    return [r.model_dump(mode="json") for r in rows]


@mcp.tool()
def list_sales(customer_email: str) -> list[dict]:
    """Purchase history for a customer (GET /api/sales/?customer__email=…)."""
    with SWBReadonlyClient(load_env=False) as client:
        rows = client.list_sales(customer_email)
    return [r.model_dump(mode="json") for r in rows]


@mcp.tool()
def get_licenses(customer_email: str) -> list[dict]:
    """Flattened line items with non-empty license codes from sales (items[].code)."""
    return _licenses_payload(customer_email, base_url=None)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
