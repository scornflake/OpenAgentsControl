# Post-ingest follow-up: `substring_markers` and related footer stripping

**When:** After the ingest refactor (normalize, ShareGPT, Phase 2 paths) is stable. Revisit together with [`ingest_refactor_rename_answers_jsonl.md`](../completed/ingest_refactor_rename_answers_jsonl.md) (completed rename / audit naming); update this document if dataset layout or strip order changes before you execute it.

**Goal:** Capture evidence-backed candidates to extend [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) (`pipeline.substring_markers` and possibly `line_start_markers`), plus cases that need a **different** mechanism (regex pass, delimiter strip, or second Talon / `email_signature_remover` pass), not a naive substring.

---

## How `substring_markers` behaves (do not forget)

Implemented in [`strip_pipeline.py`](../../server/training/zendesk/strip_pipeline.py) as `_strip_footer_substring_markers`:

- Only the **last** `footer_substring_last_lines` lines (currently **8**, must stay aligned with `violations.tail_lines_footer`) are scanned.
- Matching is **case-insensitive** (`region.lower().rfind(marker.lower())`).
- For each marker, the **rightmost** match in that window is found; among all markers, the **leftmost** cut position wins — everything from that index to EOF is removed.
- Markers must be **distinctive at signature start**. Over-broad strings (e.g. bare `gmail` in a `From:` line) will misfire; counts in raw data that include header lines are misleading.

---

## Data used for this audit

- **Source:** Post–stage-2 [`server/data/datasets/tickets.ndjson`](../../server/data/datasets/tickets.ndjson) (what `to-ndjson` emits after the body pipeline — this is what downstream ingest sees).
- **Scale (2026-03-31):** **7,646** tickets; **38,739** text fields (`ticket.description` + all `comments[].body`).
- **Method:** Count substring hits per field in the **last 10 lines** (trend / table below). **Implementation** only considers the **last 8 lines** (`footer_substring_last_lines` / `violations.tail_lines_footer`) — use last-8 counts for go/no-go on `substring_markers`. Where noted, full-field and last-8 counts differ.

---

## Already covered or covered elsewhere

| Topic | Notes |
|--------|--------|
| Gmail `---------- Forwarded message ---------` + `From:` / `Date:` / `To:` | **Forwarded strip** in `zendesk_body_strip.yaml` (`forwarded_strip`), not `substring_markers`. |
| AVG / “Virus-free” scanner line | **`Virus-free.www.avg.com`** already in `substring_markers` (after forward strip, footer window). |
| Zendesk web follow-up opener | `strip_zendesk_followup_prefix` in [`strip_common.py`](../../server/training/zendesk/strip_common.py) — only the leading follow-up template, not “reply above this line”. |
| `Sent from my …` (short line) | `_strip_sent_from_my_lines` + `line_is_sent_from_my_signature` — not the same as third-party “Sent from Yahoo Mail …” lines. |

---

## `Please reply above this line` — not a `substring_markers` candidate

Legacy table listed ~147 hits in “last 10 lines” of **raw** bodies; on **current** post–stage-2 NDJSON:

- Full field, case-insensitive: **147** hits (unchanged order of magnitude).
- Last 10 / last 8 lines: **0** hits — the phrase appears at **line 1–3** (email boilerplate **above** the customer message), e.g. `-- Please reply above this line --`.

Footer-only `substring_markers` would be a **no-op**. Handle via a **different** mechanism later (top-of-body strip, forwarded-style pass, or explicit delimiter design) — **out of scope** for footer `substring_markers`.

---

## Candidates for `substring_markers` (measured 2026-03-31)

Add **one at a time**, re-run `violations_post_strip` / body-strip tests, and spot-check NDJSON rows.

| Marker or family | Last 10 lines (case-sensitive probe) | Last 8 lines (CI, selected) | Risk / note |
|------------------|--------------------------------------|-----------------------------|-------------|
| `Unsubscribe from this list` | 148 | **~144** (CI) | Marketing tails; strong candidate. |
| Long underscore (`________________________________`, 32 chars) | 227 | (similar) | ASCII art false positives — footer window only. |
| `-----Original Message-----` | 65 | (similar) | Drops quoted tail at end — confirm product intent. |
| `Sent with Proton` | 37 | | French/locale variants may need more strings later. |
| `Get Outlook for iOS` | 29 | | Pair with Android. |
| `Get Outlook for Android` | 10 | | |
| `Sent from Yahoo Mail for iPhone` | 22 | | Variants (`for Android`) may need a second string. |
| `Confidentiality Notice:` | 9 | | Legal boilerplate; risk if ticket discusses confidentiality in prose. |
| `Sent from the all new AOL app` | 2 | | Low frequency, exact string. |

**Executed in config:** see `pipeline.substring_markers` in [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) — markers below were added per this plan (keep list in YAML as source of truth).

**Spot-check (2026-03-31, post-add):** Footer-only scanning means mid-body hits do **not** strip. On current `tickets.ndjson`, for the 32-char underscore line: **222** fields had the marker in the **last 8** lines (eligible), **116** had it only **earlier** in the body (no footer cut). For `-----Original Message-----`: **65** in last 8, **28** only earlier.

---

## Better handled outside `substring_markers` (or needs design)

| Pattern | Why |
|---------|-----|
| `Best Regards,` / `Kind regards` | Already partially present; **very** common in real prose — expanding can delete content. Prefer salutation/tail logic (`_strip_tail_thanks_and_closings`, name/company blocks). |
| `Thanks,` / `Thank you,` | High hit rate in **substance**, not only sigs — poor substring markers. |
| ESET / antivirus / “scanned by” **inside** forwarded bodies | Often part of the quoted email, not the last 8 lines of the *whole* comment — forward strip + Talon may apply; do not duplicate broad `eset`-style markers. |
| Multi-line corporate disclaimers (paragraphs) | Single substring may leave orphan lines; may need a dedicated block strip or ML. |
| Second pass of Talon / `email_signature_remover` | Defer to [`normalize.py`](../../server/training/ingest/normalize.py) only after forward strip + current pipeline still leave nested sigs in real ShareGPT samples. |

---

## Suggested execution checklist

1. Re-run frequency audit on **current** `tickets.ndjson` after major exports (counts drift).
2. For each new marker: add to `substring_markers`, run [`test_body_strip.py`](../../server/training/tests/test_body_strip.py) and integration tests that assert `violations_post_strip` is empty on fixtures (e.g. `test_body_strip_tickets_ndjson` if present).
3. Spot-check tickets that **only** contain the marker in the middle of the body (false positive search).
4. Audit JSONL naming is standardized on **`stage_2_audit.jsonl`** (see completed rename plan); scripts that diff before/after strip should reference current artifact names.

---

## Related

- [`ingest_refactor_rename_answers_jsonl.md`](../completed/ingest_refactor_rename_answers_jsonl.md) — historical rename / audit file naming.
- [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) — `forwarded_strip`, `substring_markers`, `footer_substring_last_lines`.
