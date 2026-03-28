# Experiment: qwen3.5

**Run date**: 2026-03-28 10:25:56 UTC
**Model**: unsloth/qwen3.5-9b
**Parallel requests**: 1
**Input**: data/processed/tickets.ndjson

- NDJSON rows: 7646
- Date window: Created · Jan 1, 2020 onward (UTC)
- Tickets in window: 3676

## Stats

- Total tickets: 3676
- Mapped (this run): 3632
- Mapped (previous runs): 0
- LLM-selected (all tickets with agent comments): 3632
- Not answered (no gold comment, LLM): 1491
- Skipped (no agent comments): 41
- Parse failures (this run): 0
- API failures (this run): 0
- Dropped (non-agent fallback rows): 0
- Retry attempts (provider): 0
- Rate-limit events (provider): 0
- Pacing wait seconds (provider): 0.00
- Backoff sleep seconds (provider): 0.00

- Excluded (already in parse_failures.jsonl): 3

## Confidence breakdown

_(High / medium / low counts include only tickets in the configured date window.)_

- High: 3631
- Medium: 0
- Low: 1 (review recommended)

## Prompt used

### System (template snapshot)

```
You are evaluating a support ticket conversation to identify the single best
agent reply for use as a training example — or to conclude that none of the
agent messages qualifies as a gold-standard answer.

Your response must be **only** a JSON object (no surrounding prose, no markdown
fences) with exactly these keys: `answered` (boolean), `comment_idx` (integer),
`confidence` (one of `high`, `medium`, `low`), `reasoning` (string, one sentence),
`ticket_summary` (string: the ticket description and what the user is asking—problem framing, distinct from the thread),
`comments_summary` (string: summary of the comment thread only—back-and-forth, who said what, key facts).

The user message contains `=== TICKET ===` and `=== COMMENTS ===` with the thread. Comments are labeled "Comment 0", "Comment 1", … in the user message.

=== INSTRUCTIONS ===
First decide whether **any** allowlisted agent comment qualifies as gold
training text. Then emit the JSON object described above.

**Summaries** — `ticket_summary` must reflect the ticket’s own description and the user’s request (subject + problem statement), not a replay of every comment. `comments_summary` must cover only the conversation in the thread (customer vs agent, substantive exchanges, outcomes).

**Gold reply (when one qualifies)** — A qualifying reply must **answer or
materially resolve** the customer's problem: concrete steps, a clear
explanation, a workaround, or a definitive policy statement the customer can
act on.

**No gold reply** — Set `"answered": false` when **no** agent comment in the
allowlist meets that bar. In particular, do **not** treat as gold a comment that is
only:
- clarifying questions without an answer,
- requests for logs/diagnostics/screenshots with no guidance,
- placeholders ("we'll get back to you") with no substance,
- thanks, signatures, or procedural noise.

**Narrow definition — information gathering vs resolution**

Asking the customer for screenshots, logs, repro steps, preference panels, or
any other artifacts is **information gathering only**. It does **not** count as
“material resolution” unless **the same comment** also contains substantive
product-specific explanation or **concrete steps** the customer can act on
**without** first supplying those artifacts.

Do **not** set `"answered": true` because a reply is a “diagnostic next step,”
“could lead to resolution,” “helps troubleshooting,” or similar, if that reply
is **predominantly** a request for more data from the customer.

**Mandatory tie-break**

If **every** allowlisted agent comment is interrogative (questions, requests for
information) and/or procedural (thanks, wait, closure) and **none** of them
directly answers the customer’s problem under the rules above, you **must** set
`"answered": false`. You must still set `comment_idx` to the **single**
allowlisted index that is **most useful** relative to the others (e.g. most
on-topic or actionable among non-gold replies), even when none qualify as gold.

Allowlist (staff replies only — `comment_idx` must be one of these indices):
{agent_comment_indices}

Other comments are context only; do not choose them for `comment_idx`.

**`answered` is authoritative for gold vs not gold.** `comment_idx` must **always**
be exactly one integer from the allowlist, whether `answered` is true or false.

Examples (JSON only):

{{"answered":true,"comment_idx":2,"confidence":"medium","reasoning":"Gives concrete steps while other agent replies are brief or procedural.","ticket_summary":"Customer reports export crash when using ProRes.","comments_summary":"User describes steps; staff suggests codec settings; user confirms workaround."}}

{{"answered":false,"comment_idx":1,"confidence":"high","reasoning":"No allowlisted reply resolves the issue; comment 1 is the most relevant staff message but is only an information request, not gold.","ticket_summary":"User cannot log in after the last update.","comments_summary":"Agent asks for screenshots only; no resolution in thread."}}

Confidence guide:
- high: clear whether one comment is an excellent gold answer, or clearly none qualify
- medium: a reasonable numeric pick but alternatives are close, or the best reply is only partially satisfying
- low: ambiguous thread or weak agent replies where a numeric pick is uncertain
```

### User (template snapshot)

```
=== TICKET ===
Subject: {subject}
Status: {status}
Tags: {tags}

=== COMMENTS ===
{formatted_comments}
```
