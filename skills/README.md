# SWB read-only API client (`swb-api`)

Small **read-only** CLI and Python package for the shinywhitebox.com **SWB HTTP API** (Django `Authorization: Token …`). It calls:

- `GET /api/customer/?email_partial=…` — search customers
- `GET /api/sales/?customer__email=…` — purchase history; **license / registration codes** are on each line item’s **`code`** field (`items[].code`)

This tool does **not** call Stripe, Paddle’s vendor API, or any mutating SWB endpoints.

## Isolation from `server/.venv`

The training stack uses [`server/.venv`](../server/) separately. **Do not** install this package into `server/.venv`. Use a **dedicated** virtualenv under this directory:

```bash
cd skills
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -e .
```

If `server/.venv` is active, run `deactivate` (or a new shell) first so `pip` and `swb-api` use `skills/.venv`.

Requires **Python 3.10+**.

## Configuration (`skills/.env`)

1. Copy the example file:

   ```bash
   cp .env.example .env
   ```

2. Edit **`.env`** and set:

   - `SWB_API_BASE` — e.g. `https://shinywhitebox.com` (no trailing slash)
   - `SWB_API_TOKEN` — your API token

3. **Do not commit `.env`.** It is listed in `.gitignore`.

The CLI loads this file automatically from the `skills/` directory (next to `pyproject.toml`), regardless of your current working directory. Optional flag: `--env-file /path/to/.env`.

Do **not** store tokens in `.vscode/settings.json` or other editor settings.

## CLI usage

```bash
swb-api customers neil@
swb-api sales 'user@example.com'
swb-api licenses 'user@example.com'
```

- **`customers`** — JSON array of customer rows (`id`, `email`, `name`, optional `stripe_customer_id`). No license codes.
- **`sales`** — JSON array of purchase history rows (typed models; includes `items` with `product_name`, `code`, etc.).
- **`licenses`** — JSON array of flattened rows with non-empty **`code`** (plus `sale_id`, `is_refunded`, `txn_id`, …).

Options:

- `--compact` — single-line JSON
- `--base-url URL` — override `SWB_API_BASE` for one run
- `--env-file PATH` — alternate dotenv file (for tests)

You can also run:

```bash
python -m swb_readonly customers neil@
```

## Python API

```python
from swb_readonly import SWBReadonlyClient
from swb_readonly.envutil import load_swb_env

load_swb_env()  # loads skills/.env
with SWBReadonlyClient(load_env=False) as client:
    customers = client.search_customers("neil@")
    sales = client.list_sales("user@example.com")
```

Types live in `swb_readonly.models` (`Customer`, `PurchaseHistory`, `PurchaseHistoryItem`, …).

## MCP server (Cursor)

After `pip install -e .` in `skills/.venv`, the server exposes read-only tools over stdio: `search_customers`, `list_sales`, `get_licenses`. It loads **`skills/.env`** the same way as the CLI (no tokens in MCP config).

Run manually from the **repository root**:

```bash
cd skills
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m swb_readonly.mcp_server
```

Or from the repository root **without** activating:

```bash
./skills/.venv/bin/python -m swb_readonly.mcp_server
```

Or use the console script:

```bash
swb-mcp
```

Register in **Cursor** (`~/.cursor/mcp.json`), for example:

```json
"swb-readonly": {
  "command": "/path/to/support-trainer/skills/.venv/bin/python",
  "args": ["-m", "swb_readonly.mcp_server"]
}
```

Adjust `command` to your clone path and venv Python.

## Further reading

- Cursor skill (agent guidance): [`.cursor/skills/shinywhitebox-account-api/`](../.cursor/skills/shinywhitebox-account-api/)
- Companion app doc (license flow): `swbsupport/docs/license_lookup/README.md` (separate repo)
