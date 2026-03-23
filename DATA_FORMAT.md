# EXACT TRAINING DATA FORMAT (copy this into DATA_FORMAT.md)

Every line in train.jsonl and test_set_100.jsonl must be valid JSON with this structure:

{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful, concise, on-brand support agent for [Your Company Name]. Always be empathetic, professional, follow our policies exactly, resolve issues in one reply when possible, and never promise anything outside policy."
    },
    {
      "role": "user",
      "content": "=== TICKET HISTORY ===\n\nSubject: {{subject}}\n\nInitial description:\n{{initial_ticket_body}}\n\n=== CONVERSATION SO FAR ===\n{{formatted_comments}}\n\n=== YOUR TASK ===\nWrite the next reply as the support agent. Be helpful and close the ticket if possible."
    },
    {
      "role": "assistant",
      "content": "{{exact_gold_reply}}"
    }
  ]
}

### How to format {{formatted_comments}} (handles 1–20 comments perfectly)
Use this exact string template (Python example below):

Comment 1 (Customer, 2025-01-01): [full text]
Comment 2 (Agent, 2025-01-02): [full text]
Comment 3 (Customer, 2025-01-03): [full text]
...
Last comment (Customer): [latest customer message]

- Include ALL public comments (customer + agent).
- Skip internal/private notes (or add them prefixed with "Internal note: " if useful).
- Truncate any single comment >2000 chars with "..." if needed (rare).
- For very long threads (>15 comments) you can optionally keep only the last 10 + summary of older ones — but with 128k context models it's almost never required.

### Why this exact format?
- Matches 100% what your inference backend will send (full current ticket history).
- No retrieval step, no chunking issues.
- Works for both short (1–3 comments) and long (15–20 comments) tickets.
- Unsloth-MLX / Unsloth and API-based chat inference all use this chat format natively.

### Alternative (advanced multi-turn) – only if you want the model to learn mid-conversation replies too
You can instead expand into full alternating turns:
- User = initial ticket
- Assistant = first agent reply
- User = next customer comment
- ...
- Final Assistant = gold reply
This works but is more verbose and slightly harder to manage. Start with the condensed version above — it's what 95% of Zendesk support bots use successfully.

### Conversion helper (add later when we do Zendesk export)
Once we have the Zendesk exporter, it will output exactly this format automatically.