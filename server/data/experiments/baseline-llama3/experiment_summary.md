# Experiment: baseline-llama3

**Run date**: 2026-03-23 03:05:09 UTC
**Model**: (unknown)
**Input**: data/processed/tickets.ndjson (3206 tickets)

**Run mode**: Partial run: only the first 5 unmapped ticket(s) (of 3196 unmapped).

## Stats

- Total tickets: 3206
- Mapped (this run): 5
- Mapped (previous runs): 9
- Auto-selected (single agent comment): 5
- LLM-selected: 0
- Skipped (no agent comments): 0
- Parse failures (this run): 0

- Excluded (already in parse_failures.jsonl): 1

## Confidence breakdown

- High: 14
- Medium: 0
- Low: 0 (review recommended)

## Prompt used

```
You are evaluating a support ticket conversation to identify the single best
agent reply for use as a training example.

=== TICKET ===
Subject: {subject}
Status: {status}
Tags: {tags}

=== COMMENTS ===
{formatted_comments}

=== INSTRUCTIONS ===
Which single comment number is the best agent reply to use as a gold-standard
training example for a support chatbot? Consider:
- Substantive helpfulness (not just "thanks" or a signature)
- Accuracy and relevance to the customer's problem
- Professional tone and completeness

Respond in exactly this format (nothing else):
BEST: <comment number>
CONFIDENCE: <high|medium|low>
REASON: <one sentence explanation>

Confidence guide:
- high: one comment is clearly the best, substantive and complete answer
- medium: a reasonable pick but other comments are close, or the best reply is decent but not great
- low: no comment is a strong answer, or multiple are equally weak
```
