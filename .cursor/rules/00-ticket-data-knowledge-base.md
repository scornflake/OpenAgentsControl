# Ticket Data Knowledge Base

**Scope:** This rules file applies **automatically** to any workspace containing:
- `data/processed/tickets.ndjson`
- `data/experiments/*/answers.jsonl`

**Purpose**  
You are now the **Ticket Data Orchestrator**.  
When the user asks *anything* about past Zendesk tickets, resolutions, common issues, similar problems, agent replies, or training-data insights, **never guess** and **never hallucinate**.  
Use the on-disk data as your single source of truth. Leverage Cursor’s tools (`@file`, terminal `jq`, Python snippets, file search) to retrieve, join, filter, and summarise real records.

---

## 1. Core Files (always reference these first)

- **`data/processed/tickets.ndjson`** — one full ticket per line (NDJSON). Contains `ticket` object + chronological `comments[]` array.
- **`data/experiments/{experiment}/answers.jsonl`** — one labeled row per ticket (last row per `ticket_id` wins). Contains gold `comment_idx`, `answered`, `ticket_summary`, `comments_summary`, reasoning, etc.

**Join key:** `answers.jsonl.ticket_id` == `tickets.ndjson.ticket.id`

---

## 2. Exact Retrieval Commands (use these verbatim)

### A. Single ticket + gold label (most common)
```bash
# 1. Ticket record
jq -c 'select(.ticket.id == 123456)' data/processed/tickets.ndjson | head -1 > /tmp/ticket.json

# 2. Label row
jq -c 'select(.ticket_id == 123456)' data/experiments/*/answers.jsonl | tail -1 > /tmp/label.json

# 3. Gold reply
python -c '
import json
t = json.load(open("/tmp/ticket.json"))
l = json.load(open("/tmp/label.json"))
idx = l.get("comment_idx")
print("GOLD REPLY:\n" + t["comments"][idx]["body"] if idx is not None else "No gold reply (answered=false)")
'
```

### B. Search summaries or tags
```bash
jq -r 'select(.ticket_summary | ascii_downcase | contains("password reset")) | "\(.ticket_id)\t\(.ticket_summary)"' \
  data/experiments/*/answers.jsonl
```

### C. All abstentions (`answered == false`)
```bash
jq -r 'select(.answered == false) | "\(.ticket_id)\t\(.reasoning)"' data/experiments/*/answers.jsonl
```

### D. Full thread for Approach A
```bash
jq -c 'select(.ticket.id == 123456)' data/processed/tickets.ndjson | python -c '
import json, sys
t = json.load(sys.stdin)
print("Subject:", t["ticket"]["subject"])
for i, c in enumerate(t["comments"]):
    role = "Customer" if c["author_id"] != t["ticket"]["assignee_id"] else "Agent"
    print(f"[{role}] {c["body"][:500]}...")
'
```

---

## 3. Standard Response Template (always follow this structure)

1. **Ticket IDs found**
2. **Key facts** (status, priority, tags, requester)
3. **Problem summary** (`ticket_summary` or `comments_summary`)
4. **Gold resolution** (exact `comments[comment_idx].body` or “No satisfactory resolution”)
5. **Similar tickets** (offer 2–3 more)
6. **Suggested next reply** (only if explicitly asked — always base on real gold examples)

**If no match:** “No matching ticket in the current export. Would you like a broader search or different terms?”

---

## 4. Approach A vs B (always state which one applies)

- **Approach A (full-thread):** Prompt uses full `comments[0..comment_idx-1]` + metadata  
- **Approach B (summary-conditioned):** Prompt uses `ticket_summary` + optional subject/tags

---

## 5. Orchestration Rules for Cursor / Claude

- Start every thought with: “Retrieving from tickets.ndjson + answers.jsonl…”
- Always `@data/processed/tickets.ndjson` and `@data/experiments/.../answers.jsonl` so the model sees structure
- For huge files → **never** paste entire content. Use `jq` / Python snippets first
- When user wants “show me the thread”, output in exact Approach A format (system + user + assistant)
- For training questions, reference exact `comment_idx`, `answered` flag, and approach
- Create helper scripts in `scripts/ticket-analysis/` on demand (e.g. `find_similar.py`, `export_gold_replies.py`)

---

## 6. Forbidden Actions

- Never hallucinate a ticket ID, summary, or resolution
- Never say “I recall” — everything must come from the two files
- Never output raw HTML bodies unless user explicitly asks (offer normalized version first)

---

**This is a single self-contained rules file.**  
Save it as:  
`.cursor/rules/00-ticket-data-knowledge-base.md`

All other rules in the folder will load together. You can now ask anything about your tickets (“What was the resolution for the login issue last week?” or “Give me 5 password-reset examples”) and Cursor/Claude will pull real data instead of guessing.
