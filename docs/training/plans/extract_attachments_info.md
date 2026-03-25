# Plan: attachment signals for experiment grading (stage 4) and reports

This plan is **design-only**: it describes how to surface **attachment-related metadata** during **ticket grading** (referred to here as **stage 4** in the experiment pipeline) and in the **experiment report**, so analyses can relate model behavior to **images/files** the reply model does not see as pixels.

**Context:** Gold agent replies in `comments[].body` often say “see attached screenshot” while the actual image lives in `comments[].attachments`. [ticket_answering_methodology.md §4–5](../ticket_answering_methodology.md) notes that **abstention** is appropriate when evidence is missing from text; attachment stats help **measure** how often that situation occurs.

---

## Goals

1. **Per labeled ticket** (row in `answers.jsonl` joined to `tickets.ndjson`): record structured facts about attachments on the **thread** and on the **gold** `comment_idx`.
2. **Expose** those facts in the **grading UI or step** at stage 4 (human or scripted checks), so graders can see “this ticket had 2 images on the gold reply” without opening Zendesk.
3. **Expose** aggregate and per-ticket fields in the **experiment report** (HTML or equivalent) alongside existing metrics—e.g. breakdown of scores when `gold_comment_has_attachment == true` vs false.

Non-goals for this plan: **downloading** image bytes, **vision** model inputs, or storing files in-repo (unless a later phase requires it).

---

## Data to extract (proposed schema)

For each `ticket_id` after join:

| Field | Type | Meaning |
|--------|------|--------|
| `attachment_count_thread` | int | Total attachments across all `comments[]` (or only `public` comments—policy flag). |
| `attachment_count_gold_comment` | int | Attachments on `comments[comment_idx]` specifically. |
| `attachment_mime_types_thread` | list[str] | e.g. `image/png`, `application/pdf` (from Zendesk metadata). |
| `body_references_attachment_phrase` | bool | Heuristic: gold comment `body` matches patterns like “attach”, “screenshot”, “image”, “see below” (tunable regex list). |
| `gold_comment_body_length` | int | Characters after strip (for context). |

Optional extensions:

- `requester_attachment_count` vs `agent_attachment_count` (by `author_id` heuristics).
- `ticket_has_inline_image_markdown` — body contains `![]` or `zendesk` image URLs already in text.

---

## Pipeline placement (stage 4)

**Stage 4 — ticket grading** (naming aligned with your experiment flow: e.g. after model answers are collected, when humans or scripts **score** each ticket):

1. **Input:** `ticket_id`, `comment_idx`, paths or handles to `tickets.ndjson` row and `answers.jsonl` row.
2. **Compute:** run **pure extraction** (no LLM): walk `comments[]`, index `comment_idx`, aggregate attachment arrays from Zendesk JSON.
3. **Attach** the structured record to the **grading record** (same object that holds scores, notes, or pass/fail).
4. **Display** in grading UI: short line, e.g. `Attachments: thread=3, gold=1 (image/png); body references file: yes`.

If grading is **batch-only** (no UI), write the same fields as **columns** in a CSV/JSONL next to grades for downstream report generation.

---

## Report integration (experiment HTML / summary)

1. **Per-ticket section:** if the report already has a block per ticket, add a subsection **“Attachments”** with the fields above (human-readable one-liner + optional table).
2. **Aggregate section:** 
   - % of tickets with `attachment_count_gold_comment > 0`
   - % with `body_references_attachment_phrase` true
   - Optional: stratify **grading outcome** or **loss** by these buckets (requires joining grades to extraction output).

3. **Versioning:** record **Zendesk API shape** and **heuristic regex version** in report footer so comparisons across experiment runs stay interpretable.

---

## Technical implementation sketch

1. **Parser module** (single function or small class): `attachment_features(ticket: dict, comment_idx: int) -> AttachmentFeatures`.
2. **Source of truth:** `tickets.ndjson` line for `ticket_id`; validate `comment_idx` in range.
3. **Tests:** fixtures with 0, 1, and many attachments; edge case `attachments: []` missing key.
4. **Wire** into whatever script currently builds the **grading payload** or **report JSON** (exact file names depend on repo layout—implement when executing this plan).

---

## Intuitive summary

**Why:** Support staff often point at pictures; the text-only reply model is “blind.” Counting attachments and “mentions” in the gold reply tells you **how often** the dataset expects answers that assume **non-text** evidence.

**Stage 4:** Graders (or checks) should see **at a glance** whether the ticket they’re scoring is **image-heavy**, without clicking into Zendesk—so human judgment and automated metrics can both say “this failure might be attachment-related.”

**Report:** Stakeholders see **how representative** text-only training is, and whether **abstention** or **vision** work should be prioritized next.

---

## Open decisions (when implementing)

- Count **private** comments or only `public: true`?
- Deduplicate attachment **ids** if the same file appears twice?
- Language-specific keywords for `body_references_attachment_phrase` (EN-only vs multi-language)?

---

## References

- [ticket_answering_methodology.md §4–6](../ticket_answering_methodology.md) — abstention, attachments question, empirical notes.
- Zendesk comment object: `attachments[]` with `content_type`, `file_name`, `url`, etc., in processed `tickets.ndjson`.
