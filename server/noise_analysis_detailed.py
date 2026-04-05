#!/usr/bin/env python3
"""Detailed noise analysis for chatml.jsonl dataset."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# Noise pattern definitions
PATTERNS = {
    "empty_assistant": lambda msg: (
        msg.get("role") == "assistant"
        and isinstance(msg.get("content"), str)
        and msg["content"].strip() == ""
    ),
    "short_assistant": lambda msg: (
        msg.get("role") == "assistant"
        and isinstance(msg.get("content"), str)
        and len(msg["content"].split()) < 3
        and msg["content"].strip() != ""
    ),
    "quoted_content": lambda content: bool(re.search(r"^\s*>", content, re.MULTILINE)),
    "email_signature": lambda content: bool(
        re.search(
            r"(--\s*$|Best regards|Sincerely|Cheers|Thanks|Regards|Sent from my)",
            content,
            re.IGNORECASE | re.MULTILINE,
        )
    ),
    "contact_info": lambda content: bool(
        re.search(
            r"(\b\d{3}[-.]?\d{3}[-.]?\d{4}\b|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b)",
            content,
        )
    ),
    "non_english": lambda content: bool(re.search(r"[^\x00-\x7F]", content)),
    "gibberish": lambda content: (
        len(re.findall(r"[a-zA-Z]", content)) / max(len(content), 1) < 0.3
        and len(content) > 20
    ),
    "system_info": lambda content: bool(
        re.search(
            r"(Machine Info|System Software|Bluetooth|Graphics/Displays|Hardware|Kernel|Boot Volume)",
            content,
            re.IGNORECASE,
        )
    ),
    "paddle_forward": lambda content: bool(
        re.search(
            r"(Paddle\.com|shinywhitebox ltd \(via Paddle\.com\)|From:.*Paddle)",
            content,
            re.IGNORECASE,
        )
    ),
    "license_key": lambda content: bool(
        re.search(
            r"[A-Z0-9]{5,}-[A-Z0-9]{5,}-[A-Z0-9]{5,}-[A-Z0-9]{5,}-[A-Z0-9]{5,}", content
        )
    ),
    "low_quality_question": lambda row: row.get("question_quality") == "low",
    "suppressed": lambda row: row.get("suppressed") == True,
    "unanswered": lambda row: row.get("answered") == False,
}

# Existing noise patterns from analyze_sft_noise.py
APPLE_SYSTEM_PATTERNS = [
    (
        re.compile(
            r"Machine Info\s*={5,}.*?(?=={5,}\s*\n[A-Z]|\Z)", re.DOTALL | re.IGNORECASE
        ),
        "machine_info_dump",
        500,
    ),
    (
        re.compile(
            r"System Software Overview\s*:.*?(?=\n[A-Z][a-zA-Z]+:\s*\n|Secure Virtual Memory|Boot Volume|Kernel Version|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "system_software_dump",
        500,
    ),
    (
        re.compile(
            r"Bluetooth:\s*\n.*?(?=Graphics/Displays:|Time since boot|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "bluetooth_dump",
        500,
    ),
    (
        re.compile(
            r"Graphics/Displays:\s*\n.*?(?=Accessibility:|Time since boot|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "graphics_displays_dump",
        500,
    ),
]

PADDLE_PATTERNS = [
    (
        re.compile(r"(Paddle Bot:.*?(?:\n|$)){3,}", re.IGNORECASE),
        "paddle_bot_dump",
        150,
    ),
    (
        re.compile(
            r"(?:From|From:|Subject:).*?(?:shinywhitebox ltd \(via Paddle\.com\)|Paddle\.com).*?(?:License key|Order|Subscription|Download|download).*?(?:[A-Z0-9\-]{20,}).*?(?=\n\n\n|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "paddle_reseller_dump",
        150,
    ),
]

SWB_BANNER_PATTERNS = [
    (
        re.compile(
            r"={5,}\s*\n\s*APP AND LICENSING DETAILS\s*\n\s*={5,}", re.IGNORECASE
        ),
        "swb_app_licensing_dump",
        100,
    ),
    (
        re.compile(r"={5,}\s*\n\s*LOCALE DETAILS\s*\n\s*={5,}", re.IGNORECASE),
        "swb_locale_dump",
        100,
    ),
    (
        re.compile(r"={5,}\s*\n\s*MACHINE DETAILS\s*\n\s*={5,}", re.IGNORECASE),
        "swb_machine_dump",
        100,
    ),
    (
        re.compile(r"Generated exception specifically for backtrace", re.IGNORECASE),
        "swb_exception_dump",
        100,
    ),
]


def detect_existing_dumps(content: str) -> list[dict]:
    """Detect existing noise dumps (Apple system, Paddle, SWB banners)."""
    findings = []

    for pattern, kind, min_chars in APPLE_SYSTEM_PATTERNS:
        for m in pattern.finditer(content):
            matched = m.group(0)
            if len(matched) >= min_chars:
                findings.append(
                    {
                        "type": kind,
                        "payload": matched[:300],
                        "magnitude": len(matched),
                    }
                )

    for pattern, kind, min_chars in PADDLE_PATTERNS:
        for m in pattern.finditer(content):
            matched = m.group(0)
            if len(matched) >= min_chars:
                findings.append(
                    {
                        "type": kind,
                        "payload": matched[:300],
                        "magnitude": len(matched),
                    }
                )

    for pattern, kind, min_chars in SWB_BANNER_PATTERNS:
        for m in pattern.finditer(content):
            matched = m.group(0)
            if len(matched) >= min_chars:
                findings.append(
                    {
                        "type": kind,
                        "payload": matched[:300],
                        "magnitude": len(matched),
                    }
                )

    return findings


def analyze_row(row: dict[str, Any]) -> list[dict]:
    """Analyze a single row for noise patterns."""
    findings = []
    ticket_id = row.get("ticket_id")
    comment_idx = row.get("comment_idx")
    messages = row.get("messages", [])

    # Combine all user content for dump detection
    user_content = "\n".join(
        msg.get("content", "")
        for msg in messages
        if msg.get("role") == "user" and isinstance(msg.get("content"), str)
    )

    # Detect existing dumps
    dump_findings = detect_existing_dumps(user_content)
    for dump in dump_findings:
        findings.append(
            {
                "type": dump["type"],
                "role": "user",
                "message_index": -1,  # across multiple messages
                "payload": dump["payload"],
                "severity": "high",
                "magnitude": dump["magnitude"],
            }
        )

    # Check each message
    for i, msg in enumerate(messages):
        role = msg.get("role")
        content = msg.get("content", "")
        if not isinstance(content, str):
            continue

        # Empty assistant response
        if PATTERNS["empty_assistant"](msg):
            findings.append(
                {
                    "type": "empty_assistant",
                    "role": role,
                    "message_index": i,
                    "payload": content[:100],
                    "severity": "medium",
                }
            )

        # Short assistant response
        if PATTERNS["short_assistant"](msg):
            findings.append(
                {
                    "type": "short_assistant",
                    "role": role,
                    "message_index": i,
                    "payload": content[:100],
                    "severity": "low",
                }
            )

        # Quoted content
        if role == "user" and PATTERNS["quoted_content"](content):
            findings.append(
                {
                    "type": "quoted_content",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "medium",
                }
            )

        # Email signature
        if role == "user" and PATTERNS["email_signature"](content):
            findings.append(
                {
                    "type": "email_signature",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "low",
                }
            )

        # Contact info
        if role == "user" and PATTERNS["contact_info"](content):
            findings.append(
                {
                    "type": "contact_info",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "low",
                }
            )

        # Non-English content
        if role == "user" and PATTERNS["non_english"](content):
            findings.append(
                {
                    "type": "non_english",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "low",
                }
            )

        # Gibberish
        if role == "user" and PATTERNS["gibberish"](content):
            findings.append(
                {
                    "type": "gibberish",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "high",
                }
            )

        # System info dump
        if role == "user" and PATTERNS["system_info"](content):
            findings.append(
                {
                    "type": "system_info_dump",
                    "role": role,
                    "message_index": i,
                    "payload": content[:300],
                    "severity": "high",
                }
            )

        # Paddle forward
        if role == "user" and PATTERNS["paddle_forward"](content):
            findings.append(
                {
                    "type": "paddle_forward",
                    "role": role,
                    "message_index": i,
                    "payload": content[:300],
                    "severity": "medium",
                }
            )

        # License key exposure
        if role == "user" and PATTERNS["license_key"](content):
            findings.append(
                {
                    "type": "license_key_exposure",
                    "role": role,
                    "message_index": i,
                    "payload": content[:200],
                    "severity": "high",
                }
            )

    # Row-level patterns
    if PATTERNS["low_quality_question"](row):
        findings.append(
            {
                "type": "low_quality_question",
                "role": "metadata",
                "message_index": -1,
                "payload": f"question_quality={row.get('question_quality')}",
                "severity": "medium",
            }
        )

    if PATTERNS["suppressed"](row):
        findings.append(
            {
                "type": "suppressed_row",
                "role": "metadata",
                "message_index": -1,
                "payload": f"suppressed={row.get('suppressed')}",
                "severity": "low",
            }
        )

    if PATTERNS["unanswered"](row):
        findings.append(
            {
                "type": "unanswered_ticket",
                "role": "metadata",
                "message_index": -1,
                "payload": f"answered={row.get('answered')}",
                "severity": "medium",
            }
        )

    # Add ticket_id and comment_idx to each finding
    for finding in findings:
        finding["ticket_id"] = ticket_id
        finding["comment_idx"] = comment_idx

    return findings


def analyze_file(filepath: Path) -> dict:
    """Analyze entire JSONL file."""
    all_findings = []
    row_count = 0
    noise_counts = Counter()
    severity_counts = Counter()
    ticket_noise = defaultdict(list)

    with filepath.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Line {line_no}: JSON error: {e}", file=sys.stderr)
                continue

            row_count += 1
            findings = analyze_row(row)
            all_findings.extend(findings)

            for finding in findings:
                noise_counts[finding["type"]] += 1
                severity_counts[finding["severity"]] += 1
                ticket_noise[finding["ticket_id"]].append(finding["type"])

    # Compute statistics
    total_noise_rows = len([t for t, types in ticket_noise.items() if types])
    avg_noise_per_row = len(all_findings) / row_count if row_count > 0 else 0

    return {
        "total_rows": row_count,
        "total_findings": len(all_findings),
        "noise_counts": dict(noise_counts),
        "severity_counts": dict(severity_counts),
        "rows_with_noise": total_noise_rows,
        "avg_noise_per_row": round(avg_noise_per_row, 2),
        "findings": all_findings[:100],  # Limit to first 100 for report
        "ticket_noise_summary": {k: len(v) for k, v in ticket_noise.items() if v},
    }


def generate_markdown_report(stats: dict) -> str:
    """Generate markdown report from analysis stats."""
    lines = []
    lines.append("# Detailed Noise Analysis Report")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Total rows analyzed**: {stats['total_rows']}")
    lines.append(f"- **Total noise findings**: {stats['total_findings']}")
    lines.append(
        f"- **Rows with noise**: {stats['rows_with_noise']} ({round(stats['rows_with_noise'] / stats['total_rows'] * 100, 1)}%)"
    )
    lines.append(f"- **Average noise per row**: {stats['avg_noise_per_row']}")
    lines.append("")

    lines.append("## Noise by Category")
    lines.append("")
    lines.append("| Category | Count | Severity |")
    lines.append("|----------|-------|----------|")
    for category, count in sorted(stats["noise_counts"].items(), key=lambda x: -x[1]):
        # Determine typical severity
        severity = "medium"
        if "empty" in category or "short" in category:
            severity = "low"
        elif (
            "system_info" in category
            or "gibberish" in category
            or "license" in category
        ):
            severity = "high"
        lines.append(f"| {category} | {count} | {severity} |")
    lines.append("")

    lines.append("## Severity Distribution")
    lines.append("")
    for severity, count in stats["severity_counts"].items():
        lines.append(f"- **{severity}**: {count} findings")
    lines.append("")

    lines.append("## Top Noise Tickets")
    lines.append("")
    lines.append("Tickets with most noise findings:")
    lines.append("")
    top_tickets = sorted(stats["ticket_noise_summary"].items(), key=lambda x: -x[1])[
        :10
    ]
    for ticket_id, count in top_tickets:
        lines.append(f"- Ticket {ticket_id}: {count} noise findings")
    lines.append("")

    lines.append("## Sample Findings")
    lines.append("")
    lines.append("First 20 findings with details:")
    lines.append("")
    for i, finding in enumerate(stats["findings"][:20]):
        lines.append(f"### Finding {i + 1}")
        lines.append(f"- **Type**: {finding['type']}")
        lines.append(f"- **Ticket ID**: {finding['ticket_id']}")
        lines.append(f"- **Comment Index**: {finding['comment_idx']}")
        lines.append(f"- **Role**: {finding['role']}")
        lines.append(f"- **Message Index**: {finding['message_index']}")
        lines.append(f"- **Severity**: {finding['severity']}")
        lines.append(f"- **Payload**: `{finding['payload'][:100]}...`")
        lines.append("")

    lines.append("## Recommendations")
    lines.append("")
    lines.append(
        "1. **Empty assistant responses**: Consider filtering or providing default responses"
    )
    lines.append("2. **System info dumps**: Remove or summarize technical details")
    lines.append("3. **Paddle forwards**: Strip email forwarding headers")
    lines.append("4. **License key exposure**: Redact license keys for privacy")
    lines.append("5. **Low quality questions**: Review or exclude from training")
    lines.append(
        "6. **Unanswered tickets**: Consider removing or marking as incomplete"
    )
    lines.append("")

    return "\n".join(lines)


def main():
    if len(sys.argv) != 2:
        print(
            "Usage: python noise_analysis_detailed.py <chatml.jsonl>", file=sys.stderr
        )
        sys.exit(1)

    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"File not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    print(f"Analyzing {filepath}...", file=sys.stderr)
    stats = analyze_file(filepath)

    # Generate markdown report
    report = generate_markdown_report(stats)

    # Write to file
    output_path = Path("docs/plans/noise/second_analysis.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")

    print(f"Report written to {output_path}", file=sys.stderr)

    # Also print summary to stdout
    print(f"\n=== Analysis Summary ===")
    print(f"Total rows: {stats['total_rows']}")
    print(f"Total findings: {stats['total_findings']}")
    print(
        f"Rows with noise: {stats['rows_with_noise']} ({round(stats['rows_with_noise'] / stats['total_rows'] * 100, 1)}%)"
    )
    print(f"Average noise per row: {stats['avg_noise_per_row']}")
    print("\nTop noise categories:")
    for category, count in sorted(stats["noise_counts"].items(), key=lambda x: -x[1])[
        :10
    ]:
        print(f"  {category}: {count}")


if __name__ == "__main__":
    main()
