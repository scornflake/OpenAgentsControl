"""Analyze noise in SFT/ChatML datasets: token stats, quoted content, noise dumps, duplicates."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import tiktoken

# =============================================================================
# Noise Pattern Definitions
# =============================================================================

# Thresholds for "dump" detection - dumps over this size are noise
_MIN_APPLE_DUMP_CHARS = 500  # Apple system reports are typically very long
_MIN_PADDLE_DUMP_CHARS = 150  # Paddle templates are shorter but still noise
_MIN_SWB_DUMP_CHARS = 100  # SWB banners are typically short

# Apple System Report dumps - these massive blocks of system info are noise
# Each tuple: (compiled_pattern, kind_base, min_chars_threshold)
APPLE_SYSTEM_PATTERNS = [
    # Machine Info section with substantial content after it
    (
        re.compile(
            r"Machine Info\s*={5,}.*?(?=={5,}\s*\n[A-Z]|\Z)", re.DOTALL | re.IGNORECASE
        ),
        "machine_info",
        _MIN_APPLE_DUMP_CHARS,
    ),
    # System Software Overview - typically preceeds huge system detail blocks
    (
        re.compile(
            r"System Software Overview\s*:.*?(?=\n[A-Z][a-zA-Z]+:\s*\n|Secure Virtual Memory|Boot Volume|Kernel Version|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "system_software",
        _MIN_APPLE_DUMP_CHARS,
    ),
    # Bluetooth section (part of Apple System Info)
    (
        re.compile(
            r"Bluetooth:\s*\n.*?(?=Graphics/Displays:|Time since boot|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "bluetooth",
        _MIN_APPLE_DUMP_CHARS,
    ),
    # Graphics/Displays section
    (
        re.compile(
            r"Graphics/Displays:\s*\n.*?(?=Accessibility:|Time since boot|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "graphics_displays",
        _MIN_APPLE_DUMP_CHARS,
    ),
]

# Paddle reseller handoff templates - these forwarded emails are noise
# These are inherently noise when present, but we still require minimum size
PADDLE_PATTERNS = [
    # Paddle Bot automated messages (3+ lines of Paddle Bot = noise)
    (
        re.compile(r"(Paddle Bot:.*?(?:\n|$)){3,}", re.IGNORECASE),
        "paddle_bot",
        _MIN_PADDLE_DUMP_CHARS,
    ),
    # Paddle forwarded email block - entire forward from Paddle
    (
        re.compile(
            r"(?:From|From:|Subject:).*?(?:shinywhitebox ltd \(via Paddle\.com\)|Paddle\.com).*?(?:License key|Order|Subscription|Download|download).*?(?:[A-Z0-9\-]{20,}).*?(?=\n\n\n|\Z)",
            re.DOTALL | re.IGNORECASE,
        ),
        "paddle_reseller",
        _MIN_PADDLE_DUMP_CHARS,
    ),
]

# SWB license/diagnostic banners - these are noise
SWB_BANNER_PATTERNS = [
    (
        re.compile(
            r"={5,}\s*\n\s*APP AND LICENSING DETAILS\s*\n\s*={5,}", re.IGNORECASE
        ),
        "swb_app_licensing",
        _MIN_SWB_DUMP_CHARS,
    ),
    (
        re.compile(r"={5,}\s*\n\s*LOCALE DETAILS\s*\n\s*={5,}", re.IGNORECASE),
        "swb_locale",
        _MIN_SWB_DUMP_CHARS,
    ),
    (
        re.compile(r"={5,}\s*\n\s*MACHINE DETAILS\s*\n\s*={5,}", re.IGNORECASE),
        "swb_machine",
        _MIN_SWB_DUMP_CHARS,
    ),
    (
        re.compile(r"Generated exception specifically for backtrace", re.IGNORECASE),
        "swb_exception",
        _MIN_SWB_DUMP_CHARS,
    ),
]

# Quote detection: lines starting with >
_RE_QUOTED_LINE = re.compile(r"^\s*>")

# High-quote threshold: fraction of lines that are quoted
_HIGH_QUOTE_RATIO = 0.3


# =============================================================================
# Data Structures
# =============================================================================


@dataclass
class NoiseFinding:
    """A noise finding in a row."""

    kind: str  # e.g., "machine_info_dump", "paddle_reseller", "duplicate"
    magnitude: int  # chars of noisy content
    density: float  # fraction of user content that is noise (0.0-1.0)
    ticket_id: int | None


@dataclass
class RowMetrics:
    ticket_id: int | None
    token_count: int
    quote_lines: int
    total_lines: int
    quote_ratio: float
    user_content_chars: int
    findings: list[NoiseFinding]
    agent_hash: str | None


@dataclass
class AggregateStats:
    total_rows: int = 0
    token_counts: list[int] = field(default_factory=list)
    rows_with_quotes: int = 0
    high_quote_rows: list[int] = field(default_factory=list)
    quote_ratios: list[float] = field(default_factory=list)
    noise_findings: dict[str, int] = field(default_factory=dict)  # kind -> count
    noise_char_totals: dict[str, int] = field(
        default_factory=dict
    )  # kind -> total chars
    noise_rows: dict[str, list[int]] = field(default_factory=dict)  # kind -> ticket_ids
    duplicate_hashes: Counter[str] = field(default_factory=Counter)
    hash_lengths: dict[str, int] = field(default_factory=dict)


# =============================================================================
# Helper Functions
# =============================================================================


def _compute_content_hash(content: str) -> str:
    """SHA256 hash of stripped content for duplicate detection."""
    return hashlib.sha256(content.strip().encode("utf-8")).hexdigest()[:16]


def _count_tokens(text: str, enc: tiktoken.Encoding) -> int:
    """Count tiktoken tokens for text."""
    return len(enc.encode(text))


def _extract_user_turns(messages: list[dict[str, Any]]) -> list[str]:
    """Extract content from user turns."""
    parts: list[str] = []
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "user":
            c = m.get("content")
            if isinstance(c, str):
                parts.append(c)
    return parts


def _extract_last_agent_content(messages: list[dict[str, Any]]) -> str:
    """Extract content from last agent turn for duplicate detection."""
    for m in reversed(messages):
        if isinstance(m, dict) and m.get("role") == "assistant":
            c = m.get("content")
            if isinstance(c, str):
                return c
    return ""


def _detect_noise_dumps(user_content: str) -> list[NoiseFinding]:
    """Detect noise dumps in user content. Returns list of findings with magnitude."""
    findings: list[NoiseFinding] = []

    for pattern, kind_base, min_chars in APPLE_SYSTEM_PATTERNS:
        for m in pattern.finditer(user_content):
            matched_text = m.group(0)
            if len(matched_text) >= min_chars:
                density = len(matched_text) / max(len(user_content), 1)
                findings.append(
                    NoiseFinding(
                        kind=f"{kind_base}_dump",
                        magnitude=len(matched_text),
                        density=density,
                        ticket_id=None,
                    )
                )

    for pattern, kind_base, min_chars in PADDLE_PATTERNS:
        for m in pattern.finditer(user_content):
            matched_text = m.group(0)
            if len(matched_text) >= min_chars:
                density = len(matched_text) / max(len(user_content), 1)
                findings.append(
                    NoiseFinding(
                        kind=f"{kind_base}_dump",
                        magnitude=len(matched_text),
                        density=density,
                        ticket_id=None,
                    )
                )

    for pattern, kind_base, min_chars in SWB_BANNER_PATTERNS:
        for m in pattern.finditer(user_content):
            matched_text = m.group(0)
            if len(matched_text) >= min_chars:
                density = len(matched_text) / max(len(user_content), 1)
                findings.append(
                    NoiseFinding(
                        kind=f"{kind_base}_dump",
                        magnitude=len(matched_text),
                        density=density,
                        ticket_id=None,
                    )
                )

    return findings


def _analyze_row(row: dict[str, Any], enc: tiktoken.Encoding) -> RowMetrics:
    """Compute metrics for a single ChatML row."""
    tid = row.get("ticket_id")
    if not isinstance(tid, int):
        tid = None

    messages = row.get("messages", [])
    if not isinstance(messages, list):
        messages = []

    # Token count: concatenated messages content
    full_content = " ".join(
        m.get("content", "")
        for m in messages
        if isinstance(m, dict) and isinstance(m.get("content"), str)
    )
    token_count = _count_tokens(full_content, enc)

    # Quote analysis on user turns
    user_contents = _extract_user_turns(messages)
    combined_user = "\n".join(user_contents)
    user_content_chars = len(combined_user)

    all_lines = combined_user.split("\n")
    quote_lines = sum(1 for line in all_lines if _RE_QUOTED_LINE.match(line))
    total_lines = len(all_lines)
    quote_ratio = quote_lines / total_lines if total_lines > 0 else 0.0

    # Noise dump detection
    findings = _detect_noise_dumps(combined_user)
    for f in findings:
        f.ticket_id = tid

    # Agent content hash for duplicate detection (long EOL templates)
    agent_content = _extract_last_agent_content(messages)
    agent_hash = _compute_content_hash(agent_content) if agent_content else None
    if agent_hash:
        if len(agent_content) > 200:
            agent_hash = f"{agent_hash}:{len(agent_content)}"
        else:
            agent_hash = None

    return RowMetrics(
        ticket_id=tid,
        token_count=token_count,
        quote_lines=quote_lines,
        total_lines=total_lines,
        quote_ratio=quote_ratio,
        user_content_chars=user_content_chars,
        findings=findings,
        agent_hash=agent_hash,
    )


def _aggregate_stats(rows: list[RowMetrics]) -> AggregateStats:
    """Aggregate row metrics into summary statistics."""
    stats = AggregateStats()
    stats.total_rows = len(rows)

    for row in rows:
        stats.token_counts.append(row.token_count)

        if row.quote_lines > 0:
            stats.rows_with_quotes += 1
            stats.quote_ratios.append(row.quote_ratio)
            if row.quote_ratio >= _HIGH_QUOTE_RATIO:
                if row.ticket_id is not None:
                    stats.high_quote_rows.append(row.ticket_id)

        for finding in row.findings:
            stats.noise_findings[finding.kind] = (
                stats.noise_findings.get(finding.kind, 0) + 1
            )
            stats.noise_char_totals[finding.kind] = (
                stats.noise_char_totals.get(finding.kind, 0) + finding.magnitude
            )
            if row.ticket_id is not None:
                if finding.kind not in stats.noise_rows:
                    stats.noise_rows[finding.kind] = []
                stats.noise_rows[finding.kind].append(row.ticket_id)

        if row.agent_hash is not None:
            stats.duplicate_hashes[row.agent_hash] += 1

    return stats


def _compute_percentile(values: list[int], p: float) -> int | float:
    """Compute percentile of sorted list."""
    if not values:
        return 0
    sorted_vals = sorted(values)
    idx = int(len(sorted_vals) * p)
    idx = min(idx, len(sorted_vals) - 1)
    return sorted_vals[idx]


def _format_report(stats: AggregateStats, per_row_limit: int = 0) -> dict[str, Any]:
    """Format aggregate stats as a dict for JSON/console output."""
    token_counts = stats.token_counts
    if token_counts:
        token_mean = sum(token_counts) / len(token_counts)
        token_median = _compute_percentile(token_counts, 0.5)
        token_p95 = _compute_percentile(token_counts, 0.95)
        token_max = max(token_counts)
    else:
        token_mean = token_median = token_p95 = token_max = 0

    # Noise findings with magnitude info
    noise_summary = {}
    for kind, count in sorted(stats.noise_findings.items(), key=lambda x: -x[1]):
        total_chars = stats.noise_char_totals.get(kind, 0)
        avg_chars = total_chars / count if count > 0 else 0
        noise_summary[kind] = {
            "rows_affected": count,
            "total_noise_chars": total_chars,
            "avg_noise_chars_per_row": round(avg_chars),
            "sample_ticket_ids": stats.noise_rows.get(kind, [])[:per_row_limit]
            if per_row_limit > 0
            else stats.noise_rows.get(kind, []),
        }

    # Top duplicate templates
    top_templates = []
    if stats.duplicate_hashes:
        for h, count in stats.duplicate_hashes.most_common(10):
            parts = h.split(":")
            hash_str = parts[0]
            length = int(parts[1]) if len(parts) > 1 else 0
            if count >= 2:
                top_templates.append(
                    {"hash": hash_str, "count": count, "length": length}
                )

    report: dict[str, Any] = {
        "total_rows": stats.total_rows,
        "token_stats": {
            "mean": round(token_mean, 1),
            "median": token_median,
            "p95": token_p95,
            "max": token_max,
        },
        "quoted_content": {
            "rows_with_quotes": stats.rows_with_quotes,
            "quote_ratio_mean": round(
                sum(stats.quote_ratios) / len(stats.quote_ratios), 3
            )
            if stats.quote_ratios
            else 0.0,
            "high_quote_rows": stats.high_quote_rows[:per_row_limit]
            if per_row_limit > 0
            else stats.high_quote_rows,
            "high_quote_count": len(stats.high_quote_rows),
        },
        "noise_dumps": noise_summary,
        "duplicate_agent_replies": {
            "potential_duplicates": sum(
                1 for c in stats.duplicate_hashes.values() if c >= 2
            ),
            "top_templates": top_templates,
        },
    }
    return report


def analyze_file(
    path: Path, enc: tiktoken.Encoding, per_row_limit: int = 0
) -> tuple[list[RowMetrics], dict[str, Any]]:
    """Load JSONL and compute noise metrics. Returns (row_metrics, aggregate_report)."""
    rows: list[RowMetrics] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(
                    f"analyze-sft-noise: {path} line {line_no}: bad JSON: {e}",
                    file=sys.stderr,
                )
                continue
            if not isinstance(obj, dict):
                continue
            metrics = _analyze_row(obj, enc)
            rows.append(metrics)

    stats = _aggregate_stats(rows)
    report = _format_report(stats, per_row_limit)
    return rows, report


def run_analyze_sft_noise(
    *,
    input_path: Path,
    output_path: Path | None,
    per_row_limit: int = 0,
) -> int:
    """Analyze noise in SFT dataset. Returns exit code."""
    enc = tiktoken.get_encoding("o200k_base")

    if not input_path.is_file():
        print(f"analyze-sft-noise: input not found: {input_path}", file=sys.stderr)
        return 1

    rows, report = analyze_file(input_path, enc, per_row_limit)

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print(f"analyze-sft-noise: wrote {output_path}")

    # Console output
    print(f"\n=== SFT Noise Analysis: {input_path.name} ===")
    print(f"Total rows: {report['total_rows']}")

    ts = report["token_stats"]
    print(f"\nToken Stats:")
    print(
        f"  mean: {ts['mean']}, median: {ts['median']}, p95: {ts['p95']}, max: {ts['max']}"
    )

    qc = report["quoted_content"]
    print(f"\nQuoted Content:")
    print(f"  rows with quotes: {qc['rows_with_quotes']}")
    print(f"  mean quote ratio: {qc['quote_ratio_mean']}")
    print(f"  high-quote rows: {qc['high_quote_count']}")

    nd = report.get("noise_dumps", {})
    if nd:
        print(f"\nNoise Dumps (chars indicate magnitude):")
        for kind, info in sorted(nd.items(), key=lambda x: -x[1]["total_noise_chars"]):
            print(f"  {kind}:")
            print(
                f"    rows: {info['rows_affected']}, total_chars: {info['total_noise_chars']}, avg_chars: {info['avg_noise_chars_per_row']}"
            )

    dup = report["duplicate_agent_replies"]
    if dup["top_templates"]:
        print(f"\nDuplicate Agent Replies (potential): {dup['potential_duplicates']}")
        for t in dup["top_templates"][:5]:
            print(f"  hash={t['hash']} count={t['count']} length={t['length']}")

    return 0
