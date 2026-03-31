# OpenAI-compatible rate limits (stage 3 / `select-answers`)

Client behavior for `provider: openai_compat` is implemented in [`server/training/data/providers/openai_compat_provider.py`](../../server/training/data/providers/openai_compat_provider.py). The authoritative product documentation is [Rate limits | OpenAI API](https://developers.openai.com/api/docs/guides/rate-limits).

## Strategy

1. **Primary:** Retry transient failures (including HTTP **429** and rate-limit errors) with **exponential backoff**, **jitter**, and respect for **`Retry-After`** when present. Defaults come from each named endpoint in [`server/config/openai_endpoints.yaml`](../../server/config/openai_endpoints.yaml) (`retry_*` keys).

2. **Optional:** **Proactive** client-side RPM/TPM pacing (`_sleep_for_pacing`) before each request. Named endpoints set **`proactive_pacing`** (default **true** if omitted). For **api.openai.com** endpoints in this repo, **`proactive_pacing: false`** is recommended so the client does not over-throttle; limits are enforced by the API, with backoff handling bursts.

## Token estimation (pacing only)

When proactive pacing is enabled and `rate_limit_tpm` is finite, the client uses a **rough** heuristic: `len(system) + len(user)` via `// 4` plus the configured **`max_tokens`** ceiling. This is **not** the same as tokenizer-accurate counts used for billing or API TPM.

The OpenAI guide recommends setting **`max_tokens`** close to expected completion size because limits reflect **`max_tokens`** and character-based request estimates; oversizing **`max_tokens`** wastes headroom in limit accounting.

## `llm_response` field and observed completion sizes

The raw gold-selection JSON from the LLM is stored as **`llm_response`** on audit rows in **`stage_2_audit.jsonl`**, not in **`chatml.jsonl`** (ChatML rows carry `messages` and quality metadata only). See [`DATA_FORMAT.md`](DATA_FORMAT.md).

**Characters are not tokens.** String lengths below are **character counts** for the JSON string in `llm_response`. OpenAI TPM limits use **tokens** from the model tokenizer; `chars ÷ 4` is only a rough scale.

For the `openai-4o` dataset snapshot analyzed for this doc:

| Metric | Value |
|--------|--------|
| Longest `llm_response` | **718** characters |
| `ticket_id` | **61443** |
| Approximate p50 / p95 | ~450 / ~561 characters |

Consider lowering **`generation.max_tokens`** in the dataset `configuration.yaml` (for example toward **512–1024**) if you do not need a large completion ceiling; align with the OpenAI guide and reduce pessimistic client-side TPM estimates when proactive pacing is enabled.

## Configuration keys

| Key | Location | Meaning |
|-----|----------|--------|
| `proactive_pacing` | `openai_endpoints.yaml` per endpoint | If `false`, skip pre-request RPM/TPM sleeps; still use retry backoff on 429. |
| `rate_limit_rpm` / `rate_limit_tpm` | Same | Used only when `proactive_pacing` is `true` (or omitted as default `true`). Use `infinite` to disable that dimension. |
| `retry_max_retries`, `retry_base_seconds`, `retry_max_seconds`, `retry_jitter_seconds` | Same | Backoff parameters for retryable API errors. |
