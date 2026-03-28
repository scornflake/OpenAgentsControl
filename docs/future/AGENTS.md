# `docs/future/` — backlog and scratch notes

This directory is a **private backlog**: half-formed ideas, research snippets, and “maybe later” notes. It is **not** a product spec, committed roadmap, or architectural source of truth.

## What to use instead for real behavior

When coding, debugging, or explaining how the system works, treat these as authoritative:

- Code under `server/`, configs, and scripts
- Non-`future` docs under `docs/` (and repo `README`s where they exist)
- Tests and their fixtures

If something here conflicts with code or main docs, **the codebase and primary docs win**.

## How to use this folder

- **Humans:** Add or edit freely; no need to keep tone or structure uniform. Prefer linking out to issues or tickets when an idea becomes actionable.
- **Agents:** Do **not** infer requirements, APIs, or “current design” from files here. Do not refactor or change production code to match a note in `docs/future/` unless the user explicitly asks for that. You may summarize or organize these notes when asked.

## Related

- Near-term work often lives in [`docs/TODO.md`](../TODO.md) (still informal, but closer to day-to-day tasks than this folder).
