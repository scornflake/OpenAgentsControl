# Phase 1 — Filtering, normalization, and module boundaries

**Goal:** Implement the ordered per-comment pipeline from [`../archive/rework_data_flow.md`](../archive/rework_data_flow.md) (lines 19–32) as **reusable code** callable for both **batch ingest** and **single-ticket inference**.

**Out of scope for this phase:** LLM summarization, quality grading, ShareGPT row assembly, platinum split, training CLI changes beyond wiring stubs if needed.

## Pipeline order (locked)

For **each** comment, in order:

1. **HTML strip** — BeautifulSoup; must run first so that all subsequent steps operate on plain text.
2. **Quoted reply / signature stripping** — integrate [Mailgun Talon](https://github.com/mailgun/talon) and optionally `email_signature_remover` as described in the spec.
3. **Zendesk body strip** — continue using [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml) and the existing strip pipeline (`body_strip.py`, `strip_pipeline.py`, etc.) as a **fallback / second pass** after Talon. Whether `strip_pipeline.py` can be trimmed or retired will be assessed during implementation; for now it stays.
4. **PII redaction** — Microsoft Presidio analyzer → anonymizer; replace detected spans with type-based placeholders (e.g. `[EMAIL]`, `[PHONE]`, `[PERSON]`). Placeholder values only need to be type-consistent, not numbered across a ticket.
5. **Normalization**
   - For **comment index 0**: combine **ticket subject** + main body into one message (spec line 30).

**Hint in spec:** After this pipeline, `comment[0]` means **filtered, normalized** text.

**Conversation rule:** Build the thread from **comments only**; do not fall back to ticket description (spec line 25).

## Architecture tasks

- Introduce a dedicated package or module (name TBD) e.g. `training.ingest` or `training.ticket_normalize` that exposes:
  - `normalize_comment(raw_comment, *, comment_index, ticket_subject_for_index_0_only, strip_config, ...) -> NormalizedComment`
  - Optionally `normalize_ticket(ticket_dict) -> NormalizedTicket` with a list of normalized comments.
- **Dependency management:** Add Talon, Presidio, BeautifulSoup (if not already), and optional `email_signature_remover` to the server's dependency set; document any system/heavy deps in server README.

## Tests (required for each major component)

Ship automated tests **in the same PR series** as the feature; do not defer to a later phase.

| Component | What to test | Notes |
|-----------|----------------|------|
| **HTML removal** | HTML-heavy comment → plain text; entities handled; runs before Talon. | BeautifulSoup edge cases (empty, malformed). |
| **Talon / signature path** | Input snippets with quoted blocks, email footers, "Get Outlook"-style lines → assert substantive output shape (substring presence/absence on stable fixtures). | Prefer **deterministic** fixtures; avoid asserting full Talon output if flaky — assert invariants instead. |
| **Body strip (`zendesk_body_strip.yaml`) integration** | After integration point is wired, config loads and rules apply as a second pass post-Talon. | Extend or mirror [`test_body_strip.py`](../../server/training/tests/test_body_strip.py) patterns. |
| **Presidio PII** | Strings with email, phone, name-like spans → type-based placeholders like `[EMAIL]`, `[PHONE]`, `[PERSON]`; no raw PII in output. | If CI cannot load heavy models, use **marked optional** tests (`pytest -m`) or mock Presidio with a thin interface tested separately. |
| **Subject + body merge (index 0)** | Index 0 includes subject; index > 0 does not duplicate subject. | Explicit multi-comment tickets. |
| **`normalize_comment` / `normalize_ticket` API** | Public functions return stable dataclasses/dicts; invalid inputs raise clear errors or documented behavior. | One test that runs **full pipeline order** on a composite fixture. |
| **No description fallback** | Ticket with empty comments but non-empty `description` → conversation does **not** silently use description as a comment. | Regression test locked to spec line 25. |

**Fixtures:** Keep under `server/training/tests/assets/` (or `tests/fixtures/ingest/`) as small `.json` / `.txt` snippets; no real customer data.

## Acceptance criteria

- [ ] Order of operations: HTML strip → Talon → body strip (fallback) → PII → normalization.
- [ ] No use of ticket `description` as a fallback for missing comment text in the normalized conversation.
- [ ] Unit tests cover edge cases (empty comment, HTML-only, index 0 vs index > 0).
- [ ] Public API is suitable for a later **single-ticket** code path (Phase 2).
- [ ] **Every new public function or class** in the normalizer package has at least one dedicated test file or clearly grouped test class.

## Likely touchpoints in repo

- [`server/training/zendesk/body_strip.py`](../../server/training/zendesk/body_strip.py), [`strip_pipeline.py`](../../server/training/zendesk/strip_pipeline.py)
- [`server/training/data/select_answers.py`](../../server/training/data/select_answers.py) — will **consume** normalized comments in Phase 2; may temporarily call into new normalizer behind a feature flag or new entrypoint.

## Risks

- Presidio + spaCy model sizes and CI runtime — consider lazy loading or optional dev-only full runs.
- Overlap between Talon and `strip_pipeline.py` — double-stripping is unlikely to cause data loss but may interact unexpectedly; confirm with tests on real-shaped fixtures before deciding whether to trim `strip_pipeline`.
