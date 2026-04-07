# Understanding Stage 2: Raw Zendesk JSON → `tickets.ndjson`

This document walks through **Stage 2** of the Zendesk pipeline: converting per-ticket exports under `data/raw_zendesk/` into a single **newline-delimited JSON** file (default `data/datasets/tickets.ndjson`). It is aimed at reading the code in order.

**Naming note:** In docs and filenames, **`stage_2_audit.jsonl`** refers to **Phase 2 / select-answers audit output** (Stage 3), not Stage 2. Stage 2’s primary artifact is **`tickets.ndjson`**.

---

## 1. What Stage 2 does (one paragraph)

Stage 2 scans numeric `*.json` files from Stage 1 (`pull`), optionally **filters** spam / privacy / merged-shell tickets, **projects** each record to a whitelist of fields (`zendesk_export_fields.yaml`), **strips** email/HTML noise from `ticket.description` and `comments[].body` (`zendesk_body_strip.yaml`), optionally **validates** that agent comment authors appear in `zendesk_author_ids.yaml`, **drops** tickets that exceed per-field token limits (`tiktoken`), and **writes** one compact JSON object per line to the output path using an **atomic replace** from a temp file.

---

## 2. Where Stage 2 sits in the pipeline

```mermaid
flowchart LR
  S1["Stage 1: pull\nraw_zendesk/{id}.json"]
  S2["Stage 2: to-ndjson\ntickets.ndjson"]
  S3["Stage 3: select-answers\nchatml + audit"]
  S1 --> S2 --> S3
```

- **Stage 1** writes `{ "fetched_at", "source", "ticket", "comments", … }` per file; see `training/zendesk/pull.py` (root metadata includes `fetched_at` and `source`).
- **Stage 2** reads those files and emits **one line per ticket** in NDJSON form.
- **Stage 3+** consume `tickets.ndjson` as the shared ticket store for labeling and training prep.

---

## 3. Entry points

| Layer | Path / command |
|-------|------------------|
| Shell wrapper | `server/2-zendesk-to-ndjson.zsh` — `cd`s to `server/`, prefers `.venv/bin/python`, runs `python -m training.zendesk to-ndjson` |
| CLI | `training/zendesk/cli.py` — subparser `to-ndjson` |
| Implementation | `training/zendesk/to_ndjson.py` — `run_to_ndjson()` |

The shell script is intentionally thin; all behavior lives in Python.

---

## 4. CLI surface (`to-ndjson`)

Defined in `training/zendesk/cli.py`:

| Flag | Role |
|------|------|
| `--data-dir` | Input directory (default `data/raw_zendesk`) |
| `--output` | NDJSON path (default `data/datasets/tickets.ndjson`) |
| `--full` | Emit **full** stored JSON objects: **no** field projection and **no** body-strip (ignores `--fields-config` / body-strip config paths for behavior) |
| `--fields-config` | YAML whitelist (default `config/zendesk_export_fields.yaml`) |
| `--body-strip-config` | YAML strip rules (default `config/zendesk_body_strip.yaml`); ignored with `--full` |
| `--body-strip-verbose` | Log each strip event to stderr (`ticket_id`, field path, kind, detail) |
| `--validate-agent-authors` | Require every non-requester `comments[].author_id` to exist in `--authors-config` |
| `--authors-config` | Default `config/zendesk_author_ids.yaml` |
| `--max-field-tokens` | Skip ticket if `ticket.description` or any `comments[i].body` exceeds N tokens (`tiktoken` `o200k_base`); default `16384`; `0` disables |

---

## 5. High-level control flow in `run_to_ndjson`

```mermaid
flowchart TD
  A[Load configs] --> B[Enumerate numeric *.json]
  B --> C{For each file}
  C --> D[Parse JSON]
  D --> E{skip_reason_for_stored_export?}
  E -->|yes| SkipSpam[Skip + count reason]
  E -->|no| F{--full?}
  F -->|yes| M[Use record as-is]
  F -->|no| G[project_record]
  G --> H{diagnostic drop?}
  H -->|yes| SkipDiag[Skip diagnostic_or_crash]
  H -->|no| I[apply_body_strip_to_record]
  I --> J{--validate-agent-authors?}
  J -->|yes| K[validate_agent_comment_authors]
  J -->|no| L[Token check]
  K --> L
  L -->|oversized| SkipOS[Skip oversized_*]
  L -->|ok| N[json.dumps + validate_line_roundtrip]
  N --> O[Append line to temp file]
  O --> C
  SkipSpam --> C
  SkipDiag --> C
  SkipOS --> C
  C -->|done| P[os.replace temp → output]
```

**Fail-fast:** Any JSON parse error, projection error, or failed round-trip validation **aborts the whole run** (exit non-zero) after printing to stderr. There is no partial output file at the final path until `os.replace` succeeds.

---

## 6. Sequence: one ticket file → one NDJSON line

```mermaid
sequenceDiagram
  participant FS as raw_zendesk/NNNN.json
  participant R as run_to_ndjson
  participant SP as spam.skip_reason_for_stored_export
  participant FC as fields_config.project_record
  participant BD as body_strip
  participant AU as authors_config
  participant TK as ticket_field_tokens
  participant OUT as tickets.ndjson.tmp

  R->>FS: read_text + json.loads
  R->>SP: skip_reason_for_stored_export(record)
  alt spam / SCRUBBED / merged_redirect
    SP-->>R: reason
    R->>R: continue (skip)
  end
  R->>FC: project_record (unless --full)
  R->>BD: ticket_has_diagnostic_or_crash_noise?
  alt drop_ticket_if_detected
    BD-->>R: true → skip entire ticket
  end
  R->>BD: apply_body_strip_to_record (mutate in place)
  opt --validate-agent-authors
    R->>AU: validate_agent_comment_authors
  end
  R->>TK: skip_reason_oversized_fields
  alt oversized
    TK-->>R: reason → skip
  end
  R->>OUT: write one JSON line + newline
```

---

## 7. Input discovery and identity checks

**File glob** (`_iter_ticket_paths` in `to_ndjson.py`):

- Lists `*.json` under `--data-dir`, sorted.
- Skips `sync_state.json`.
- **Only** files whose stem is **all digits** are tickets (`12345.json`).

**Filename vs `ticket.id`:** After projection, `_project_record_for_ndjson` asserts `projected["ticket"]["id"]` equals `int(path.stem)` so a misnamed file cannot silently corrupt joins.

---

## 8. Skip filters before projection (`spam.py`)

`skip_reason_for_stored_export(record)` returns a short string or `None`:

1. **`SCRUBBED`** — `ticket.subject == "SCRUBBED"` (privacy scrub).
2. **`spam`** — subject/description contain any default spam phrase (`DEFAULT_SPAM_PHRASES`); substring match, case-insensitive.
3. **`merged_redirect`** — last comment’s plain-text lead starts with Zendesk’s merged-duplicate notice (`MERGED_REDIRECT_PREFIX`).

These run on the **raw** record before projection/body-strip.

---

## 9. Field projection (`fields_config.py` + `zendesk_export_fields.yaml`)

`project_record(record, cfg)` builds:

- **Root keys** listed under `root.include` (typically `fetched_at`, `source`).
- **`ticket`** — only keys in `ticket.include`; required keys from `ticket.required` (or entire include list if `required` omitted).
- **`comments`** — array of objects projected with `comments.each.include` / `required`.
- **`ticket.tags`** — if `tags` is included, emitted value is **always `[]`** (global no-tags policy in config comments).
- **`ticket.via`** — if `ticket.via_pick` is set, `project_via_paths` keeps only dot-paths that exist (e.g. channel, `source.from.address`); missing branches are skipped without error.

Invalid or missing required keys raise **`ProjectionError`**, which aborts the run.

---

## 10. Body strip: modules and order

Body stripping is shared with other tooling; Stage 2 applies it via `apply_body_strip_to_record` in `body_strip.py`.

### 10.1 Per-field pipeline (text)

For each of `ticket.description` and `comments[i].body`:

1. **`strip_one_text_with_events`** → **`strip_pipeline_run_with_events`** (`strip_pipeline.py`).
2. **Subject** (`ticket.subject`) is not run through the full text pipeline; only **diagnostic subject** helpers may strip crash/CSAT-only subjects (`strip_crash_subject_line`, `strip_csat_subject_line`).

### 10.2 `strip_pipeline_run` phases (after `normalize_text`)

Order in `strip_pipeline.strip_pipeline_run` (simplified):

```mermaid
flowchart TD
  N[normalize_text\nCRLF, BOM, br→newline,\nhtml.unescape, BeautifulSoup → plain text]
  D[strip_diagnostic_noise]
  Z[strip_noise]
  B1[strip_zendesk_followup_prefix optional]
  B2[strip_reply_above_delimiter_block optional]
  RH[_strip_reply_header_tails\nOn … wrote:]
  FWD[_strip_forwarded_message_headers\nForwarded message]
  SIG[_strip_signature_block]
  LOOP[Iterative rounds: line trailers, marketing ** lines,\ntail name/company, footer markers,\nfollow-us, bad footer lines,\nSent from my…, thanks/regards tails]
  N --> D --> Z --> B1 --> B2 --> RH --> FWD --> SIG --> LOOP
```

- **`normalize_text`** (`strip_common.py`): normalizes newlines, strips BOM, converts `<br>` to newlines, HTML-unescapes, then **`html_markup_to_visible_text`** uses BeautifulSoup to extract visible text (drops `script`/`style`), collapses excessive newlines. Plain text without HTML-like tags passes through unchanged.
- **Diagnostics** (`strip_diagnostics.py`): SWB support-bundle banners, macOS crash pastes, stacktrace suffixes, fenced exceptions, etc. (large regex set; tuned on real tickets).
- **Noise** (`strip_noise.py`): reseller/canned/system patterns aligned with historical noise extraction; can **drop** whole messages or **strip** regions depending on flags in `NoiseStripConfig`.
- **Boilerplate** (`strip_common`): Zendesk follow-up opener; reply-above delimiter lines (Zendesk `##- Please type…` or `-- Please reply…`) with optional peeling of CC/dash lines below.
- **Reply headers / forwarded blocks** (`strip_pipeline.py`): iterative `On … wrote:` removal; Gmail-style forwarded message header collapse.
- **Signature + footer** (`strip_pipeline.py` + `strip_common` heuristics): `--` delimiter in last fraction of lines, company substring allowlist, tail name/company, regards/thanks closures, marketing `**` lines, footer URL/social cleanup, etc.

Configuration is **`schema_version: 2`** in `zendesk_body_strip.yaml`, loaded by `load_body_strip_config` in `strip_config.py` into frozen dataclasses (`BodyStripConfig` and nested sections).

### 10.3 Whole-ticket skip: `diagnostics.drop_ticket_if_detected`

When enabled, **`ticket_has_diagnostic_or_crash_noise`** (`body_strip.py`) runs **before** mutating the record:

- Compares **subject** against crash/CSAT strippers.
- Runs **diagnostic detectors** on description and each comment body (via `strip_diagnostic_noise` and whether it emitted events).

If any would change content, the ticket is **skipped** entirely with reason `diagnostic_or_crash` (logged on stderr). This avoids training on tickets that are mostly support dumps when policy says to exclude them.

---

## 11. Optional author validation (`authors_config.py`)

If `--validate-agent-authors`:

- Load `zendesk_author_ids.yaml` → `author_id` → display name map.
- **`ticket.requester_id` must be an int`**.
- Every comment with **`author_id != requester_id`** must appear in the map (staff replies). Missing IDs raise **`ProjectionError`** and abort the run.

Use this when you want CI or local runs to fail if a new agent ID slipped into exports before updating the YAML.

---

## 12. Token limit gate (`ticket_field_tokens.py`)

After all transforms:

- `skip_reason_oversized_fields` measures **`ticket.description`** and each **`comments[i].body`** with `tiktoken` encoding **`o200k_base`** (same constant as OpenAI-style chat models).
- First field exceeding `--max-field-tokens` wins; skip reason is `oversized_description` or `oversized_comment_{i}`.

Set `--max-field-tokens 0` to disable.

---

## 13. Output serialization

- Each line is `json.dumps(..., ensure_ascii=False, separators=(",", ":"))` — compact, UTF-8, **no** pretty printing.
- **`validate_line_roundtrip`** ensures the line has no embedded newlines and parses as non-null JSON — catches serialization bugs early.

**Atomic write:** content goes to a temp file in the output directory (`tempfile.mkstemp` with suffix `.ndjson.tmp`), then **`os.replace(tmp, out)`** so readers never see a half-written `tickets.ndjson`.

---

## 14. `--full` mode

With `--full`:

- No `FieldsConfig` / no `BodyStripConfig` loading for the main path.
- Each record is copied essentially as stored (`out_obj = dict(record)`), still subject to **spam skip** and **token gate** (unless you also need to reason about that — the code still runs token checks on the full object).

Use **`--full`** for debugging or rare cases where you need the entire Stage 1 payload in NDJSON form without projection/stripping.

---

## 15. Code map (where to read)

| Concern | Module |
|---------|--------|
| Orchestration | `training/zendesk/to_ndjson.py` |
| CLI | `training/zendesk/cli.py` |
| Field whitelist projection | `training/zendesk/fields_config.py` |
| Spam / merged skip | `training/zendesk/spam.py` |
| Token limits | `training/zendesk/ticket_field_tokens.py` |
| Apply strip to record | `training/zendesk/body_strip.py` |
| Strip pipeline phases | `training/zendesk/strip_pipeline.py` |
| Normalize / HTML / reply-above / salutation helpers | `training/zendesk/strip_common.py` |
| SWB + crash diagnostics | `training/zendesk/strip_diagnostics.py` |
| Noise patterns | `training/zendesk/strip_noise.py` |
| YAML → dataclasses | `training/zendesk/strip_config.py` |
| Post-strip violation checks (tests / debug) | `training/zendesk/strip_violations.py` |
| Author map validation | `training/zendesk/authors_config.py` |

Configs (under `server/config/` when run from `server/`):

- `zendesk_export_fields.yaml` — projection whitelist.
- `zendesk_body_strip.yaml` — strip pipeline (`schema_version: 2`).
- `zendesk_author_ids.yaml` — optional author allowlist for validation.

---

## 16. Tests and fixtures

- Integration tests cover body strip behavior against **`tickets.ndjson`-shaped** data; see `server/training/tests/assets/README.md` and the Cursor rule **tickets-ndjson-test-asset** — when Stage 2 output changes intentionally, copy `server/data/datasets/tickets.ndjson` to the test asset and run the listed pytest targets.

---

## 17. Related documentation

- [`docs/features/zendesk.md`](features/zendesk.md) — pipeline table and `to-ndjson` bullet summary.
- [`docs/training/DATA_FORMAT.md`](training/DATA_FORMAT.md) — `tickets.ndjson` field semantics and joins to later stages.
- [`README.md`](../README.md) — quick command reference for the whole pipeline.

---

## 18. End-to-end data shape (mental model)

Each line of `tickets.ndjson` is one JSON object:

```json
{
  "fetched_at": "<ISO8601>",
  "source": "zendesk",
  "ticket": { "id": 12345, "description": "…stripped plain text…", "subject": "…", "via": { … }, "tags": [], … },
  "comments": [ { "id": …, "body": "…", … }, … ]
}
```

Downstream stages join on **`ticket.id`** with labeling and SFT exports; keeping Stage 2 deterministic and well-tested keeps later stages simpler.
