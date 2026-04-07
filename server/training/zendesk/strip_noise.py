"""Strip noise patterns from ticket bodies (stage-2 pre-pass).

Removes automated system dumps, reseller boilerplate, and canned responses
identified in the noise analysis. Runs after normalize and diagnostics,
before signature stripping.

Patterns match extract_noise_details.py exactly.
"""

from __future__ import annotations

import re

from training.zendesk.strip_config import NoiseStripConfig

# ── noise detectors ──────────────────────────────────────────────
# Each returns (match_start, match_end, category) or None
# Matched exactly from extract_noise_details.py


def find_swb_alert(content: str) -> tuple[int, int, str] | None:
    """SWB Alert system dump: Machine Info + System Software Overview block."""
    # SWB Alert format with === separators
    m = re.search(
        r"Machine Info\n=+\nSoftware:\n\n\s*System Software Overview:", content
    )
    if m:
        return m.start(), m.end(), "swb_alert"
    # variant with + signs
    m = re.search(
        r"Machine Info\n=+\nSoftware:\n\n\+{4}System Software Overview:", content
    )
    if m:
        return m.start(), m.end(), "swb_alert"
    # iShowU HD Classic format: "Machine Info:\nSoftware:\n\n    System Software Overview:"
    m = re.search(r"Machine Info:\n+Software:\n+\s+System Software Overview:", content)
    if m:
        return m.start(), m.end(), "swb_alert"
    return None


def find_crash_trace(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Exception (?:Trace|Body):\n", content)
    if m:
        return m.start(), m.end(), "crash_trace"
    return None


def find_paddle_forward(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Paddle acts as a reseller", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    m = re.search(r"Paddle\.com abides by", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    return None


def find_paddle_bot(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Paddle Bot:", content)
    if m and "Buyer:" in content:
        return m.start(), m.end(), "paddle_bot"
    return None


def find_canned_cancel(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"I can confirm the subscription is cancelled", content)
    if m:
        return m.start(), m.end(), "canned_cancel"
    return None


def find_eol_boilerplate(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"end-of-lifed early 2018", content)
    if m:
        return m.start(), m.end(), "eol_boilerplate"
    return None


def find_zendesk_merge(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"was closed and merged into this request", content)
    if m:
        return m.start(), m.end(), "zendesk_merge"
    return None


def find_bing_translate(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"TRANSLATE with", content)
    if m:
        return m.start(), m.end(), "bing_translate"
    return None


def find_paddle_order_fwd(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Your Paddle Order", content)
    if m and "License Key" in content:
        return m.start(), m.end(), "paddle_order_fwd"
    return None


def find_conversation_id(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Conversation ID: [0-9a-f-]+ [0-9a-f-]+ 898c321", content)
    if m:
        return m.start(), m.end(), "conv_id"
    return None


def find_paddle_email_footer(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"This email is a service from Paddle\.", content)
    if m:
        return m.start(), m.end(), "paddle_footer"
    return None


def find_stripe_notif(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"weren't able to charge the credit card", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    m = re.search(r"payment to shinywhitebox ltd was unsuccessful", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    return None


def find_email_headers(content: str) -> tuple[int, int, str] | None:
    """Detect email header blocks (From, To, Date, Received) at start of content.

    Matches consecutive header lines that appear at the beginning of
    forwarded emails or Zendesk ticket exports. Does NOT match Subject
    as a standalone header (Subject provides context).
    """
    # Pattern: From: line followed by other headers (allowing blank lines between)
    # The key is that we need From: plus at least one of To:/Date:/Received:
    header_line = r"(?:To|Date|Received|Subject|Cc|Bcc)\s*:[^\n]*"

    # Pattern 1: Header block at start of content
    # From: line, then optional blank lines, then other headers, then blank line
    pattern_start = (
        r"^From\s*:[^\n]*\n(?:[ \t]*\n)*(?:" + header_line + r"\n(?:[ \t]*\n)*)+\n"
    )
    m = re.match(pattern_start, content, re.MULTILINE)
    if m:
        return m.start(), m.end(), "email_headers"

    # Pattern 2: Header block in middle of content
    pattern_mid = (
        r"\nFrom\s*:[^\n]*\n(?:[ \t]*\n)*(?:" + header_line + r"\n(?:[ \t]*\n)*)+\n"
    )
    m = re.search(pattern_mid, content)
    if m:
        return m.start(), m.end(), "email_headers"

    return None


def find_paddle_metadata(content: str) -> tuple[int, int, str] | None:
    """Detect Paddle metadata blocks (Buyer email, Order number, Product name).

    These are often left behind after conv_id or paddle_forward extraction.
    """
    # Look for any of the Paddle metadata patterns
    patterns = [
        r"Buyer email:\s*\S+@\S+",
        r"Order number:\s*\d+",
        r"Product name:\s*[^\n]+",
    ]

    # First, find any metadata pattern
    first_match = None
    for pattern in patterns:
        m = re.search(pattern, content)
        if m:
            first_match = m
            break

    if not first_match:
        return None

    # Find the block containing all adjacent metadata
    # Start from the beginning of the metadata block (look for separator before)
    block_start = first_match.start()
    pre_content = content[:block_start]

    # Look backwards for a separator (--, ---, or double newline)
    for sep_pattern in [r"--\s*$", r"---\s*$", r"\n\n\s*$"]:
        sep_match = re.search(sep_pattern, pre_content, re.MULTILINE)
        if sep_match:
            candidate_start = sep_match.end()
            # Verify this is reasonable (within 200 chars)
            if block_start - candidate_start < 200:
                block_start = candidate_start
                break

    # Find the end of the metadata block
    block_end = first_match.end()
    remaining = content[block_end:]

    for line in remaining.split("\n"):
        line_stripped = line.strip()
        if not line_stripped:
            block_end += 1  # Include the newline
            continue
        # Check if this line is metadata
        if any(re.search(p, line_stripped) for p in patterns):
            block_end += len(line) + 1
        elif line_stripped in ("--", "---"):
            block_end += len(line) + 1
            break  # Stop at separator
        else:
            break  # Not metadata, stop

    return block_start, block_end, "paddle_metadata"


DETECTORS = [
    find_email_headers,  # Must be early to catch header blocks
    find_paddle_metadata,  # Catch leftover Paddle metadata
    find_swb_alert,
    find_crash_trace,
    find_paddle_bot,
    find_paddle_forward,
    find_canned_cancel,
    find_eol_boilerplate,
    find_zendesk_merge,
    find_bing_translate,
    find_paddle_order_fwd,
    find_conversation_id,
    find_paddle_email_footer,
    find_stripe_notif,
]

# Categories to drop entirely (no training value)
DROP_CATEGORIES = {
    "canned_cancel",
    "eol_boilerplate",
    "swb_alert",
    "stripe_notif",
    "crash_trace",
    "paddle_bot",
    "paddle_order_fwd",
}

# ── improved extraction (change_2 v2) ──────────────────────────────


def extract_conv_id_payload_v2(content: str) -> str | None:
    """
    Improved extraction for conv_id (change_2 v2).

    The pattern is:
    - "Subject: ..." line
    - "We have received a support request from one of your buyers"
    - "Buyer query:" following that
    - Customer's actual query after "Buyer query:"
    - Conversation ID line at the end

    We want to extract everything after "Buyer query:" up to (but not including) the Conversation ID line.
    """
    # Check if this is a conv_id message
    conv_id_match = re.search(
        r"Conversation ID: [0-9a-f-]+ [0-9a-f-]+ 898c321", content
    )
    if not conv_id_match:
        return None

    # Look for the pattern: "Buyer query:"
    buyer_query_match = re.search(r"Buyer query:\s*\n", content)
    if not buyer_query_match:
        # Fallback: extract everything before Conversation ID, stripping boilerplate
        pre = content[: conv_id_match.start()]

        # Try to find where the actual customer conversation starts
        payload_start = 0

        # Look for the end of the Paddle boilerplate
        boilerplate_patterns = [
            r"Kind regards,?\s*\n",
            r"Best regards,?\s*\n",
            r"Thank you for your inquiry\.\s*\n",
        ]

        for pat in boilerplate_patterns:
            bm = re.search(pat, pre)
            if bm:
                payload_start = bm.end()
                break

        if payload_start == 0:
            # Try chat message pattern
            chat_pattern = r"\*\*[^*]+\*\*\s*(?:Yesterday|Today|\w+ \d+)"
            cm = re.search(chat_pattern, pre)
            if cm:
                payload_start = cm.start()
            else:
                # Fallback: strip Paddle forwarding boilerplate
                paddle_fwd = re.search(r"Paddle acts as a reseller", pre)
                if paddle_fwd:
                    payload_start = paddle_fwd.end()
                    star_line = re.search(r"\* \* \*", pre[payload_start:])
                    if star_line:
                        payload_start += star_line.end()

        payload = pre[payload_start:].strip()
        return payload

    # Extract everything after "Buyer query:" up to the Conversation ID line
    payload_start = buyer_query_match.end()
    payload_end = conv_id_match.start()

    payload = content[payload_start:payload_end].strip()

    # Clean up the payload - remove trailing noise
    # Remove Conversation ID lines (in case there are multiple)
    payload = re.sub(
        r"\n*Conversation ID: [0-9a-f-]+ [0-9a-f-]+ [0-9a-f]+\n*", "", payload
    )
    # Remove Paddle footer
    payload = re.sub(
        r"\n*This email is a service from Paddle\.\s*\n*\[[A-Z0-9-]+\]\s*$", "", payload
    )
    payload = payload.strip()

    return payload


def extract_paddle_forward_payload_v2(content: str) -> tuple[str | None, str]:
    """
    Improved extraction for paddle_forward (change_2 v2).

    Returns (extracted_content, action) where action is:
    - "EXTRACT_QUESTION": extracted user question
    - "EXTRACT_FORWARDED": extracted forwarded content
    - "DROP_PADDLE_BOT": Paddle Bot conversation, drop
    - "DROP_FALLBACK": extraction failed, drop
    """
    # Check if this is a Paddle Bot conversation - these should be dropped
    if re.search(r"Paddle Bot: Hi, I'm Kino", content):
        return None, "DROP_PADDLE_BOT"

    m = re.search(r"Paddle acts as a reseller", content)
    if not m:
        # Try the alternative pattern
        m = re.search(r"Paddle\.com abides by", content)
        if not m:
            return None, "DROP_FALLBACK"

    pre = content[: m.start()]
    post = content[m.start() :]

    # Find the Paddle signature line
    paddle_sig = re.search(r"Paddle Support \| London, UK \| Paddle\.net", post)

    if paddle_sig:
        # Check if there's a "Customer query:" section before the Paddle signature
        customer_query_match = re.search(
            r"Customer query:\s*\n", post[: paddle_sig.start()]
        )
        if customer_query_match:
            # Extract content after "Customer query:" up to the Paddle signature
            user_question = post[
                customer_query_match.end() : paddle_sig.start()
            ].strip()

            # Clean up the user question - remove trailing separator lines
            user_question = re.sub(r"\n*-{10,}\s*$", "", user_question)
            user_question = user_question.strip()

            if user_question:
                return user_question, "EXTRACT_QUESTION"

        # Fallback: Everything after the Paddle signature is the user's actual question
        user_question = post[paddle_sig.end() :].strip()

        # Clean up the user question - remove trailing noise
        # Remove Conversation ID lines
        user_question = re.sub(
            r"\n*Conversation ID: [0-9a-f-]+ [0-9a-f-]+ [0-9a-f]+\n*$",
            "",
            user_question,
        )
        # Remove Paddle footer
        user_question = re.sub(
            r"\n*This email is a service from Paddle\.\s*\n*\[[A-Z0-9-]+\]\s*$",
            "",
            user_question,
        )
        # Remove separator lines (----------------------------------------------)
        user_question = re.sub(r"\n*-{10,}\n*", "\n", user_question)
        user_question = user_question.strip()

        if user_question:
            return user_question, "EXTRACT_QUESTION"

    # Fallback: if no Paddle signature found, try to find the forwarded content
    # Look for "**Customer's message:**" pattern
    customer_msg = re.search(r"\*\*Customer\'?s? message:\*\*", post)
    if customer_msg:
        # Extract content after "**Customer's message:**"
        forwarded_content = post[customer_msg.end() :]

        # Find the end of the forwarded content (look for image URLs or Paddle footer)
        end_patterns = [
            r"!\[\]\(https://paddle\.s3\.amazonaws\.com/",
            r"Paddle Support \| London",
            r"\* \* \*\s*$",
        ]

        for pat in end_patterns:
            em = re.search(pat, forwarded_content)
            if em:
                forwarded_content = forwarded_content[: em.start()]
                break

        # Clean up the forwarded content
        forwarded_content = re.sub(
            r"^\s*_+", "", forwarded_content
        )  # Remove leading underscores
        forwarded_content = re.sub(
            r"_+\s*$", "", forwarded_content
        )  # Remove trailing underscores
        # Remove separator lines
        forwarded_content = re.sub(r"\n*-{10,}\n*", "\n", forwarded_content)
        forwarded_content = forwarded_content.strip()

        if forwarded_content:
            return forwarded_content, "EXTRACT_FORWARDED"

    # In change_2, FALLBACK cases are dropped
    return None, "DROP_FALLBACK"


def extract_zendesk_merge_payload(content: str) -> str | None:
    """
    For zendesk_merge, extract the merged ticket content.
    The structure is:
    - "Request #XXXXX "..." was closed and merged into this request."
    - ". Last comment in request #XXXXX:"
    - The actual merged content

    We want to extract the merged content.
    """
    m = re.search(r"was closed and merged into this request", content)
    if not m:
        return None

    post = content[m.start() :]

    # Find the "Last comment in request" line
    last_comment = re.search(r"\. Last comment in request #\d+:", post)

    if last_comment:
        # Extract the merged content after "Last comment in request #XXXX:"
        merged_content = post[last_comment.end() :].strip()

        if merged_content:
            return merged_content

    return None


# ── main stripping function ──────────────────────────────────────


def strip_noise(
    text: str,
    cfg: NoiseStripConfig,
) -> tuple[str, list[tuple[str, str]]]:
    """Remove noise patterns from ticket body.

    Returns stripped text and event tuples ("noise", <kind>) for each
    pattern that was applied.
    """
    if not cfg.enabled:
        return text, []

    events: list[tuple[str, str]] = []
    cur = text

    # Run all detectors
    for detect in DETECTORS:
        result = detect(cur)
        if result is None:
            continue
        match_start, match_end, category = result

        # ── drop categories (strip noise, keep content before) ──
        if category in DROP_CATEGORIES:
            if category == "canned_cancel" and cfg.drop_canned_cancel:
                events.append(("noise", "canned_cancel"))
                # Keep content before the noise pattern, unless it's just a greeting
                prefix = cur[:match_start].rstrip()
                # If prefix is just a greeting (e.g., "Hi.", "Hello."), drop entire message
                if prefix.lower() in ("hi", "hello", "hi.", "hello.", "hey", "hey."):
                    return "", events
                return prefix, events
            if category == "eol_boilerplate" and cfg.drop_eol_boilerplate:
                events.append(("noise", "eol_boilerplate"))
                prefix = cur[:match_start].rstrip()
                return prefix, events
            if category == "swb_alert" and cfg.drop_swb_alert:
                events.append(("noise", "swb_alert"))
                prefix = cur[:match_start].rstrip()
                return prefix, events
            if category == "stripe_notif" and cfg.drop_stripe_notif:
                events.append(("noise", "stripe_notif"))
                prefix = cur[:match_start].rstrip()
                return prefix, events
            if category == "crash_trace" and cfg.drop_crash_trace:
                events.append(("noise", "crash_trace"))
                prefix = cur[:match_start].rstrip()
                return prefix, events
            if category == "paddle_bot" and cfg.drop_paddle_bot:
                events.append(("noise", "paddle_bot"))
                # Paddle Bot conversations are entirely noise
                return "", events
            if category == "paddle_order_fwd" and cfg.drop_paddle_order_fwd:
                events.append(("noise", "paddle_order_fwd"))
                prefix = cur[:match_start].rstrip()
                return prefix, events

        # ── improved extraction (change_2 v2) ──
        if category == "conv_id" and cfg.strip_conv_id:
            payload = extract_conv_id_payload_v2(cur)
            if payload:
                events.append(("noise", "conv_id"))
                return payload, events

        if category == "paddle_forward" and cfg.strip_paddle_forward:
            extracted, action = extract_paddle_forward_payload_v2(cur)
            if action == "DROP_PADDLE_BOT":
                events.append(("noise", "paddle_bot"))
                return "", events
            if action == "DROP_FALLBACK":
                # Extraction failed, but keep content before the noise pattern
                events.append(("noise", "paddle_fallback"))
                prefix = cur[:match_start].rstrip()
                return prefix, events
            if extracted:
                events.append(("noise", "paddle_forward"))
                return extracted, events

        if category == "zendesk_merge" and cfg.strip_zendesk_merge:
            merged_content = extract_zendesk_merge_payload(cur)
            if merged_content:
                events.append(("noise", "zendesk_merge"))
                return merged_content, events

        # ── simple suffix strips ──
        if category == "paddle_footer" and cfg.strip_paddle_footer:
            # Strip from match to end
            cur = cur[:match_start].rstrip()
            events.append(("noise", "paddle_footer"))
            continue

        if category == "bing_translate" and cfg.strip_bing_translate:
            # Strip from match to end
            cur = cur[:match_start].rstrip()
            events.append(("noise", "bing_translate"))
            continue

        # ── email header stripping ──
        if category == "email_headers" and cfg.strip_email_headers:
            # Strip the header block, keep content after
            cur = cur[:match_start] + cur[match_end:]
            cur = cur.lstrip("\n")
            events.append(("noise", "email_headers"))
            continue

        # ── paddle metadata stripping ──
        if category == "paddle_metadata" and cfg.strip_paddle_metadata:
            # Strip the metadata block, keep content before and after
            cur = cur[:match_start] + cur[match_end:]
            cur = cur.strip()
            events.append(("noise", "paddle_metadata"))
            continue

    return cur, events
