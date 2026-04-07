#!/usr/bin/env python3
"""
Extract specific test examples from tickets.ndjson for each failure category.
Creates test asset files with examples that demonstrate known problems.
"""

import json
import re
from pathlib import Path

# Patterns to find
EMAIL_HEADER_PATTERN = r"^(?:From|To|Date|Received)\s*:"
CRASH_TRACE_PATTERN = r"Exception (?:Trace|Body):"
PADDLE_ORDER_PATTERN = r"Your Paddle Order"
ZENDESK_MERGE_PATTERN = r"was closed and merged into this request"
STRIPE_NOTIF_PATTERN = r"weren't able to charge the credit card|payment to shinywhitebox ltd was unsuccessful"
PADDLE_FOOTER_PATTERN = r"This email is a service from Paddle\."
PADDLE_METADATA_PATTERN = r"Buyer email:|Order number:|Product name:|Conversation ID:"


def find_examples(tickets_path: Path, output_dir: Path):
    """Find and extract examples for each category."""

    # Categories to find
    categories = {
        "email_headers": [],
        "crash_trace": [],
        "paddle_order_fwd": [],
        "zendesk_merge": [],
        "stripe_notif": [],
        "paddle_metadata": [],
    }

    max_per_category = 3

    with open(tickets_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            ticket = record.get("ticket", {})
            ticket_id = ticket.get("id", 0)

            # Check description
            desc = ticket.get("description", "")

            # Email headers
            if len(categories["email_headers"]) < max_per_category:
                if re.search(EMAIL_HEADER_PATTERN, desc, re.MULTILINE):
                    # Find the actual header content
                    headers = []
                    for match in re.finditer(EMAIL_HEADER_PATTERN, desc, re.MULTILINE):
                        start = match.start()
                        # Find end of header block (next blank line)
                        end = desc.find("\n\n", start)
                        if end == -1:
                            end = min(start + 500, len(desc))
                        headers.append(desc[start:end])

                    if headers:
                        categories["email_headers"].append(
                            {
                                "ticket_id": ticket_id,
                                "field": "ticket.description",
                                "content": desc[:1000],  # First 1000 chars
                                "headers_found": headers[:3],
                            }
                        )

            # Crash trace
            if len(categories["crash_trace"]) < max_per_category:
                if re.search(CRASH_TRACE_PATTERN, desc):
                    categories["crash_trace"].append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "content": desc[:1500],
                        }
                    )

            # Paddle order forward
            if len(categories["paddle_order_fwd"]) < max_per_category:
                if re.search(PADDLE_ORDER_PATTERN, desc) and "License Key" in desc:
                    categories["paddle_order_fwd"].append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "content": desc[:1500],
                        }
                    )

            # Zendesk merge
            if len(categories["zendesk_merge"]) < max_per_category:
                if re.search(ZENDESK_MERGE_PATTERN, desc):
                    categories["zendesk_merge"].append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "content": desc[:1500],
                        }
                    )

            # Stripe notification
            if len(categories["stripe_notif"]) < max_per_category:
                if re.search(STRIPE_NOTIF_PATTERN, desc):
                    categories["stripe_notif"].append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "content": desc[:1500],
                        }
                    )

            # Paddle metadata (Buyer email, Order number, etc.)
            if len(categories["paddle_metadata"]) < max_per_category:
                if re.search(PADDLE_METADATA_PATTERN, desc):
                    categories["paddle_metadata"].append(
                        {
                            "ticket_id": ticket_id,
                            "field": "ticket.description",
                            "content": desc[:1500],
                        }
                    )

            # Also check comments
            comments = record.get("comments", [])
            for i, comment in enumerate(comments):
                body = comment.get("body", "")

                # Email headers in comments
                if len(categories["email_headers"]) < max_per_category:
                    if re.search(EMAIL_HEADER_PATTERN, body, re.MULTILINE):
                        headers = []
                        for match in re.finditer(
                            EMAIL_HEADER_PATTERN, body, re.MULTILINE
                        ):
                            start = match.start()
                            end = body.find("\n\n", start)
                            if end == -1:
                                end = min(start + 500, len(body))
                            headers.append(body[start:end])

                        if headers:
                            categories["email_headers"].append(
                                {
                                    "ticket_id": ticket_id,
                                    "field": f"comments[{i}].body",
                                    "content": body[:1000],
                                    "headers_found": headers[:3],
                                }
                            )

                # Crash trace in comments
                if len(categories["crash_trace"]) < max_per_category:
                    if re.search(CRASH_TRACE_PATTERN, body):
                        categories["crash_trace"].append(
                            {
                                "ticket_id": ticket_id,
                                "field": f"comments[{i}].body",
                                "content": body[:1500],
                            }
                        )

                # Paddle metadata in comments
                if len(categories["paddle_metadata"]) < max_per_category:
                    if re.search(PADDLE_METADATA_PATTERN, body):
                        categories["paddle_metadata"].append(
                            {
                                "ticket_id": ticket_id,
                                "field": f"comments[{i}].body",
                                "content": body[:1500],
                            }
                        )

            # Check if we have enough examples for all categories
            if all(len(v) >= max_per_category for v in categories.values()):
                break

    # Write test asset files
    output_dir.mkdir(parents=True, exist_ok=True)

    for category, examples in categories.items():
        if examples:
            asset_path = output_dir / f"{category}_examples.json"
            with open(asset_path, "w", encoding="utf-8") as f:
                json.dump(examples, f, indent=2)
            print(f"Created {asset_path} with {len(examples)} examples")

    # Also create a summary
    summary_path = output_dir / "test_examples_summary.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("# Test Examples Summary\n\n")
        f.write("Examples extracted from tickets.ndjson for noise filtering tests.\n\n")

        for category, examples in categories.items():
            f.write(f"## {category}\n\n")
            f.write(f"Examples found: {len(examples)}\n\n")
            for ex in examples:
                f.write(f"- Ticket {ex['ticket_id']} ({ex['field']})\n")
            f.write("\n")

    print(f"\nCreated summary at {summary_path}")

    return categories


if __name__ == "__main__":
    server_dir = Path(__file__).parent
    tickets_path = server_dir / "data/datasets/tickets.ndjson"
    output_dir = server_dir / "training/tests/assets/noise_categories"

    find_examples(tickets_path, output_dir)
