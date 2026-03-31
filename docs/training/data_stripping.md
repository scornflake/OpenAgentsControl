# Zendesk body stripping (Stage 2)

This document describes how ticket descriptions and comment bodies are normalized for training data: **what** gets removed, **where** the rules live, and **how** the pipeline is structured so it stays maintainable.

Downstream, stage 3 writes **`chatml.jsonl`** with Hugging Face **`messages`** built from this normalized text — field reference in [DATA_FORMAT.md](DATA_FORMAT.md).

## Where it runs

- **Stage 2 NDJSON** (`python -m training.zendesk to-ndjson`): after field projection, if **`diagnostics.drop_ticket_if_detected`** is set in [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml), `ticket_has_diagnostic_or_crash_noise` may **skip the entire ticket** (no NDJSON line) when SWB bundles, macOS crash pastes, crash-only subjects, etc. would be stripped — see [`body_strip.py`](../../server/training/zendesk/body_strip.py). Otherwise `apply_body_strip_to_record` mutates `ticket.description` and each `comments[].body`.
- **SFT export** (`export_sft`): the same probe runs on copied records; dropped tickets yield no row (`ticket_has_diagnostic_or_crash_noise` before strip).

Configuration file: [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml).

## Goals

1. **Remove noise** that does not belong in model training examples: marketing footers, email signatures, Discord invite lines, bare social links in the tail, and boilerplate salutations when they appear as signature-style tails.
2. **Stay conservative** where ambiguity is high (e.g. do not strip a lone `--` in the middle of a long ticket).
3. **Single source of truth**: post-strip checks in tests use the same rule parameters as production (`violations_post_strip` reads the `violations:` section of the YAML).

## High-level architecture

The implementation is split into small modules:

| Module | Role |
|--------|------|
| [`strip_config.py`](../../server/training/zendesk/strip_config.py) | Loads YAML into frozen dataclasses (`BodyStripConfig`, `SignatureStripConfig`, `PipelineConfig`, `ViolationsConfig`). Only `schema_version: 2` is supported. |
| [`strip_common.py`](../../server/training/zendesk/strip_common.py) | Shared line heuristics: person-name guess, salutation detection, `line_thanks_*` / `line_regards_*` helpers, HTML `<br>` normalization. |
| [`strip_violations.py`](../../server/training/zendesk/strip_violations.py) | `violations_post_strip(text, cfg.violations)` — returns human-readable messages if any “removal targets” remain. Used by integration tests and should stay aligned with the stripper. |
| [`strip_pipeline.py`](../../server/training/zendesk/strip_pipeline.py) | `strip_pipeline_run` — the actual ordered passes (see below). |
| [`body_strip.py`](../../server/training/zendesk/body_strip.py) | Public API: `load_body_strip_config`, `strip_one_text`, `strip_one_text_with_events`, `apply_body_strip_to_record`, `ticket_has_diagnostic_or_crash_noise`. |

### Data flow

```mermaid
flowchart LR
  yaml[zendesk_body_strip.yaml]
  load[load_body_strip_config]
  pipe[strip_pipeline_run]
  viol[violations_post_strip]
  yaml --> load
  load --> pipe
  load --> viol
```

- **Stripping** uses `signature` + `pipeline` (+ `violations` for footer line length / tail sizes where shared).
- **Verification** uses `violations` only (regexes and `tail_lines_*` must match what you care about in corpus tests).

## Normalization (always first)

Before any rule runs, text is normalized:

- `\r\n` / `\r` → `\n`
- HTML `<br>` (and variants) → newline

This keeps HTML Zendesk bodies comparable to plain-text rules.

## Early boilerplate (before reply headers and signature)

After diagnostics and `normalize_text`, and **before** `On … wrote:` reply-header stripping and forwarded-message handling:

1. **Zendesk web follow-up opener** — [`strip_zendesk_followup_prefix`](../../server/training/zendesk/strip_common.py) when `boilerplate.strip_followup_opener` is true (leading `This is a follow-up to your previous request #…`).
2. **Reply-above delimiter** — [`strip_reply_above_delimiter_block`](../../server/training/zendesk/strip_common.py) when `boilerplate.strip_reply_above_delimiter` is true: find the first **whole line** that is a Zendesk `##- Please type your reply above this line -##` or `-- Please reply above this line --` (optional leading `>` / `>>` for nested quotes). Remove **all text above** that line, then the delimiter line, then optionally peel leading CC registration and long dash-separator lines within `boilerplate.reply_above_max_lines_below` (set to `0` to disable that peel). This is **not** implemented via footer `pipeline.substring_markers`. A rare nested-email trade-off can drop non-boilerplate text above a nested delimiter; see project notes.

Config keys live under `boilerplate:` in [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml).

## Pipeline order (one “round”)

The outer loop runs up to `pipeline.max_rounds` times. Each iteration applies the same sequence until the string stops changing:

1. **Line-start trailers** — In the last `line_start_in_last_n_lines` lines, if a line starts with one of `line_start_markers` (after leading spaces), cut **from that line to end of text**. Typical use: Discord invite lines below a short signature.
2. **Marketing `**` lines** — If any line starts with `**` and matches `marketing_star_bad_regex`, cut **from that line through EOF** (removes long markdown footers that appear above the true end of the message).
3. **Tail name + company** (×2 positions in the chain) — Last-two-lines heuristic: person-like line + company substring; optional removal of a lone `--` above them. Gated by `_prefix_allows_signature_strip` (see below).
4. **Regards + comma name/company** — Scans for `Name, shinywhitebox`-style lines and a closing line above; can match blocks **not** at the very end (e.g. before Zendesk boilerplate). Uses the same prefix gate.
5. **Footer substring markers** — Within the last `footer_substring_last_lines` lines only, find the **earliest** (in document order) occurrence among `substring_markers` and cut from that index to EOF.
6. **Follow Us in footer** — In the last `violations.tail_lines_footer` lines, if any line contains `follow` + `us` (case-insensitive), cut from **that line** to EOF.
7. **Tail name + company** (again) — Catches name/company exposed after footer cuts.
8. **Footer “bad” lines** — Within the footer tail window: drop lines that are bare `http(s):` URLs, markdown image/link rows, or **short** lines (≤ `max_short_footer_line`) containing `social_host_regex`. Long spam lines are not stripped on host mention alone.
9. **Thanks / closing cleanup** — Removes trailing thanks-only lines, `Thanks, <name>` / `Regards, <name>` patterns (with heuristics to avoid “Thanks for …”), salutation + person-name pairs in the salutation tail, and standalone closing lines in the tail window, with special cases so short threads like `Hi` + Regards are not destroyed (see code).

**Once per run (before the loop):** **`--` signature block`** — If a line equals `delimiter_line`, sits in the last fraction of lines, has enough prefix, and a company line appears within `max_lines_after_delimiter`, strip from `--` upward through the prior content (classic email signature).

## Prefix gating (`min_prefix_chars` and friends)

Signature-related strips use `signature.min_prefix_chars` as the main “enough real content before the signature” threshold. The pipeline also implements `_prefix_allows_signature_strip`:

- If prefix length ≥ `min_prefix_chars`, allow strip.
- If the prefix is **exactly** the stripped line `Hi` (unit-test case for a two-line stub), **do not** strip.
- Otherwise, if prefix length ≥ 2, allow strip (covers very short but non-`Hi` preambles such as a single character or emoji line plus newline, which appear in real tickets).

This keeps tests stable while still stripping minimal replies that include a full Regards + company block.

## Violations section (integration tests)

[`test_body_strip_tickets_ndjson`](../../server/training/tests/test_body_strip_tickets_ndjson.py) runs `violations_post_strip` on every stripped field. The checks include:

- **Marketing `**` lines** — Line starts with `**` and matches `bad_star_marketing_regex`.
- **Thanks / Regards patterns** — Same helpers as the stripper where applicable; tail-scoped closing salutations in the last `tail_lines_salutation` lines.
- **Follow Us** — Substring `follow` + `us` anywhere in the joined last `tail_lines_footer` lines.
- **Footer links** — Bare URL lines, markdown link/image patterns, short lines with social hosts.

When adding a new strip rule, update **both** the pipeline (so text is removed) and **violations** (so the test encodes the intent). Keep `bad_star_marketing_regex` and `marketing_star_bad_regex` **identical** unless you intentionally want tests and stripper to disagree.

## Updating rules safely

1. Edit [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) (comments in-file explain major knobs).
2. Run unit tests: `training.tests.test_body_strip`.
3. Run integration tests: `training.tests.test_body_strip_tickets_ndjson` (uses committed `assets/tickets.ndjson`).
4. If the corpus regresses, either tune YAML/markers or refresh the NDJSON from a new Stage 2 run after intentional policy changes.

## Related docs

- [`DATA_FORMAT.md`](DATA_FORMAT.md) — broader data layout.
- [`sft_data_flow_and_prompt_contracts.md`](sft_data_flow_and_prompt_contracts.md) — export path that applies stripping.
