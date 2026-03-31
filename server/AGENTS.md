# Agent notes: `server/`

Guidance for changing this tree. Prefer **DRY**, **small clear code**, **tests for anything non-trivial**, and **clean breaks** over carrying legacy paths.

## Scope

- **Python**: `training/` (ingest, data prep, export, train/eval helpers). Entry points include `training/data/cli.py` and shell wrappers.
- **Shell**: numbered `*.zsh` scripts and `config/` YAML — orchestration and defaults, not duplicate business logic.
- **Data**: `data/datasets/` holds experiment/dataset configs; primary SFT input after stage 3 is **`chatml.jsonl`** (see `docs/training/DATA_FORMAT.md`). Treat large artifacts as inputs, not things to duplicate in code.

## DRY

- One source of truth for formats, defaults, and parsing. If two modules need the same rule, extract a shared function or module instead of copying.
- Config (YAML) and CLI should delegate to the same core functions; avoid parallel implementations “for scripts only.”
- Shell scripts should call Python for behavior; keep `.zsh` thin (paths, env, invoking modules).

## Backwards compatibility

- **Do not** preserve obsolete flags, file layouts, or duplicate code paths “for old runs.” Update scripts, configs, and docs in the same change when behavior or paths move.
- Prefer a single supported path; delete dead options and migration shims once callers are updated.

## Tests

- Add or extend tests when logic is **branchy, stateful, or easy to get wrong** (parsing, transforms, export shape, CLI wiring).
- Prefer fast unit tests under `training/tests/`; use `pytest -m pii` only when exercises need the Presidio/spaCy stack (see `pytest.ini`).
- Run from repo `server/` (or with `PYTHONPATH` set so `training` imports resolve): `pytest training/tests/`.

## Style

- **Concise**: short functions, early returns, minimal abstraction until a second real use case appears.
- Match existing naming and import style in the file you touch.
- Avoid drive-by refactors and unrelated edits; keep diffs focused on the task.
