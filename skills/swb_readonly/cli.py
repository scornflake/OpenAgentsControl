"""`swb-api` CLI: customers, sales, licenses (read-only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from swb_readonly.client import SWBAPIError, SWBReadonlyClient
from swb_readonly.envutil import load_swb_env


def _dump(data: object, *, compact: bool) -> None:
    if compact:
        print(json.dumps(data, default=str, separators=(",", ":")))
    else:
        print(json.dumps(data, indent=2, default=str))


def _licenses_payload(
    customer_email: str, *, base_url: str | None
) -> list[dict[str, object]]:
    with SWBReadonlyClient(load_env=False, base_url=base_url) as client:
        sales = client.list_sales(customer_email)
    out: list[dict[str, object]] = []
    for sale in sales:
        for item in sale.items:
            code = (item.code or "").strip()
            if not code:
                continue
            out.append(
                {
                    "sale_id": sale.id,
                    "sale_created": sale.created.isoformat() if sale.created else None,
                    "txn_id": sale.txn_id,
                    "is_refunded": sale.is_refunded,
                    "product_name": item.product_name,
                    "code": item.code,
                    "item_id": item.id,
                }
            )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="swb-api",
        description="Read-only access to shinywhitebox.com SWB API (customers + sales / licenses).",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Path to .env (default: skills/.env next to this package).",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Override SWB_API_BASE for this run.",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Single-line JSON output.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_c = sub.add_parser("customers", help="GET /api/customer/?email_partial=…")
    p_c.add_argument("email_partial", help="Email fragment to search")

    p_s = sub.add_parser("sales", help="GET /api/sales/?customer__email=…")
    p_s.add_argument("customer_email", help="Full customer email")

    p_l = sub.add_parser(
        "licenses",
        help="Same as sales, but only line items with non-empty items[].code",
    )
    p_l.add_argument("customer_email", help="Full customer email")

    args = parser.parse_args(argv)

    load_swb_env(args.env_file)

    try:
        with SWBReadonlyClient(load_env=False, base_url=args.base_url) as client:
            if args.command == "customers":
                rows = client.search_customers(args.email_partial)
                payload = [r.model_dump(mode="json") for r in rows]
            elif args.command == "sales":
                rows = client.list_sales(args.customer_email)
                payload = [r.model_dump(mode="json") for r in rows]
            else:
                payload = _licenses_payload(
                    args.customer_email, base_url=args.base_url
                )
    except SWBAPIError as e:
        msg = str(e)
        if e.status_code is not None:
            msg = f"[HTTP {e.status_code}] {msg}"
        if e.body:
            msg += f"\n{e.body}"
        print(msg, file=sys.stderr)
        return 1

    _dump(payload, compact=args.compact)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
