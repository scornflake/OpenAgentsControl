# Ingest follow-up: noisy multi-turn SFT content (openai-4o)

**Status:** planning draft.

**Context:** Multi-turn SFT rows can still contain long quoted email, reseller boilerplate (e.g. Paddle), diagnostic / system-report dumps, and repeated stock agent templates (e.g. Catalina / 32-bit EOL blocks). This doc is a follow-up to alignment fixes such as [`only_assistant` / `gold_from_role`](poor_performance/poor_performance_fix.md) (supervised span) and focuses on **content noise** and **what additional filtering or stripping to add**.

**Related:** [`docs/plans/poor_performance_fix.md`](poor_performance/poor_performance_fix.md), [`server/training/data/export_sft.py`](../../server/training/data/export_sft.py), [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml).

---

## What the codebase already does

- **Stage 2 body strip** ([`server/training/zendesk/strip_pipeline.py`](../../server/training/zendesk/strip_pipeline.py), [`server/config/zendesk_body_strip.yaml`](../../server/config/zendesk_body_strip.yaml)): HTML→text, SWB/crash diagnostic stripping ([`server/training/zendesk/strip_diagnostics.py`](../../server/training/zendesk/strip_diagnostics.py)), Zendesk follow-up / reply-above delimiters, `On … wrote:` reply-header tail cuts, signatures, etc.
- **Whole-ticket drop** when diagnostics would fire (`drop_ticket_if_detected`) via [`ticket_has_diagnostic_or_crash_noise`](../../server/training/zendesk/body_strip.py) in [`to_ndjson`](../../server/training/zendesk/to_ndjson.py).
- **Per-field size gate:** [`skip_reason_oversized_fields`](../../server/training/zendesk/ticket_field_tokens.py) + [`filter-oversized-processed`](../../server/training/data/filter_oversized_processed.py) drops tickets when **any** of `ticket.description` or a **single** `comments[i].body` exceeds `--max-field-tokens`.
- **Stage 5 export** ([`export_sft.py`](../../server/training/data/export_sft.py)): explicitly **does not** run body strip (Phase 4 spec); it only selects/splits rows (quality, suppressed, `only_assistant`, etc.). Anything in `chatml.jsonl` is what SFT sees.

---

## What still shows up in data (and why)

From inspection of `server/data/datasets/openai-4o/sft/train.jsonl` and the strip implementation:

1. **Huge macOS / app “system report” style dumps**  
   SWB detectors key off banners like `MACHINE DETAILS` / `APP AND LICENSING DETAILS`. Real tickets can use **alternate headings** (e.g. iShowU Studio alert layout with `Machine Info` + `System Software Overview` and long `Bluetooth:` / `Graphics/Displays:` sections) that **do not** match those regexes, so the dump stays in normalized comments and becomes multi-turn `user` turns.

2. **Long quoted email / nested threads**  
   Reply-header stripping and reply-above delimiters remove a lot, but **multi-party threads** (customer ↔ Paddle ↔ customer) can leave **large** middle blocks when the cut point is ambiguous or the format does not match configured patterns.

3. **Reseller boilerplate (e.g. Paddle)**  
   There is no dedicated Paddle handoff-template stripper under `server/training/zendesk/`. That text survives as **user** content.

4. **Repeated stock “Catalina / 32-bit EOL” agent blocks**  
   These are **valid agent gold** repeated across many tickets. Addressing them means **deduplication / template suppression**, not diagnostic stripping.

5. **Typos**  
   Not removed by structural filters; fixing them would be a separate rewrite or post-process (out of scope unless explicitly desired).

---

## Recommended approach (layered)

### A. Measure first (on current `chatml.jsonl` or `sft/*.jsonl`)

Add a read-only analysis script (or one-off notebook) under `server/training/` or `scripts/` that reports, per row and in aggregate:

- **Total tiktoken count** on concatenated `messages` content (e.g. `o200k_base` to match rough training cost).
- **Quoted-line ratio:** fraction of lines matching `^\s*>`.
- **Hit flags (regex):** `Paddle`, `System Software Overview`, `Bluetooth:` / `Graphics/Displays:` in **user** turns, `Machine Info` section headers.
- **Gold assistant:** length percentiles; optional SimHash / MinHash or normalized paragraph hash to estimate **near-duplicate** agent replies (especially long EOL templates).

Use this to rank which lever (B vs C vs D) matters most before changing production strips.

### B. Ingest-time: extend diagnostic + boilerplate stripping (preferred)

**Goal:** shrink or drop noise **before** `chatml.jsonl` exists.

- **New diagnostic anchors** in [`strip_diagnostics.py`](../../server/training/zendesk/strip_diagnostics.py) (with tests in [`test_strip_diagnostics.py`](../../server/training/tests/test_strip_diagnostics.py)):
  - Treat **Apple System Report–style** blocks as removable when strong signals appear together (e.g. `System Software Overview` **and** repeated section headers above a length threshold), or distinct `Machine Info` / `Error` banner patterns from app alerts—calibrate on **real** samples from NDJSON, not only idealized SWB bundles.
  - Consider cutting from first such anchor **to EOF** (same strategy as existing SWB bundle cuts) to avoid leaving tails.
- **Optional reseller strip:** conservative regexes for common Paddle “forwarded to the seller” blocks, **gated** by high-precision phrases so legitimate user prose is not deleted.
- **Re-run** `to-ndjson` / ingest Phase 2 so `chatml.jsonl` regenerates.

**Trade-off:** Aggressive cuts can remove useful context; validate with manifest counters + manual spot-checks on flagged tickets.

### C. Coarse data gates (cheap, safe)

- **Tighten** [`filter_oversized_processed`](../../server/training/data/filter_oversized_processed.py) (`--max-field-tokens`) if analysis shows outliers drive mean sequence length. Drops **whole tickets**, not partial threads—good for extremes, bad for “mostly good + one huge paste.”
- **Optional export-sft gate** in [`export_sft.py`](../../server/training/data/export_sft.py): skip rows where total HF `messages` token count or sum of **user** turn tokens exceeds thresholds; record skip reason in `export_manifest.json` (similar to existing `skipped` buckets).

### D. Template / near-duplicate agent replies (EOL stock blocks)

- Build a **canonical hash set** of normalized (whitespace-collapsed) long agent replies with high frequency in `train.jsonl`, or similarity ≥ threshold to a reference library.
- **Policy (pick one):**
  - **Hard exclude** those rows from SFT (less repetition, less diversity).
  - **Cap frequency** (e.g. max N copies per template per split).
  - **Downweight** only if the trainer supports sample weights (would require trainer changes).

### E. Structural data bugs

Rows with **back-to-back `assistant`** turns (e.g. merged ticket text) are a **separate** ingest/ChatML issue—track under [`build_multi_turn_row`](../../server/training/ingest/chatml.py) / normalization; noise filters alone do not fix them.

---

## Suggested order of work

1. Run **measurement (A)** on `openai-4o` to rank problems by token volume and frequency.
2. Implement **B** for the largest bucket (likely non-SWB system dumps + optional Paddle), with golden tests from real redacted snippets.
3. Add **C** only where needed to catch extreme tails after B.
4. Decide policy and implement **D** if EOL duplication materially dominates training signal.

---

## Implementation checklist (optional)

- [ ] Analysis script: tokens, quote ratio, pattern hits, duplicate agent-template stats
- [ ] Extend `strip_diagnostics` (+ tests) for non-SWB system-report / app-alert layouts seen in openai-4o
- [ ] Evaluate high-precision Paddle/reseller patterns; add to strip pipeline if precision is acceptable
- [ ] Tune `filter-oversized-processed` and/or add export-sft max-tokens skip with manifest counters
- [ ] Choose policy for repeated EOL agent blocks; implement exclude/cap/frequency limit after metrics
