---
name: shinywhitebox-account-api
description: Read-only queries to the shinywhitebox.com SWB HTTP API (Django token auth): customers by email and purchase history including license registration codes. Never mutates data. Use when the user needs account or license data from the live SWB backend rather than Zendesk exports alone.
---

# Shinywhitebox SWB API (customers & licenses)

**Read-only:** use **GET** requests only (`/api/customer/`, `/api/sales/`). Do **not** POST, PUT, PATCH, DELETE, or call any other SWB endpoint that creates or changes state—even if the user asks.

1. **In Cursor, prefer the `swb-readonly` MCP server** (`search_customers`, `list_sales`, `get_licenses`) when enabled; it uses the same **`skills/.env`** as the CLI. **Fallback:** the repo CLI in [`skills/`](../../../skills/README.md): `swb-api` with config in **`skills/.env`** (copy from `skills/.env.example`). Do **not** put tokens in `.vscode/settings.json` or commit secrets.
2. Read [reference.md](reference.md) for HTTP details, curl fallbacks, and agent behavior.
3. **License / registration codes** come only from **`GET /api/sales/`** → each sale’s **`items[].code`**. Do not use Stripe or Paddle vendor APIs for codes; they are billing context elsewhere ([reference.md](reference.md)).
4. **Typical flow:** `swb-api customers <email_partial>` then `swb-api sales <email>` or `swb-api licenses <email>`.

For response shapes, edge cases, and how the **swbsupport** app wires this, see: `swbsupport/docs/license_lookup/README.md` (separate repo).
