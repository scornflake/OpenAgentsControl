# Experiment: baseline-llama3

**Run date**: 2026-03-23 01:31:11 UTC
**Model**: models/Qwen2.5-7B-Instruct-GGUF/qwen2.5-7b-instruct-q4_0-00001-of-00002.gguf
**Input**: data/processed/tickets.ndjson (3196 tickets)

**Run mode**: Partial run: only the first 5 unmapped ticket(s) (of 3191 unmapped).

## Stats

- Total tickets: 3196
- Mapped (this run): 5
- Mapped (previous runs): 5
- Auto-selected (single agent comment): 2
- LLM-selected: 3
- Skipped (no agent comments): 0
- Parse failures: 0

## Confidence breakdown

- High: 10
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
