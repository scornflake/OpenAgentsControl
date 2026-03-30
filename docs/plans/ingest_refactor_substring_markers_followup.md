# Post-ingest follow-up: `substring_markers` and related footer stripping

**When:** After the ingest refactor (normalize, ShareGPT, Phase 2 paths) is stable. Revisit together with [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md): both touch training/export hygiene; update this document if dataset layout or strip order changes before you execute it.

**Goal:** Capture evidence-backed candidates to extend [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) (`pipeline.substring_markers` and possibly `line_start_markers`), plus cases that need a **different** mechanism (regex pass, delimiter strip, or second Talon / `email_signature_remover` pass), not a naive substring.

---

## How `substring_markers` behaves (do not forget)

Implemented in [`strip_pipeline.py`](../../server/training/zendesk/strip_pipeline.py) as `_strip_footer_substring_markers`:

- Only the **last** `footer_substring_last_lines` lines (currently **8**, must stay aligned with `violations.tail_lines_footer`) are scanned.
- For each marker, the **rightmost** match in that window is found; among all markers, the **leftmost** cut position wins — everything from that index to EOF is removed.
- Markers must be **distinctive at signature start**. Over-broad strings (e.g. bare `gmail` in a `From:` line) will misfire; counts in raw data that include header lines are misleading.

---

## Data used for this audit

- **Source:** [`server/data/datasets/tickets.ndjson`](../../server/data/datasets/tickets.ndjson) (Zendesk export used for training).
- **Scale:** 7,646 tickets; **38,739** text fields counted (`ticket.description` + all `comments[].body`).
- **Method:** Frequency of strings in the **last 10–12 lines** of each field (approximate footer window), plus last-line-only patterns for mobile/email client footers.

---

## Already covered or covered elsewhere

| Topic | Notes |
|--------|--------|
| Gmail `---------- Forwarded message ---------` + `From:` / `Date:` / `To:` | **Forwarded strip** in `zendesk_body_strip.yaml` (`forwarded_strip`), not `substring_markers`. |
| AVG / “Virus-free” scanner line | **`Virus-free.www.avg.com`** already in `substring_markers` (after forward strip, footer window). |
| Zendesk web follow-up opener | `strip_zendesk_followup_prefix` in [`strip_common.py`](../../server/training/zendesk/strip_common.py) — only the leading follow-up template, not “reply above this line”. |
| `Sent from my …` (short line) | `_strip_sent_from_my_lines` + `line_is_sent_from_my_signature` — not the same as third-party “Sent from Yahoo Mail …” lines. |

---

## High-priority candidates for `substring_markers` (review + sample before/after)

Strings below appeared often in the **last 10 lines** of raw bodies. Add **one at a time**, re-run `violations_post_strip` / body-strip tests, and spot-check NDJSON rows.

| Marker or family | Approx. count (last 10 lines) | Risk / note |
|------------------|-------------------------------|-------------|
| Long underscore separator (`________________________________`) | **~338** | Strong visual “sig above” divider; **risk** if a user pastes ASCII art — check leftmost cut in footer window only. |
| `Please reply above this line` | **~147** | Zendesk email threading; often noise after the real message. Usually safe in footer window. |
| `Unsubscribe from this list` | **~156** | Marketing mailing-list footers; confirm you want to drop everything from this phrase (often entire tail). |
| `-----Original Message-----` | **~93** | Outlook-style delimiter; often starts a quoted block at the **end** — good candidate **if** the intent is to drop the quoted tail. |
| `Confidentiality Notice:` (line start) | **~43** last-line starts (similar in tail) | Legal boilerplate; **risk** if the ticket discusses confidentiality in prose — footer window mitigates. |
| `Get Outlook for iOS` / `Get Outlook for Android` | **~27** / **~10** (exact substring in last 8 lines) | Mobile Outlook ad/footer; consider **both** strings. |
| `Sent from Yahoo Mail for iPhone` (and variants) | **~35** tail hits for “Sent from Yahoo Mail” | Variants exist (`for iPhone` / `for Android`); may need 2 markers or a small regex later. |
| `Sent with Proton` / French Proton footers | **~39** “Sent with Proton”; **~38** last lines match Proton | e.g. `Envoyé avec la messagerie sécurisée Proton Mail.` — may need **multiple** locale strings. |
| `Sent from the all new AOL app` | **~81** last lines matching `sent from` include AOL; exact AOL app string rarer | Consider a dedicated substring if stable. |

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

1. Re-run this audit on the **current** `tickets.ndjson` after the next full export (counts drift).
2. For each new marker: add to `substring_markers`, run [`test_body_strip.py`](../../server/training/tests/test_body_strip.py) and any integration tests that assert `violations_post_strip` is empty on fixtures.
3. Spot-check tickets that **only** contain the marker in the middle of the body (false positive search).
4. If `answers.jsonl` / `stage_2_audit.jsonl` naming migration is done per [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md), update any scripts that diff “before strip / after strip” so they still point at the right artifacts.

---

## Related

- [`ingest_refactor_rename_answers_jsonl.md`](ingest_refactor_rename_answers_jsonl.md) — rename and fallback behavior for audit files.
- [`zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) — `forwarded_strip`, `substring_markers`, `footer_substring_last_lines`.
