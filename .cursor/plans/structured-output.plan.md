---
name: structured-output
overview: Branch `structured-output` removes all local llama.cpp usage, keeps only HTTP API providers (OpenAI-compatible first; room for Claude/Anthropic), drops legacy line-based LLM output for JSON-schema-only parsing, and updates REFERENCE.md and prompts accordingly. No backward compatibility.
todos:
  - id: branch
    content: Create git branch `structured-output` from main (or current base)
    status: pending
  - id: remove-llama
    content: Remove LlamaCppProvider, llama-cpp-python from requirements, and resolve every remaining llama.cpp / GGUF / local-inference touchpoint (see inventory below)
    status: pending
  - id: api-providers
    content: Refactor to API-only LlmProvider(s); chat completions + response_format json_schema (OpenAI-compat); optional Anthropic adapter
    status: pending
  - id: json-only-pipeline
    content: JSON-schema-only prompt + parse path in select_answers; delete regex four-line contract
    status: pending
  - id: reference-prompts
    content: Rewrite select_answer.txt and REFERENCE.md for JSON examples; update tests and configs
    status: pending
isProject: false
---

# Structured output (API-only, no llama.cpp)

## Git workflow

- All work happens on a **new branch** named `**structured-output`** (create before other changes).

## Remove llama.cpp completely

**Delete / strip**

- `[server/training/data/providers/llama_cpp_provider.py](server/training/data/providers/llama_cpp_provider.py)` — delete file.
- `[server/training/data/providers/__init__.py](server/training/data/providers/__init__.py)` — remove `llama_cpp` from `get_provider`; error message lists only API providers.
- `[server/requirements.txt](server/requirements.txt)` — remove `**llama-cpp-python`** (and any comment that exists only for it).

**Inventory (must resolve in same effort — user asked for “all mention”)**


| Area                                                                         | Notes                                                                                                                                                                                                                                                                                 |
| ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `[server/training/generate_batch.py](server/training/generate_batch.py)`     | `from llama_cpp import Llama` — **remove or rewrite** to API-based generation, or delete script if unused.                                                                                                                                                                            |
| `[server/training/judge.py](server/training/judge.py)`                       | Same — **remove or migrate** to API judge.                                                                                                                                                                                                                                            |
| `[server/training/download_hf_gguf.py](server/training/download_hf_gguf.py)` | GGUF / llama-centric — **remove or narrow** to generic HF download if still needed for training stack only.                                                                                                                                                                           |
| `[server/training/data/cli.py](server/training/data/cli.py)`                 | Drop `**--allow-cpu`** (llama_cpp-only).                                                                                                                                                                                                                                              |
| Docs / examples                                                              | `[README.md](README.md)`, `[server/config/answer_selection.yaml](server/config/answer_selection.yaml)`, `[docs/training/DATA_FORMAT.md](docs/training/DATA_FORMAT.md)`, `server/4-visualize.*` examples, experiment READMEs — scrub `llama_cpp`, GGUF paths, baseline-llama3-centric copy unless historical only. |


If removing scripts would break an undocumented workflow, prefer **explicit deletion + README note** over leaving dead llama imports.

## API-based providers only (OpenAI, Claude, etc.)

- **No backward compatibility**: single output contract — **JSON matching a fixed schema** (fields aligned with today’s semantics: answered, best comment index, confidence, reasoning — exact keys TBD in code as the single source of truth).
- **Primary implementation**: extend / replace current OpenAI-compat path to use `**chat.completions.create`** with `**response_format`** / `**json_schema`** (not legacy `completions`).
- **Second provider (optional in first PR or follow-up)**: Anthropic **Messages** API with the same schema (map via their structured-output or JSON mode conventions — verify current Anthropic API for schema-constrained JSON).
- `**LlmProvider`**: stays minimal (`probe`, `query` returning string that is **JSON text**); or split `query_json` returning parsed dict — choose one style and use consistently.

## Pipeline and prompts

- `[server/training/data/select_answers.py](server/training/data/select_answers.py)`: remove **regex / four-line** `[parse_llm_response](server/training/data/select_answers.py)`; replace with `**json.loads` + schema validation** (e.g. `jsonschema` or Pydantic). Failures still go to `parse_failures.jsonl` with the same debugging intent.
- `[server/config/prompts/select_answer.txt](server/config/prompts/select_answer.txt)`: rewrite instructions for **JSON-only** output per schema (remove “four plain text lines / no JSON”).
- `[server/config/prompts/REFERENCE.md](server/config/prompts/REFERENCE.md)`: replace **literal four-line** examples (e.g. Ticket 31201 block) with **equivalent JSON objects** so prompt tuning notes stay accurate; update the template section for JSON.

## Tests

- `[server/training/tests/test_select_answers.py](server/training/tests/test_select_answers.py)`: **replace** line-format tests with JSON fixture tests; add schema-validation cases.

## Out of scope / follow-ups

- Migrating **Unsloth / training** stack off local inference is **not** implied unless those modules still import `llama_cpp` after the cleanup — then they must be fixed or removed as part of the inventory above.

