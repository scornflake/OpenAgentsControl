# Dataset server and review UI — design options

This document explores a **dynamic web stack** for reviewing experiment results and curating labels at dataset scale (on the order of **~6k rows** in `answers.jsonl` in the current labeled export). It treats only two **canonical inputs**:

- **`server/data/processed/tickets.ndjson`** — one ticket record per line (`ticket`, `comments[]`, etc.).
- **`server/data/experiments/<experiment>/answers.jsonl`** — one label row per `ticket_id` from the answer-selection run (`answered`, `comment_idx`, `comment_id`, summaries, confidence, etc.).

Everything else (overrides, confirmed eval sets, exports) is **derived** from those files plus your curation.

**Training objectives, splits, and recipe options (Approaches A–C, abstention, \(y_{\mathrm{none}}\), summary caveats)** are documented in [ticket_answering_methodology.md](training/ticket_answering_methodology.md). This file does not repeat that methodology; it only connects **UI and data plumbing** to it.

**Design constraints:** paginated (or cursor-based) row lists, load full `comments[]` on demand, server-side search/filter (`ticket_id`, date, `answered`, confidence, override state, confirmed-eval membership), and persistent overrides without mutating `answers.jsonl`.

---

## 1. Data model: two files + curation

### 1.1 `tickets.ndjson`

Canonical conversation export. Each line has `ticket` (e.g. `id`, `subject`, `description`, timestamps, tags) and **`comments[]`** in chronological order (`id`, `author_id`, `body`, `public`, `created_at`, attachments metadata).

**Size relationship:** the full NDJSON can be **larger** than the labeled set (e.g. on the order of **~11k** tickets vs **~6k** labeled rows in a recent snapshot—see [ticket_answering_methodology.md §6](training/ticket_answering_methodology.md#6-quick-empirical-notes-this-export-only)). Not every ticket has a row in `answers.jsonl`.

### 1.2 `answers.jsonl` (per experiment)

Immutable **machine output** for a given run (model, prompts, run metadata). Fields relevant to review and to downstream joins include at least **`ticket_id`**, **`answered`**, **`comment_idx`**, **`comment_id`**, **`confidence`**, and the LLM-written **`ticket_summary`** / **`comments_summary`** (treat as **noisy** auxiliary text per [ticket_answering_methodology.md §1.2](training/ticket_answering_methodology.md#12-answersjsonl-derived-labels)).

Treat the file as **read-only** in the UI; corrections go in overrides.

### 1.3 Overrides: user-curated corrections (new)

Store **deltas** keyed by `ticket_id` (and optionally `experiment` or a hash of the base `answers.jsonl` so you know what row you patched). Example fields:

- `answered` (bool, if changing)
- `comment_idx` (int, if changing which comment is the gold reference for the recipe)
- Optional: `comment_id` for consistency checks against `comments[]`
- `note`, `reviewer`, `updated_at`

**Merge rule:** `effective_label(ticket_id) = override ?? base_answers_row`. Missing override means “trust `answers.jsonl`.”

Implementation options:

| Storage | Pros | Cons |
|---------|------|------|
| **Append-only JSONL** (`overrides.jsonl`) | Git-diff friendly, simple backup | Need a clear last-write-wins or compaction policy per `ticket_id` |
| **SQLite** | Fast lookups and filters for the UI | Binary artifact; pair with export when you want text diffs |
| **Small YAML/JSON map** | Fine for tens of rows | Poor fit for thousands of edits |

A practical pattern is **SQLite for the app** plus optional **export to JSONL** for version control.

### 1.4 Human-confirmed eval / audit set (new)

Separate from fixing bad labels: a **fixed set of `ticket_id`s** (e.g. on the order of **100**) that you mark as **reviewed** for offline evaluation, regression checks, or calibration of “false automation” vs “false abstention” (see [ticket_answering_methodology.md §2](training/ticket_answering_methodology.md#2-train--test-methodology-shared-concerns)).

Persist as e.g. `eval_confirmed.json` with `ticket_ids`, purpose string, and optional link to a dataset bundle id.

Downstream **joins** (for any training approach in [ticket_answering_methodology.md](training/ticket_answering_methodology.md)) should use:

1. `tickets.ndjson` (filter to the ticket ids you need),
2. **merged** labels (answers + overrides),
3. A **split policy** aligned with [ticket_answering_methodology.md §2](training/ticket_answering_methodology.md#2-train--test-methodology-shared-concerns) — **ticket-level** splits, preferably **time-based** for deployment realism, **ticket-disjoint** train/test.

The server does not need to implement SFT losses or \(y_{\mathrm{none}}\) text; it needs to **serve consistent ids and merged labels** so export scripts can build Approach A / B / C datasets as described in [ticket_answering_methodology.md](training/ticket_answering_methodology.md).

---

## 2. Architecture options

### Option A — **Python-first (recommended starting point)**

**Stack:** [FastAPI](https://fastapi.tiangolo.com/) (or Flask) + **Jinja2** and/or **HTMX** + minimal JS; **SQLite** or JSONL for overrides.

**Pros**

- One process, one language, fits next to existing `server/` code.
- Straightforward to reuse ticket parsing and comment indexing.
- Fast to ship: paged list, detail endpoint, PATCH overrides.

**Cons**

- Very keyboard-heavy or spreadsheet-like UX needs more deliberate front-end work than a SPA—though HTMX reduces full-page reload churn.

**Fit:** Overrides, large-list browsing, confirming a fixed eval set, and triggering **export** or **train subprocesses** with pinned paths.

---

### Option B — **Python API + Next.js (or React) frontend**

**Stack:** FastAPI (REST or similar) + Next.js; API serves data and persists overrides; UI uses virtualized tables, filters, optimistic saves.

**Pros**

- Strong fit for **complex review UX** (filters, shortcuts, dashboards, multi-reviewer workflows).
- One API can serve future CLIs or automation.

**Cons**

- Two runtimes and two dependency graphs; more CI and deployment surface.

**Fit:** When the review surface is a **long-lived internal product**, not a solo script.

---

### Option C — **Python API + lightweight SPA (Vite + Vue/Svelte)**

Same API role as B with a smaller, non-Next front-end bundle.

**Pros:** Component ergonomics without Next’s framework weight.

**Cons:** Still two projects vs Option A.

---

## 3. Recommendation

| If you… | Prefer |
|--------|--------|
| Want something working quickly with minimal ops | **Option A** |
| Want a polished, multi-user review console | **Option B** |
| Want a SPA without Next | **Option C** |

**Suggested path:** **Option A** first: dataset manifest (paths to NDJSON + answers + override store), index or cache `answers.jsonl` by `ticket_id`, **paged rows** + **ticket detail**, **override upsert**, **confirmed eval list**. If the UI hits complexity limits, **keep the API contract** and swap the front end (B or C)—merge semantics stay stable.

---

## 4. API sketch (backend-agnostic)

| Endpoint | Behavior |
|----------|----------|
| `GET /datasets` | List bundles (ndjson path, answers path, experiment id, override backend). |
| `GET /datasets/{id}/rows?cursor=&limit=&q=` | Paged list; filters e.g. `answered`, has-override, in-confirmed-set, date range on ticket. |
| `GET /datasets/{id}/tickets/{ticket_id}` | Thread from NDJSON + merged label + override metadata. |
| `PATCH /datasets/{id}/overrides/{ticket_id}` | Upsert override fields. |
| `POST /datasets/{id}/eval-confirm` | Add/remove `ticket_id` from the confirmed eval set. |
| `POST /datasets/{id}/export` | Run a repo script that joins NDJSON + merged labels into **recipe-specific** artifacts (per [ticket_answering_methodology.md](training/ticket_answering_methodology.md)); write to a run directory with manifest (paths, git hash, answers hash). |
| `POST /datasets/{id}/train` (optional) | Subprocess or job runner invoking your training entrypoint with a frozen config—**loose** requirement; see below. |

---

## 5. Training kickoff (loose requirement)

Training **recipes** (full-thread vs summary-conditioned vs two-stage) and **metrics** live in [ticket_answering_methodology.md](training/ticket_answering_methodology.md). For this server:

- **Minimal:** button or CLI runs a **subprocess** with env and paths pinned; capture logs to a file.
- **Heavier:** queue workers only if multiple concurrent jobs or isolation matters.

Contract: **immutable inputs** for a run (exported bundle + config + data hashes), not live edits mid-job.

---

## 6. Security and deployment (short)

- **Local-only:** bind `127.0.0.1`, no auth.
- **Shared network:** add auth; treat NDJSON as sensitive operational data.
- **Secrets:** provider keys for training or labeling stay in env, not in override files.

---

## 7. Summary

| Piece | Role |
|-------|------|
| `tickets.ndjson` | Raw threads and metadata |
| `answers.jsonl` | Frozen labels per experiment |
| Overrides | Your corrections; merged when serving or exporting |
| Confirmed eval set | Fixed ticket ids for human sign-off / held-out analysis |
| Dynamic server | Pagination, lazy detail, server-side filters |
| **Option A** | Best cost/benefit to validate the workflow |

This keeps **only those two file types** as the ground-truth inputs, makes **curation** explicit, and stays aligned with the **data-only training discussion** in [ticket_answering_methodology.md](training/ticket_answering_methodology.md).
