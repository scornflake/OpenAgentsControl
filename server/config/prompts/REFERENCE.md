# Prompt engineering reference (ticket notes)

Internal notes tied to specific Zendesk ticket IDs. Use when tuning [`select_answer_system.txt`](select_answer_system.txt) / [`select_answer_user.txt`](select_answer_user.txt), interpreting model behavior, or deciding whether a row should be gold-reply training data.

The model output is a **JSON object** with keys `answered`, `comment_idx`, `confidence`, `reasoning`, `ticket_summary`, `comments_summary` (see [`select_answer_schema.py`](../../training/data/select_answer_schema.py) for the canonical schema).

---

## Ticket 31201

- **Subject:** diagnostics report  
- **One-line issue:** Customer cannot record audio in iShowU HD Pro when using a Digi002 interface, SuperCollider, SoundFlower / aggregate I/O, and Processing-driven workflows.

### Comment index map (processed `tickets.ndjson`)

| Index | Comment id  | Role     | Summary |
|------:|------------|----------|---------|
| 0     | 6843314034 | Customer | Initial report + system details; asks what to do. |
| 1     | 8082751610 | Agent    | Asks for screenshots of Sound preferences and other capture-related prefs. |
| 2     | 7625355655 | Customer | Away until end of August. |
| 3     | 8174242310 | Agent    | Acknowledges; will wait. |
| 4     | 6888102619 | Customer | Brief “Good.” |

### Why a numeric “best” pick is wrong here

An older experiment chose **index 1** (`comment_id` 8082751610) with high confidence. That message is **only an information request** (screenshots of preferences). It does not explain routing, iShowU audio settings, aggregate devices, or any concrete fix. Under the tightened prompt, it is **disqualified** as chatbot gold: clarifying questions without a substantive answer must not be selected.

Index 3 is likewise not gold (closure / wait — no technical resolution).

### Expected outcome with current instructions

`"answered": false` with **high** confidence is appropriate: **no staff or customer comment provides a resolution** suitable for gold (screenshot requests, waiting, brief “Good.” only). The pipeline still expects a numeric `comment_idx` (e.g. the most on-topic staff reply, often index **1** here — the screenshot request) and stores `answered: false` together with that `comment_id` / `comment_idx` as a **best-effort** pointer, not gold.

### Example model output (no gold reply)

Literal JSON shape the selector should emit for this ticket (for regression and prompt review). **`answered` is authoritative for gold** — it must not contradict the prose in `reasoning`. **`comment_idx`** is any valid thread index (0..last); prefer staff indices when choosing a best-effort pointer among non-gold replies.

```json
{
  "answered": false,
  "comment_idx": 1,
  "confidence": "high",
  "reasoning": "Staff comments only request screenshots and prefs or acknowledge waiting; none explain audio routing, iShowU settings, or a fix the customer can apply without supplying more data; comment 1 is the most useful staff message but is not gold.",
  "ticket_summary": "I can't get audio capture working with my Digi002 interface and aggregate/SoundFlower routing. What should I do?",
  "comments_summary": "I asked the customer to send screenshots of their Sound and capture preferences. The customer said they'd be away until end of August; I confirmed I'd wait."
}
```

---

## Template for future tickets

Add a new `## Ticket <id>` section with:

1. **Subject** and one-line problem summary.  
2. **Comment index table** (index, comment id, Agent/Customer, short summary).  
3. **Failure mode** — what the model or pipeline did wrong (e.g. picked a question, picked thanks-only).  
4. **Expected prompt outcome** — `answered: true` vs `answered: false` (both always with a numeric `comment_idx` in range for the thread; gold may be staff or customer), and suggested confidence.  
5. **Example JSON** — one object matching the schema (`ticket_summary` customer voice; `comments_summary` excludes comment 0; when `answered` is true: staff procedural gold = imperative/direct explanation; staff policy/confirmation gold = customer-facing statement, not “The agent confirmed…”; refund-only gold = state the refund only, don’t bundle unrelated outcomes; customer gold = outcome-first / resolution-first, not leading with “The customer…”; when false, short factual recap, third- or first-person agent OK).  
6. **Date added** (optional) for changelog-style tracking.
