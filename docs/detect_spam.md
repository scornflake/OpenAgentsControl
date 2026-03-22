# Spam detection (Zendesk and downstream)

My other project does **not** use Zendesk’s spam/suspension flags (cos such flags apparently don't exist) nor machine learning. Spam is detected with a small **rule-based** helper: substring matches on ticket **subject** and **description**.

## Implementation (ignore this, reference only)

- **Class:** `SpamDetector` in `server/src/extraction/spam_detector.ts`
- **Method:** `isSpamTicket(ticket)` lowercases `ticket.subject` and `ticket.description`, then returns `true` if **any** configured phrase appears in either field (case-insensitive `includes`).

You can override the phrase list by constructing `SpamDetector` with a custom `spamPhrases` array.

### Default phrases

The built-in list targets common crypto-scam wording (and one extra term). As of the source file:

- `eth coins`, `eth`, `unclaimed coin`, `unclaimed bitcoin`
- `receipt of your coins`, `miss out on your coins`, `bitcoin`, `your coins`
- `coin receipt`, `coin balance`, `verify your wallet`
- `acne`

**Caveat:** Short substrings such as `eth` can match legitimate text (e.g. “Ethereum” discussion). Tuning the list is a trade-off between recall and false positives.

## Where filtering runs

### 1. Zendesk bulk export

The main extraction path is `ZendeskTicketExtraction.extractAllTickets` → `ZendeskService.exportTickets` (`server/src/services/zendesk.ts`).

For each ticket returned by the incremental ticket export API:

1. Tickets with subject exactly `"SCRUBBED"` are skipped (privacy scrub, separate from spam).
2. `SpamDetector.isSpamTicket(ticket)` is applied to the **raw** export ticket (it has the same `subject` / `description` shape the detector expects).
3. If spam: the ticket is **omitted** from the returned list (logged as ignored). Comments are **not** fetched for that ticket.

So spam never enters the exported `TicketData[]` from this path.

### 2. Ticket summarisation

`TicketSummarisation.summariseTickets` (`server/src/extraction/ticket_summarisation.ts`) filters again with `SpamDetector` before sending tickets to the LLM. That catches spam that might arrive from other sources (e.g. tickets loaded from disk that were exported before rules changed, or tickets that bypassed export filtering).

## What is *not* filtered by `SpamDetector`

`ZendeskService.getTicketsData` (fetch by IDs, search, etc.) does **not** invoke `SpamDetector`. Any code path that loads tickets without going through `exportTickets` or `TicketSummarisation` will not apply these rules unless something else adds filtering.

## Related files

| File | Role |
|------|------|
| `server/src/extraction/spam_detector.ts` | Phrase list and `isSpamTicket` |
| `server/src/services/zendesk.ts` | Spam check in `exportTickets` |
| `server/src/extraction/ticket_summarisation.ts` | Second filter before LLM |
| `server/src/extraction/ticket_extraction.ts` | Calls `exportTickets` for bulk extract |
