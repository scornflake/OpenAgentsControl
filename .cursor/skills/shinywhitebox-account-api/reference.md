# SWB HTTP API — customers & licenses

**Read-only:** this skill covers **GET** lookups only. Do not use the token to create, update, or delete records on shinywhitebox.com.

Ground truth for **license code strings**: the **SWB backend** only. Codes sit on **purchase / sales** rows under **`items[].code`**. Stripe and Paddle are not queried for keys in this flow; sales data may still carry Stripe- or Paddle-related ids for UI/links.

Canonical narrative and file pointers: **`/Users/neil/development/ai/swbsupport/docs/license_lookup/README.md`**.

## Python CLI (preferred)

Use the **`swb-api`** command from this repo’s [`skills/`](../../../skills/README.md) package.

1. **Isolate from `server/.venv`:** create **`skills/.venv`**, activate it, then `cd skills && pip install -e .` (see [`skills/README.md`](../../../skills/README.md)).
2. **`skills/.env`:** copy `skills/.env.example` to **`skills/.env`** and set `SWB_API_BASE` and `SWB_API_TOKEN`. Do **not** store these in `.vscode/settings.json`.
3. Commands:

   ```bash
   swb-api customers <email_partial>
   swb-api sales <customer_email>
   swb-api licenses <customer_email>
   ```

   **`licenses`** returns only line items with non-empty **`items[].code`**, flattened with sale metadata.

## Base URL

| Environment | URL |
|---------------|-----|
| Production | `https://shinywhitebox.com` |
| Dev (swbsupport default) | `https://localdev.shinywhitebox.com` |

Set **`SWB_API_BASE`** in **`skills/.env`** (no trailing slash). The client uses **`Authorization: Token <token>`** and **`Content-Type: application/json`**.

## Authentication

| Header | Value |
|--------|--------|
| `Authorization` | `Token <SWB_API_TOKEN>` |
| `Content-Type` | `application/json` |

401 ⇒ invalid or expired token.

## Endpoints

| Purpose | Request |
|---------|---------|
| Find customers by email fragment | `GET /api/customer/?email_partial={email}` — URL-encode the query value. |
| Purchase history (license codes, Paddle metadata from SWB) | `GET /api/sales/?customer__email={email}` — URL-encode the query value. |

Both return JSON with a **`results`** array (see swbsupport `SWBApiService` in `client/src/services/swbservice.ts`).

### Customer `results[]` (mapped in app)

Useful fields: **`id`**, **`email`**, **`name`**, optional **`stripe_customer_id`** (snake_case from API). **No license codes** in this response.

### Sales `results[]` (mapped in app)

- **`items`**: line items; each item can have **`code`** (the registration / license string when present).
- Other common snake_case fields on history rows include **`txn_id`**, **`product_name`**, **`is_refunded`**, optional **`paddle_subscription`**, etc.

Empty or missing **`code`** on an item ⇒ skip for “license row” style listings.

## curl examples (optional manual fallback)

Replace the base and token. Prefer **`skills/.env`** + **`swb-api`** for normal use. `-G` sends query params on a GET request; `--data-urlencode` handles encoding.

```bash
export SWB_API_BASE="https://shinywhitebox.com"
export SWB_API_TOKEN="your-token-here"
EMAIL="user@example.com"

curl -sS -G -H "Authorization: Token ${SWB_API_TOKEN}" -H "Content-Type: application/json" \
  "${SWB_API_BASE}/api/customer/" --data-urlencode "email_partial=${EMAIL}"
```

```bash
curl -sS -G -H "Authorization: Token ${SWB_API_TOKEN}" -H "Content-Type: application/json" \
  "${SWB_API_BASE}/api/sales/" --data-urlencode "customer__email=${EMAIL}"
```

## Agent behavior

- **Only** the GET flows documented above; refuse or redirect if the user wants mutations (refunds, edits, key rotation, etc.).
- Prefer **`swb-api`** and **`skills/.env`** over ad-hoc shell `export` or editor-stored tokens.
- Prefer **`email_partial`** for discovery when the exact address is unknown; use full email for **`customer__email`** when matching purchase history.
- Summarize **non-empty `items[].code`** with product/context from the parent sale row; note **`is_refunded`** when relevant.
- Do not claim license data came from Stripe or Paddle vendor APIs on this path.
