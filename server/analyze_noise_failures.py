#!/usr/bin/env python3
"""
Analyze noise filtering failures in tickets.ndjson and chatml.jsonl.

Checks for:
1. The 12 documented noise categories (from detail_stage2_oc.md)
2. Email headers (From, To, Date, Received) - NOT Subject
3. Noise percentage > 20% of content
4. Noise that obscures the actual question/answer
5. False positives (legitimate content removed by filtering)
"""

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# ── Noise patterns from the 12 categories ──────────────────────────────────

NOISE_CATEGORIES = {
    "canned_cancel": r"I can confirm the subscription is cancelled",
    "paddle_forward": r"Paddle acts as a reseller|Paddle\.com abides by",
    "eol_boilerplate": r"end-of-lifed early 2018",
    "paddle_footer": r"This email is a service from Paddle\.",
    "zendesk_merge": r"was closed and merged into this request",
    "swb_alert": r"Machine Info\n=+\nSoftware:\n\n\s*System Software Overview:|Machine Info:\n+Software:\n+\s+System Software Overview:",
    "conv_id": r"Conversation ID: [0-9a-f-]+ [0-9a-f-]+ 898c321",
    "stripe_notif": r"weren't able to charge the credit card|payment to shinywhitebox ltd was unsuccessful",
    "crash_trace": r"Exception (?:Trace|Body):\n",
    "paddle_bot": r"Paddle Bot:",
    "paddle_order_fwd": r"Your Paddle Order",
    "bing_translate": r"TRANSLATE with",
}

# ── Email header patterns (NOT Subject) ─────────────────────────────────────

EMAIL_HEADER_PATTERNS = {
    "email_from": r"^From:\s*.+$",
    "email_to": r"^To:\s*.+$",
    "email_date": r"^Date:\s*.+$",
    "email_received": r"^Received:\s*.+$",
}

# ── Other noise patterns ────────────────────────────────────────────────────

OTHER_NOISE_PATTERNS = {
    "reply_header": r"^On \w+ \d+,? \d{4}.*wrote:",
    "forwarded_delim": r"^-{5,}\s*Forwarded message\s*-{5,}",
    "sent_from_iphone": r"Sent from my (?:iPhone|iPad|Mac)",
    "get_outlook": r"Get Outlook for (?:iOS|Android|Windows)",
    "buyer_email": r"Buyer email:\s*\S+@\S+",
    "order_number": r"Order (?:number|#):\s*\d+",
    "product_name": r"Product name:\s*.+",
}


@dataclass
class NoiseMatch:
    """A single noise match found in text."""

    category: str
    matched_text: str
    position: tuple[int, int]  # (start, end)
    is_from_12_categories: bool


@dataclass
class FieldAnalysis:
    """Analysis of a single field (description or comment body)."""

    field_path: str  # e.g., "ticket.description" or "comments[0].body"
    original_length: int
    noise_matches: list[NoiseMatch] = field(default_factory=list)
    noise_char_count: int = 0
    noise_percentage: float = 0.0
    has_email_headers: bool = False
    obscures_content: bool = False
    is_failure: bool = False
    failure_reasons: list[str] = field(default_factory=list)


@dataclass
class TicketAnalysis:
    """Analysis of a single ticket."""

    ticket_id: int
    source: str  # "tickets.ndjson" or "chatml.jsonl"
    field_analyses: list[FieldAnalysis] = field(default_factory=list)
    total_noise_matches: int = 0
    max_noise_percentage: float = 0.0
    is_failure: bool = False
    failure_summary: str = ""


def analyze_text(text: str, field_path: str) -> FieldAnalysis:
    """Analyze a single text field for noise."""
    analysis = FieldAnalysis(
        field_path=field_path,
        original_length=len(text),
    )

    if not text or not text.strip():
        return analysis

    # Check for the 12 documented noise categories
    for category, pattern in NOISE_CATEGORIES.items():
        for match in re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE):
            noise = NoiseMatch(
                category=category,
                matched_text=match.group()[:100],  # Truncate for reporting
                position=(match.start(), match.end()),
                is_from_12_categories=True,
            )
            analysis.noise_matches.append(noise)
            analysis.noise_char_count += len(match.group())

    # Check for email headers (From, To, Date, Received)
    for category, pattern in EMAIL_HEADER_PATTERNS.items():
        for match in re.finditer(pattern, text, re.MULTILINE):
            noise = NoiseMatch(
                category=category,
                matched_text=match.group()[:100],
                position=(match.start(), match.end()),
                is_from_12_categories=False,
            )
            analysis.noise_matches.append(noise)
            analysis.noise_char_count += len(match.group())
            analysis.has_email_headers = True

    # Check for other noise patterns
    for category, pattern in OTHER_NOISE_PATTERNS.items():
        for match in re.finditer(pattern, text, re.MULTILINE):
            noise = NoiseMatch(
                category=category,
                matched_text=match.group()[:100],
                position=(match.start(), match.end()),
                is_from_12_categories=False,
            )
            analysis.noise_matches.append(noise)
            analysis.noise_char_count += len(match.group())

    # Calculate noise percentage
    if analysis.original_length > 0:
        analysis.noise_percentage = (
            analysis.noise_char_count / analysis.original_length
        ) * 100

    # Check for multi-line noise blocks (e.g., full email headers, Paddle forwards)
    analysis.obscures_content = _check_obscures_content(text, analysis.noise_matches)

    # Determine if this is a failure
    failure_reasons = []

    # Criterion D: Noise from the 12 categories
    categories_12 = [m for m in analysis.noise_matches if m.is_from_12_categories]
    if categories_12:
        cats = set(m.category for m in categories_12)
        failure_reasons.append(f"12-category noise: {', '.join(cats)}")

    # Criterion B: Noise > 20% of content
    if analysis.noise_percentage > 20:
        failure_reasons.append(f"Noise {analysis.noise_percentage:.1f}% > 20%")

    # Criterion C: Noise obscures content
    if analysis.obscures_content:
        failure_reasons.append("Noise obscures Q&A content")

    # Email headers are always a failure
    if analysis.has_email_headers:
        failure_reasons.append("Contains email headers (From/To/Date/Received)")

    analysis.failure_reasons = failure_reasons
    analysis.is_failure = len(failure_reasons) > 0

    return analysis


def _check_obscures_content(text: str, noise_matches: list[NoiseMatch]) -> bool:
    """Check if noise obscures the actual question/answer content."""
    if not noise_matches:
        return False

    lines = text.split("\n")
    total_lines = len(lines)
    if total_lines == 0:
        return False

    # Count lines that are primarily noise
    noise_line_count = 0
    for match in noise_matches:
        start_line = text[: match.position[0]].count("\n")
        end_line = text[: match.position[1]].count("\n")
        noise_line_count += end_line - start_line + 1

    # If noise lines > 50% of total lines, it obscures content
    if total_lines > 0 and (noise_line_count / total_lines) > 0.5:
        return True

    # Check if noise is at the beginning and takes up significant space
    first_noise_start = (
        min(m.position[0] for m in noise_matches) if noise_matches else len(text)
    )
    if first_noise_start < len(text) * 0.3:  # Noise starts in first 30%
        noise_span = max(m.position[1] for m in noise_matches) - first_noise_start
        if noise_span > len(text) * 0.4:  # Noise spans > 40% of text
            return True

    return False


def analyze_ticket_ndjson(line: str, line_num: int) -> TicketAnalysis | None:
    """Analyze a single ticket from tickets.ndjson."""
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None

    ticket = record.get("ticket", {})
    ticket_id = ticket.get("id", 0)

    analysis = TicketAnalysis(
        ticket_id=ticket_id,
        source="tickets.ndjson",
    )

    # Analyze ticket.description
    desc = ticket.get("description", "")
    if desc:
        field_analysis = analyze_text(desc, "ticket.description")
        analysis.field_analyses.append(field_analysis)

    # Analyze each comment.body
    comments = record.get("comments", [])
    for i, comment in enumerate(comments):
        body = comment.get("body", "")
        if body:
            field_analysis = analyze_text(body, f"comments[{i}].body")
            analysis.field_analyses.append(field_analysis)

    # Calculate ticket-level metrics
    analysis.total_noise_matches = sum(
        len(fa.noise_matches) for fa in analysis.field_analyses
    )
    analysis.max_noise_percentage = max(
        (fa.noise_percentage for fa in analysis.field_analyses), default=0
    )
    analysis.is_failure = any(fa.is_failure for fa in analysis.field_analyses)

    if analysis.is_failure:
        # Build failure summary
        all_reasons = []
        for fa in analysis.field_analyses:
            if fa.is_failure:
                all_reasons.extend(fa.failure_reasons)
        unique_reasons = list(set(all_reasons))
        analysis.failure_summary = "; ".join(unique_reasons[:3])  # Top 3 reasons

    return analysis


def analyze_chatml_line(line: str, line_num: int) -> dict:
    """Analyze a single line from chatml.jsonl."""
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return {"line": line_num, "error": "JSON parse error"}

    messages = record.get("messages", [])
    result = {
        "line": line_num,
        "num_messages": len(messages),
        "has_noise": False,
        "noise_in": [],
    }

    for i, msg in enumerate(messages):
        role = msg.get("role", "")
        content = msg.get("content", "")

        if not content:
            continue

        field_path = f"messages[{i}]({role})"
        analysis = analyze_text(content, field_path)

        if analysis.is_failure:
            result["has_noise"] = True
            result["noise_in"].append(
                {
                    "field": field_path,
                    "reasons": analysis.failure_reasons,
                    "noise_pct": analysis.noise_percentage,
                    "snippet": content[:200] + "..." if len(content) > 200 else content,
                }
            )

    return result


def main():
    """Main analysis entry point."""
    server_dir = Path(__file__).parent
    tickets_path = server_dir / "data/datasets/tickets.ndjson"
    chatml_path = server_dir / "data/datasets/openai-4o/chatml.jsonl"

    print("=" * 80)
    print("NOISE FILTERING ANALYSIS REPORT")
    print("=" * 80)
    print()

    # ── Analyze tickets.ndjson ──────────────────────────────────────────────

    print("## TICKETS.NDJSON ANALYSIS")
    print("-" * 40)

    ticket_failures: list[TicketAnalysis] = []
    ticket_success_count = 0
    total_tickets = 0

    # Collect specific failure examples by category
    failure_by_category: dict[str, list[TicketAnalysis]] = {}

    with open(tickets_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue

            total_tickets += 1
            analysis = analyze_ticket_ndjson(line, line_num)

            if analysis is None:
                continue

            if analysis.is_failure:
                ticket_failures.append(analysis)

                # Categorize by failure type
                for fa in analysis.field_analyses:
                    for match in fa.noise_matches:
                        cat = match.category
                        if cat not in failure_by_category:
                            failure_by_category[cat] = []
                        failure_by_category[cat].append(analysis)
            else:
                ticket_success_count += 1

    print(f"Total tickets analyzed: {total_tickets}")
    print(
        f"Tickets with noise failures: {len(ticket_failures)} ({len(ticket_failures) / total_tickets * 100:.1f}%)"
    )
    print(
        f"Tickets passed cleanly: {ticket_success_count} ({ticket_success_count / total_tickets * 100:.1f}%)"
    )
    print()

    # ── Failure breakdown by category ───────────────────────────────────────

    print("## FAILURES BY NOISE CATEGORY")
    print("-" * 40)

    # Count unique tickets per category
    category_counts: dict[str, int] = {}
    for cat, tickets in failure_by_category.items():
        unique_ids = set(t.ticket_id for t in tickets)
        category_counts[cat] = len(unique_ids)

    for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        is_12_cat = cat in NOISE_CATEGORIES
        marker = "[12-cat]" if is_12_cat else "[other]  "
        print(f"  {marker} {cat}: {count} tickets")

    print()

    # ── Detailed failure examples ───────────────────────────────────────────

    print("## DETAILED FAILURE EXAMPLES")
    print("-" * 40)
    print()

    # Show up to 3 examples per category
    shown_categories = set()
    example_count = 0

    for cat in sorted(
        failure_by_category.keys(), key=lambda c: -category_counts.get(c, 0)
    ):
        if cat in shown_categories:
            continue
        shown_categories.add(cat)

        tickets = failure_by_category[cat][:3]  # First 3 examples

        print(f"### Category: {cat}")
        print()

        for ticket_analysis in tickets:
            example_count += 1
            if example_count > 30:  # Limit total examples
                print("  ... (more examples truncated)")
                break

            print(f"  **Ticket {ticket_analysis.ticket_id}**")

            for fa in ticket_analysis.field_analyses:
                if fa.is_failure:
                    # Find matches for this category
                    cat_matches = [m for m in fa.noise_matches if m.category == cat]
                    if cat_matches:
                        print(f"    Field: {fa.field_path}")
                        print(f"    Failure reasons: {'; '.join(fa.failure_reasons)}")
                        for m in cat_matches[:2]:  # Show first 2 matches
                            print(f'    Matched: "{m.matched_text}"')
                        print()

        print()

    # ── Email header failures ───────────────────────────────────────────────

    print("## EMAIL HEADER FAILURES (From/To/Date/Received)")
    print("-" * 40)

    email_header_tickets = []
    with open(tickets_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except:
                continue

            ticket = record.get("ticket", {})
            ticket_id = ticket.get("id", 0)

            # Check description
            desc = ticket.get("description", "")
            for pattern in EMAIL_HEADER_PATTERNS.values():
                if re.search(pattern, desc, re.MULTILINE):
                    email_header_tickets.append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "snippet": desc[:300],
                        }
                    )
                    break

            # Check comments
            for i, comment in enumerate(record.get("comments", [])):
                body = comment.get("body", "")
                for pattern in EMAIL_HEADER_PATTERNS.values():
                    if re.search(pattern, body, re.MULTILINE):
                        email_header_tickets.append(
                            {
                                "ticket_id": ticket_id,
                                "field": f"comments[{i}].body",
                                "snippet": body[:300],
                            }
                        )
                        break

    print(f"Tickets with email headers: {len(email_header_tickets)}")
    print()

    for i, item in enumerate(email_header_tickets[:5]):
        print(f"  **Ticket {item['ticket_id']}** - {item['field']}")
        print(f"    Snippet: {item['snippet'][:200]}...")
        print()

    if len(email_header_tickets) > 5:
        print(f"  ... and {len(email_header_tickets) - 5} more")

    print()

    # ── Analyze chatml.jsonl ────────────────────────────────────────────────

    print("## CHATML.JSONL ANALYSIS (Stage 3 Output)")
    print("-" * 40)

    chatml_failures = []
    chatml_total = 0

    with open(chatml_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue

            chatml_total += 1
            result = analyze_chatml_line(line, line_num)

            if result.get("has_noise"):
                chatml_failures.append(result)

    print(f"Total chatml records analyzed: {chatml_total}")
    print(
        f"Records with noise: {len(chatml_failures)} ({len(chatml_failures) / chatml_total * 100:.1f}%)"
    )
    print()

    # Show chatml failure examples
    if chatml_failures:
        print("### ChatML Noise Examples")
        print()
        for i, failure in enumerate(chatml_failures[:5]):
            print(f"  **Line {failure['line']}** ({failure['num_messages']} messages)")
            for noise_item in failure["noise_in"]:
                print(f"    Field: {noise_item['field']}")
                print(f"    Reasons: {'; '.join(noise_item['reasons'])}")
                print(f"    Noise: {noise_item['noise_pct']:.1f}%")
                print(f"    Snippet: {noise_item['snippet'][:150]}...")
            print()

    print()

    # ── Summary of improvement areas ────────────────────────────────────────

    print("## RECOMMENDED IMPROVEMENTS")
    print("-" * 40)
    print()

    # Identify top failure patterns
    top_categories = sorted(category_counts.items(), key=lambda x: -x[1])[:5]

    print("### Top 5 Noise Categories Needing Improvement:")
    print()

    improvement_suggestions = {
        "email_from": "Add regex to strip 'From: ...' header lines",
        "email_to": "Add regex to strip 'To: ...' header lines",
        "email_date": "Add regex to strip 'Date: ...' header lines",
        "email_received": "Add regex to strip 'Received: ...' header lines",
        "reply_header": "Improve 'On ... wrote:' detection for varied formats",
        "forwarded_delim": "Strip forwarded message delimiters and headers",
        "buyer_email": "Strip 'Buyer email: ...' lines from Paddle forwards",
        "order_number": "Strip 'Order number: ...' lines from Paddle forwards",
        "product_name": "Strip 'Product name: ...' lines from Paddle forwards",
        "paddle_forward": "Improve extraction to remove more Paddle boilerplate",
        "conv_id": "Better extraction of conversation payload",
        "canned_cancel": "More aggressive detection of canned responses",
    }

    for cat, count in top_categories:
        suggestion = improvement_suggestions.get(cat, "Review and improve pattern")
        is_12 = cat in NOISE_CATEGORIES
        marker = "[12-cat]" if is_12 else "[other]  "
        print(f"  {marker} {cat} ({count} tickets)")
        print(f"         → {suggestion}")
        print()

    print()
    print("=" * 80)
    print("END OF REPORT")
    print("=" * 80)


if __name__ == "__main__":
    main()
