#!/usr/bin/env python3
"""
Extract pre/match/post for each noise pattern occurrence in chatml.jsonl.
Outputs a structured report for manual cross-checking.

Usage:
  python3 extract_noise_details.py            # truncated table output
  python3 extract_noise_details.py --full      # full untruncated output (before change)
  python3 extract_noise_details.py --change1   # full output with change_1 improvements
  python3 extract_noise_details.py --change2   # full output with change_2 improvements
"""

import json
import re
import sys
from pathlib import Path

DATASET = Path("server/data/datasets/openai-4o/chatml.jsonl")
OUT_TRUNCATED = Path("docs/plans/noise/in depth/o4_noise_extraction_details.md")
OUT_FULL = Path("docs/plans/noise/in depth/o4_noise_extraction_full.md")
OUT_CHANGE1 = Path("docs/plans/noise/in depth/o4_noise_extraction_change_1.md")
OUT_CHANGE2 = Path("docs/plans/noise/in depth/o4_noise_extraction_change_2.md")

FULL_MODE = "--full" in sys.argv
CHANGE1_MODE = "--change1" in sys.argv
CHANGE2_MODE = "--change2" in sys.argv

# Categories to drop entirely in change_1 (per plan to implement.md)
DROP_CATEGORIES = {
    "canned_cancel",  # Just confirmations, no training value
    "eol_boilerplate",  # All can be dropped
    "swb_alert",  # All can be dropped
    "stripe_notif",  # All can be dropped
    "crash_trace",  # All can be dropped
    "paddle_bot",  # All can be dropped
    "paddle_order_fwd",  # All can be dropped
}

# Additional categories to drop in change_2
DROP_CATEGORIES_CHANGE2 = DROP_CATEGORIES  # Same as change_1 for now

# Categories that need improved extraction in change_1
IMPROVED_CATEGORIES = {
    "bing_translate",  # Extend match to include full post
    "conv_id",  # Extract actual conversation payload
    "paddle_forward",  # Extract user's question from post
    "zendesk_merge",  # Match more context
    "paddle_footer",  # May become irrelevant after paddle_forward
}

# ── noise detectors ──────────────────────────────────────────────
# Each returns (match_start, match_end, category) or None


def find_swb_alert(content):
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


def find_crash_trace(content):
    m = re.search(r"Exception (?:Trace|Body):\n", content)
    if m:
        return m.start(), m.end(), "crash_trace"
    return None


def find_paddle_forward(content):
    m = re.search(r"Paddle acts as a reseller", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    m = re.search(r"Paddle\.com abides by", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    return None


def find_paddle_bot(content):
    m = re.search(r"Paddle Bot:", content)
    if m and "Buyer:" in content:
        return m.start(), m.end(), "paddle_bot"
    return None


def find_canned_cancel(content):
    m = re.search(r"I can confirm the subscription is cancelled", content)
    if m:
        return m.start(), m.end(), "canned_cancel"
    return None


def find_eol_boilerplate(content):
    m = re.search(r"end-of-lifed early 2018", content)
    if m:
        return m.start(), m.end(), "eol_boilerplate"
    return None


def find_zendesk_merge(content):
    m = re.search(r"was closed and merged into this request", content)
    if m:
        return m.start(), m.end(), "zendesk_merge"
    return None


def find_bing_translate(content):
    m = re.search(r"TRANSLATE with", content)
    if m:
        return m.start(), m.end(), "bing_translate"
    return None


def find_paddle_order_fwd(content):
    m = re.search(r"Your Paddle Order", content)
    if m and "License Key" in content:
        return m.start(), m.end(), "paddle_order_fwd"
    return None


def find_conversation_id(content):
    m = re.search(r"Conversation ID: [0-9a-f-]+ [0-9a-f-]+ 898c321", content)
    if m:
        return m.start(), m.end(), "conv_id"
    return None


def find_paddle_email_footer(content):
    m = re.search(r"This email is a service from Paddle\.", content)
    if m:
        return m.start(), m.end(), "paddle_footer"
    return None


def find_stripe_notif(content):
    m = re.search(r"weren't able to charge the credit card", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    m = re.search(r"payment to shinywhitebox ltd was unsuccessful", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    return None


# ── improved extraction for change_1 ──────────────────────────────


def extract_bing_translate_full(content):
    """
    Extend match to include the full Bing Translator widget dump.
    The post contains language list, embed code, etc. that should all be matched.
    """
    m = re.search(r"TRANSLATE with", content)
    if not m:
        return None
    # Extend match to end of content (the entire rest is the widget dump)
    return m.start(), len(content), "bing_translate"


def extract_conv_id_payload_v2(content):
    """
    Improved extraction for conv_id (change_2).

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
        return 0, len(content), "conv_id", payload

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

    # The match is everything from start to end (the entire message is noise)
    return 0, len(content), "conv_id", payload


def extract_paddle_forward_payload_v2(content):
    """
    Improved extraction for paddle_forward (change_2).

    Changes from v1:
    1. Remove "----------------------------------------------" from extracted user question
    2. Tickets with "Paddle Bot: Hi, I'm Kino" should return DROP signal
    3. FALLBACK cases return DROP signal instead of None
    """
    # Check if this is a Paddle Bot conversation - these should be dropped
    if re.search(r"Paddle Bot: Hi, I'm Kino", content):
        return 0, len(content), "paddle_forward", None, "DROP_PADDLE_BOT"

    m = re.search(r"Paddle acts as a reseller", content)
    if not m:
        # Try the alternative pattern
        m = re.search(r"Paddle\.com abides by", content)
        if not m:
            return None

    pre = content[: m.start()]
    post = content[m.start() :]

    # Find the Paddle signature line
    paddle_sig = re.search(r"Paddle Support \| London, UK \| Paddle\.net", post)

    if paddle_sig:
        # Everything after the Paddle signature is the user's actual question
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
            # The match is everything up to and including the Paddle signature
            match_end = m.start() + paddle_sig.end()
            return (
                m.start(),
                match_end,
                "paddle_forward",
                user_question,
                "EXTRACT_QUESTION",
            )

    # Fallback: if no Paddle signature found, try to find the forwarded content
    # Look for "**Customer's message:**" pattern
    customer_msg = re.search(r"\*\*Customer\'?s? message:\*\*", post)
    if customer_msg:
        # Extract content after "**Customer's message:**"
        forwarded_content = post[customer_msg.end() :]

        # Find the end of the forwarded content (look for image URLs or Paddle footer)
        end_patterns = [
            r"![](https://paddle\.s3\.amazonaws\.com/",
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
            match_end = m.start() + customer_msg.end()
            return (
                m.start(),
                match_end,
                "paddle_forward",
                forwarded_content,
                "EXTRACT_FORWARDED",
            )

    # In change_2, FALLBACK cases are dropped
    return m.start(), m.end(), "paddle_forward", None, "DROP_FALLBACK"


def extract_paddle_forward_payload(content):
    """
    Original extraction for paddle_forward (for non-change2 modes).
    """
    m = re.search(r"Paddle acts as a reseller", content)
    if not m:
        # Try the alternative pattern
        m = re.search(r"Paddle\.com abides by", content)
        if not m:
            return None

    pre = content[: m.start()]
    post = content[m.start() :]

    # Find the Paddle signature line
    paddle_sig = re.search(r"Paddle Support \| London, UK \| Paddle\.net", post)

    if paddle_sig:
        # Everything after the Paddle signature is the user's actual question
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
        user_question = user_question.strip()

        if user_question:
            # The match is everything up to and including the Paddle signature
            match_end = m.start() + paddle_sig.end()
            return m.start(), match_end, "paddle_forward", user_question

    # Fallback: if no Paddle signature found, try to find the forwarded content
    # Look for "**Customer's message:**" pattern
    customer_msg = re.search(r"\*\*Customer\'?s? message:\*\*", post)
    if customer_msg:
        # Extract content after "**Customer's message:**"
        forwarded_content = post[customer_msg.end() :]

        # Find the end of the forwarded content (look for image URLs or Paddle footer)
        end_patterns = [
            r"![](https://paddle\.s3\.amazonaws\.com/",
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
        forwarded_content = forwarded_content.strip()

        if forwarded_content:
            match_end = m.start() + customer_msg.end()
            return m.start(), match_end, "paddle_forward", forwarded_content

    # Last resort: return the original extraction
    return m.start(), m.end(), "paddle_forward", None


def extract_zendesk_merge_payload(content):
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

    pre = content[: m.start()]
    post = content[m.start() :]

    # Find the "Last comment in request" line
    last_comment = re.search(r"\. Last comment in request #\d+:", post)

    if last_comment:
        # Extract the merged content after "Last comment in request #XXXX:"
        merged_content = post[last_comment.end() :].strip()

        if merged_content:
            match_end = m.start() + last_comment.end()
            return m.start(), match_end, "zendesk_merge", merged_content

    # Fallback: just return the original extraction
    return m.start(), m.end(), "zendesk_merge", None


DETECTORS = [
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

# ── extraction logic ─────────────────────────────────────────────


def truncate(s, maxlen=200):
    """Truncate string for display, showing start or end."""
    s = s.replace("\n", "\\n")
    if len(s) <= maxlen:
        return s
    return s[:maxlen] + "…"


def truncate_start(s, maxlen=200):
    """Truncate from the START (for 'post' context we want the end)."""
    s = s.replace("\n", "\\n")
    if len(s) <= maxlen:
        return s
    return "…" + s[-maxlen:]


def classify_useful_location(role, category, pre, post):
    """
    Determine if the useful Q/A content is in pre, post, both, or neither.

    Rules:
    - assistant + canned_cancel: useful content is in PRE (agent said something before the canned line)
    - assistant + eol_boilerplate: useful content is in PRE (agent said something before the boilerplate)
    - assistant + zendesk_merge: useful content is in POST (the merged ticket content follows)
    - user + swb_alert: useful content is in PRE (error message is before Machine Info) or POST (customer message after dump)
    - user + crash_trace: useful content is in PRE (app name/version/error is before Exception Trace)
    - user + paddle_forward: useful content is in POST (customer query is embedded after the template)
    - user + paddle_bot: useful content is in POST (customer's original query is after bot transcript)
    - user + bing_translate: useful content is in PRE (customer message before the widget dump)
    - user + paddle_order_fwd: useful content is in PRE (customer message before forwarded order)
    - user + conv_id: useful content is in PRE (the message before the tracking ID)
    - user + paddle_footer: useful content is in PRE (message before footer)
    - user + stripe_notif: useful content is in PRE (customer message before forwarded notification)
    """
    pre_stripped = pre.strip()
    post_stripped = post.strip()
    has_pre = len(pre_stripped) > 5
    has_post = len(post_stripped) > 5

    if role == "assistant":
        if category in ("canned_cancel", "eol_boilerplate"):
            if has_pre:
                return "pre"
            return "neither"  # entire message is the noise
        if category == "zendesk_merge":
            return "post" if has_post else "neither"
        return "pre" if has_pre else "neither"
    else:  # user
        if category in ("swb_alert", "crash_trace"):
            # Error message is typically right before Machine Info / Exception Trace
            # But customer may also add text after the dump
            if has_pre and has_post:
                return "both"
            if has_pre:
                return "pre"
            if has_post:
                return "post"
            return "neither"
        if category in ("paddle_forward", "paddle_bot"):
            return "post" if has_post else "neither"
        if category in (
            "bing_translate",
            "paddle_order_fwd",
            "conv_id",
            "paddle_footer",
            "stripe_notif",
        ):
            return "pre" if has_pre else "neither"
        return "pre" if has_pre else ("post" if has_post else "neither")


def process_row(row, line_num):
    """Process a single JSONL row, return list of extraction records."""
    records = []
    ticket_id = row.get("ticket_id", "?")

    for msg in row.get("messages", []):
        content = msg.get("content", "")
        role = msg.get("role", "")

        for detect in DETECTORS:
            result = detect(content)
            if result is None:
                continue
            match_start, match_end, category = result

            # ── change_1 mode: handle drop categories ──
            if CHANGE1_MODE and category in DROP_CATEGORIES:
                records.append(
                    {
                        "ticket_id": ticket_id,
                        "line": line_num,
                        "role": role,
                        "category": category,
                        "pre": "",
                        "match": content,  # entire message is noise
                        "post": "",
                        "useful_in": "drop",
                        "pattern_feasible": "drop",
                        "action": "DROP",
                    }
                )
                continue

            # ── change_1 mode: improved extraction for specific categories ──
            if CHANGE1_MODE:
                if category == "bing_translate":
                    result2 = extract_bing_translate_full(content)
                    if result2:
                        ms, me, cat = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "useful_in": "pre",
                                "pattern_feasible": "easy",
                                "action": "EXTRACT",
                            }
                        )
                        continue

                elif category == "conv_id":
                    result2 = extract_conv_id_payload(content)
                    if result2 and len(result2) == 4:
                        ms, me, cat, payload = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "payload": payload,
                                "useful_in": "payload",
                                "pattern_feasible": "improved",
                                "action": "EXTRACT_PAYLOAD",
                            }
                        )
                        continue

                elif category == "paddle_forward":
                    result2 = extract_paddle_forward_payload(content)
                    if result2 and len(result2) == 4:
                        ms, me, cat, user_question = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "user_question": user_question,
                                "useful_in": "user_question"
                                if user_question
                                else "post",
                                "pattern_feasible": "improved"
                                if user_question
                                else "medium",
                                "action": "EXTRACT_QUESTION"
                                if user_question
                                else "FALLBACK",
                            }
                        )
                        continue

                elif category == "zendesk_merge":
                    result2 = extract_zendesk_merge_payload(content)
                    if result2 and len(result2) == 4:
                        ms, me, cat, merged_content = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "merged_content": merged_content,
                                "useful_in": "merged_content"
                                if merged_content
                                else "post",
                                "pattern_feasible": "improved"
                                if merged_content
                                else "medium",
                                "action": "EXTRACT_MERGED"
                                if merged_content
                                else "FALLBACK",
                            }
                        )
                        continue

                elif category == "paddle_footer":
                    # In change_1, paddle_footer is handled by paddle_forward
                    # Just mark it as handled by paddle_forward
                    records.append(
                        {
                            "ticket_id": ticket_id,
                            "line": line_num,
                            "role": role,
                            "category": category,
                            "pre": content[:match_start],
                            "match": content[match_start:match_end],
                            "post": content[match_end:],
                            "useful_in": "pre",
                            "pattern_feasible": "handled_by_paddle_forward",
                            "action": "SKIP handled_by_paddle_forward",
                        }
                    )
                    continue

            # ── change_2 mode: improved extraction ──
            if CHANGE2_MODE:
                # First check drop categories (same as change_1)
                if category in DROP_CATEGORIES:
                    records.append(
                        {
                            "ticket_id": ticket_id,
                            "line": line_num,
                            "role": role,
                            "category": category,
                            "pre": "",
                            "match": content,  # entire message is noise
                            "post": "",
                            "useful_in": "drop",
                            "pattern_feasible": "drop",
                            "action": "DROP",
                        }
                    )
                    continue

                if category == "bing_translate":
                    result2 = extract_bing_translate_full(content)
                    if result2:
                        ms, me, cat = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "useful_in": "pre",
                                "pattern_feasible": "easy",
                                "action": "EXTRACT",
                            }
                        )
                        continue

                elif category == "conv_id":
                    # Use improved v2 extraction
                    result2 = extract_conv_id_payload_v2(content)
                    if result2 and len(result2) == 4:
                        ms, me, cat, payload = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "payload": payload,
                                "useful_in": "payload",
                                "pattern_feasible": "improved_v2",
                                "action": "EXTRACT_PAYLOAD_V2",
                            }
                        )
                        continue

                elif category == "paddle_forward":
                    # Use improved v2 extraction
                    result2 = extract_paddle_forward_payload_v2(content)
                    if result2 and len(result2) == 5:
                        ms, me, cat, user_question, action = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]

                        if action in ("DROP_PADDLE_BOT", "DROP_FALLBACK"):
                            # Drop these tickets
                            records.append(
                                {
                                    "ticket_id": ticket_id,
                                    "line": line_num,
                                    "role": role,
                                    "category": cat,
                                    "pre": "",
                                    "match": content,
                                    "post": "",
                                    "useful_in": "drop",
                                    "pattern_feasible": "drop",
                                    "action": action,
                                }
                            )
                        else:
                            records.append(
                                {
                                    "ticket_id": ticket_id,
                                    "line": line_num,
                                    "role": role,
                                    "category": cat,
                                    "pre": pre,
                                    "match": match,
                                    "post": post,
                                    "user_question": user_question,
                                    "useful_in": "user_question"
                                    if user_question
                                    else "post",
                                    "pattern_feasible": "improved_v2"
                                    if user_question
                                    else "medium",
                                    "action": action,
                                }
                            )
                        continue

                elif category == "zendesk_merge":
                    result2 = extract_zendesk_merge_payload(content)
                    if result2 and len(result2) == 4:
                        ms, me, cat, merged_content = result2
                        pre = content[:ms]
                        match = content[ms:me]
                        post = content[me:]
                        records.append(
                            {
                                "ticket_id": ticket_id,
                                "line": line_num,
                                "role": role,
                                "category": cat,
                                "pre": pre,
                                "match": match,
                                "post": post,
                                "merged_content": merged_content,
                                "useful_in": "merged_content"
                                if merged_content
                                else "post",
                                "pattern_feasible": "improved"
                                if merged_content
                                else "medium",
                                "action": "EXTRACT_MERGED"
                                if merged_content
                                else "FALLBACK",
                            }
                        )
                        continue

                elif category == "paddle_footer":
                    records.append(
                        {
                            "ticket_id": ticket_id,
                            "line": line_num,
                            "role": role,
                            "category": category,
                            "pre": content[:match_start],
                            "match": content[match_start:match_end],
                            "post": content[match_end:],
                            "useful_in": "pre",
                            "pattern_feasible": "handled_by_paddle_forward",
                            "action": "SKIP handled_by_paddle_forward",
                        }
                    )
                    continue

            # ── original extraction logic ──
            # find the full extent of the noise block
            # for SWB alerts, extend to end of the dump (look for next section or end)
            # for crash traces, extend to end of stack trace
            full_match_end = match_end
            if category == "swb_alert":
                # extend past Machine Info to end of the system dump
                # look for the end of the Audio/Accessibility/Diagnostics sections
                rest = content[match_end:]
                # the dump typically ends before the next message or at end of content
                # look for common terminators
                for terminator in [
                    "\n\n\n",
                    "Conversation ID:",
                    "This email is a service",
                ]:
                    idx = rest.find(terminator)
                    if idx > 0:
                        full_match_end = match_end + idx
                        break
                else:
                    full_match_end = len(content)
            elif category == "crash_trace":
                # stack trace ends at blank line or end of content
                rest = content[match_end:]
                idx = rest.find("\n\n")
                if idx > 0:
                    full_match_end = match_end + idx
                else:
                    full_match_end = len(content)
            elif category == "paddle_bot":
                # bot transcript runs until the end or until a separator
                full_match_end = len(content)
            elif category == "eol_boilerplate":
                # find the end of the boilerplate block
                rest = content[match_end:]
                # typically ends with "Kind Regards," or the end of message
                for term in [
                    "Kind Regards",
                    "kind regards",
                    "let me know",
                    "Hope that",
                ]:
                    idx = rest.find(term)
                    if idx > 0:
                        full_match_end = match_end + idx
                        break
                else:
                    full_match_end = len(content)

            pre = content[:match_start]
            match = content[match_start:full_match_end]
            post = content[full_match_end:]

            useful_in = classify_useful_location(role, category, pre, post)

            # assess pattern-matchability
            # "easy" = noise is at start or end, can be stripped with simple regex
            # "hard" = noise is interleaved with useful content
            if role == "assistant" and category in ("canned_cancel",):
                pattern_feasible = "easy" if not pre.strip() else "easy"
            elif role == "user" and category == "swb_alert":
                pattern_feasible = "medium"  # need to keep error section
            elif role == "user" and category == "paddle_forward":
                pattern_feasible = "medium"  # need to extract embedded query
            elif role == "user" and category == "paddle_bot":
                pattern_feasible = (
                    "hard"  # bot transcript interleaved with customer msgs
                )
            elif category in ("conv_id", "paddle_footer"):
                pattern_feasible = "easy"  # simple suffix strip
            elif category == "bing_translate":
                pattern_feasible = "easy"  # simple suffix strip
            elif category == "crash_trace":
                pattern_feasible = "medium"  # keep error, strip trace
            elif category == "eol_boilerplate":
                pattern_feasible = "easy" if not pre.strip() else "medium"
            elif category == "zendesk_merge":
                pattern_feasible = "medium"
            else:
                pattern_feasible = "medium"

            records.append(
                {
                    "ticket_id": ticket_id,
                    "line": line_num,
                    "role": role,
                    "category": category,
                    "pre": pre,
                    "match": match,
                    "post": post,
                    "useful_in": useful_in,
                    "pattern_feasible": pattern_feasible,
                    "action": "ORIGINAL",
                }
            )

    return records


def write_summary_table(f, all_records):
    """Write the summary feasibility table."""
    f.write("## Summary: Pattern Feasibility by Category\n\n")
    f.write(
        "| Category | Count | Useful in PRE | Useful in POST | Useful in BOTH | Useful in NEITHER | DROP | Payload | Pattern feasible |\n"
    )
    f.write(
        "|----------|-------|---------------|----------------|----------------|-------------------|------|---------|------------------|\n"
    )

    cats = {}
    for r in all_records:
        c = r["category"]
        if c not in cats:
            cats[c] = {
                "total": 0,
                "pre": 0,
                "post": 0,
                "both": 0,
                "neither": 0,
                "drop": 0,
                "payload": 0,
                "feasible": set(),
            }
        cats[c]["total"] += 1
        ui = r.get("useful_in", "")
        if ui in (
            "pre",
            "post",
            "both",
            "neither",
            "drop",
            "payload",
            "user_question",
            "merged_content",
        ):
            if ui == "user_question" or ui == "merged_content":
                cats[c]["payload"] += 1
            else:
                cats[c][ui] = cats[c].get(ui, 0) + 1
        cats[c]["feasible"].add(r.get("pattern_feasible", "unknown"))

    for cat, d in sorted(cats.items(), key=lambda x: -x[1]["total"]):
        feas = "/".join(sorted(d["feasible"]))
        f.write(
            f"| {cat} | {d['total']} | {d['pre']} | {d['post']} | {d['both']} | {d['neither']} | {d['drop']} | {d['payload']} | {feas} |\n"
        )
    f.write("\n---\n\n")


def write_truncated(f, all_records):
    """Write truncated table output (original format)."""
    f.write("# Noise Extraction Details: Pre / Match / Post\n\n")
    f.write(f"**Generated**: from `chatml.jsonl` ({3635} rows)\n")
    f.write(f"**Total noise occurrences found**: {len(all_records)}\n\n")
    f.write("For each occurrence, we show:\n")
    f.write("- **Pre**: content before the noise match\n")
    f.write("- **Match**: the noise pattern itself\n")
    f.write("- **Post**: content after the noise match\n")
    f.write(
        "- **Useful in**: where the actual question/answer lives (`pre`, `post`, `both`, `neither`)\n"
    )
    f.write(
        "- **Pattern feasible**: whether simple regex can strip this (`easy`, `medium`, `hard`)\n\n"
    )
    f.write("---\n\n")

    write_summary_table(f, all_records)

    # per-category detail tables
    current_cat = None
    for r in all_records:
        if r["category"] != current_cat:
            current_cat = r["category"]
            f.write(f"\n## {current_cat}\n\n")
            f.write(
                "| Ticket | Line | Role | Pre (truncated) | Match (truncated) | Post (truncated) | Useful in | Pattern feasible |\n"
            )
            f.write(
                "|--------|------|------|-----------------|-------------------|------------------|-----------|------------------|\n"
            )

        pre_t = truncate(r["pre"], 120).replace("|", "\\|")
        match_t = truncate(r["match"], 120).replace("|", "\\|")
        post_t = truncate_start(r["post"], 120).replace("|", "\\|")

        f.write(
            f"| {r['ticket_id']} | {r['line']} | {r['role']} | {pre_t} | {match_t} | {post_t} | {r['useful_in']} | {r['pattern_feasible']} |\n"
        )


def escape_for_md(s):
    """Escape content for display in markdown code blocks."""
    # Replace triple backticks with escaped version to avoid breaking code blocks
    return s.replace("```", "\\`\\`\\`")


def write_full(f, all_records, change1=False, change2=False):
    """Write full untruncated output using code blocks."""
    if change2:
        title = "Noise Extraction Details: Pre / Match / Post (CHANGE_2)"
    elif change1:
        title = "Noise Extraction Details: Pre / Match / Post (CHANGE_1)"
    else:
        title = "Noise Extraction Details: Pre / Match / Post (FULL)"
    f.write(f"# {title}\n\n")
    f.write(f"**Generated**: from `chatml.jsonl` ({3635} rows)\n")
    f.write(f"**Total noise occurrences found**: {len(all_records)}\n\n")

    if change1 or change2:
        # Count actions
        actions = {}
        for r in all_records:
            a = r.get("action", "ORIGINAL")
            actions[a] = actions.get(a, 0) + 1

        label = "Change_2" if change2 else "Change_1"
        f.write(f"**{label} actions:**\n")
        for a, count in sorted(actions.items(), key=lambda x: -x[1]):
            f.write(f"- {a}: {count}\n")
        f.write("\n")

    f.write("For each occurrence, we show the **full** content:\n")
    f.write("- **Pre**: content before the noise match\n")
    f.write("- **Match**: the noise pattern itself\n")
    f.write("- **Post**: content after the noise match\n")
    f.write(
        "- **Useful in**: where the actual question/answer lives (`pre`, `post`, `both`, `neither`, `drop`, `payload`, `user_question`, `merged_content`)\n"
    )
    f.write(
        "- **Pattern feasible**: whether simple regex can strip this (`easy`, `medium`, `hard`, `drop`, `improved`, `improved_v2`)\n"
    )
    if change1 or change2:
        f.write("- **Action**: what the extraction will do with this record\n")
    f.write("\n---\n\n")

    write_summary_table(f, all_records)

    # per-category detail blocks (full content, not tables)
    current_cat = None
    for r in all_records:
        if r["category"] != current_cat:
            current_cat = r["category"]
            f.write(f"\n## {current_cat}\n\n")

        action = r.get("action", "")

        # For DROP actions, show minimal info
        if action == "DROP":
            f.write(f"### Ticket {r['ticket_id']} (line {r['line']}, {r['role']})\n\n")
            f.write(
                f"**Action**: DROP - This ticket will be excluded from training data\n\n"
            )
            f.write("**Reason**: ")
            if r["category"] == "canned_cancel":
                f.write("Canned cancellation confirmation - no training value\n")
            elif r["category"] == "eol_boilerplate":
                f.write("End-of-life boilerplate - duplicated across many tickets\n")
            elif r["category"] == "swb_alert":
                f.write("System diagnostic dump - irrelevant system info\n")
            elif r["category"] == "stripe_notif":
                f.write("Stripe payment notification - billing noise\n")
            elif r["category"] == "crash_trace":
                f.write("Crash stack trace - technical dump noise\n")
            elif r["category"] == "paddle_bot":
                f.write("Paddle bot conversation - irrelevant bot transcript\n")
            elif r["category"] == "paddle_order_fwd":
                f.write("Paddle order forwarding - receipt template noise\n")
            else:
                f.write("Noise pattern with no training value\n")
            f.write("\n---\n\n")
            continue

        # For SKIP actions, show minimal info
        if action.startswith("SKIP"):
            f.write(f"### Ticket {r['ticket_id']} (line {r['line']}, {r['role']})\n\n")
            f.write(f"**Action**: {action}\n\n")
            f.write(
                f"**Reason**: This pattern is handled by paddle_forward processing\n\n"
            )
            f.write("---\n\n")
            continue

        pre_escaped = escape_for_md(r["pre"])
        match_escaped = escape_for_md(r["match"])
        post_escaped = escape_for_md(r["post"])

        f.write(f"### Ticket {r['ticket_id']} (line {r['line']}, {r['role']})\n\n")
        f.write(
            f"**Useful in**: {r['useful_in']} | **Pattern feasible**: {r['pattern_feasible']}"
        )
        if action:
            f.write(f" | **Action**: {action}")
        f.write("\n\n")

        # Show extracted payload/user_question/merged_content if available
        if "payload" in r and r["payload"]:
            f.write("**Extracted Payload** (conversation content):\n```\n")
            f.write(escape_for_md(r["payload"]))
            f.write("\n```\n\n")

        if "user_question" in r and r["user_question"]:
            f.write("**Extracted User Question**:\n```\n")
            f.write(escape_for_md(r["user_question"]))
            f.write("\n```\n\n")

        if "merged_content" in r and r["merged_content"]:
            f.write("**Extracted Merged Content**:\n```\n")
            f.write(escape_for_md(r["merged_content"]))
            f.write("\n```\n\n")

        f.write("**Pre**:\n```\n")
        f.write(pre_escaped if pre_escaped else "(empty)")
        f.write("\n```\n\n")

        f.write("**Match**:\n```\n")
        f.write(match_escaped)
        f.write("\n```\n\n")

        f.write("**Post**:\n```\n")
        f.write(post_escaped if post_escaped else "(empty)")
        f.write("\n```\n\n")

        f.write("---\n\n")


def main():
    all_records = []
    with open(DATASET) as f:
        for line_num, line in enumerate(f, 1):
            row = json.loads(line)
            recs = process_row(row, line_num)
            all_records.extend(recs)

    # sort by category, then ticket_id
    all_records.sort(key=lambda r: (r["category"], r["ticket_id"]))

    if CHANGE2_MODE:
        with open(OUT_CHANGE2, "w") as f:
            write_full(f, all_records, change1=True, change2=True)
        print(f"Wrote {len(all_records)} change_2 extraction records to {OUT_CHANGE2}")
    elif CHANGE1_MODE:
        with open(OUT_CHANGE1, "w") as f:
            write_full(f, all_records, change1=True)
        print(f"Wrote {len(all_records)} change_1 extraction records to {OUT_CHANGE1}")
    elif FULL_MODE:
        with open(OUT_FULL, "w") as f:
            write_full(f, all_records, change1=False)
        print(f"Wrote {len(all_records)} full extraction records to {OUT_FULL}")
    else:
        with open(OUT_TRUNCATED, "w") as f:
            write_truncated(f, all_records)
        print(
            f"Wrote {len(all_records)} truncated extraction records to {OUT_TRUNCATED}"
        )

    # print summary to stdout
    cats_summary = {}
    actions_summary = {}
    for r in all_records:
        c = r["category"]
        if c not in cats_summary:
            cats_summary[c] = {
                "total": 0,
                "pre": 0,
                "post": 0,
                "both": 0,
                "neither": 0,
                "drop": 0,
                "payload": 0,
                "user_question": 0,
                "merged_content": 0,
            }
        cats_summary[c]["total"] += 1
        ui = r.get("useful_in", "")
        if ui in cats_summary[c]:
            cats_summary[c][ui] += 1

        action = r.get("action", "ORIGINAL")
        actions_summary[action] = actions_summary.get(action, 0) + 1

    print("\nSummary:")
    for cat, d in sorted(cats_summary.items(), key=lambda x: -x[1]["total"]):
        parts = [f"  {cat}: {d['total']} total"]
        for k in [
            "pre",
            "post",
            "both",
            "neither",
            "drop",
            "payload",
            "user_question",
            "merged_content",
        ]:
            if d.get(k, 0) > 0:
                parts.append(f"{k}={d[k]}")
        print(" | ".join(parts))

    if CHANGE1_MODE or CHANGE2_MODE:
        print("\nAction summary:")
        for action, count in sorted(actions_summary.items(), key=lambda x: -x[1]):
            print(f"  {action}: {count}")

    # For change_2, list all DROP_PADDLE_BOT and DROP_FALLBACK ticket IDs
    if CHANGE2_MODE:
        drop_paddle_bot = [
            r["ticket_id"] for r in all_records if r.get("action") == "DROP_PADDLE_BOT"
        ]
        drop_fallback = [
            r["ticket_id"] for r in all_records if r.get("action") == "DROP_FALLBACK"
        ]
        if drop_paddle_bot:
            print(
                f"\nDROP_PADDLE_BOT tickets ({len(drop_paddle_bot)}): {drop_paddle_bot}"
            )
        if drop_fallback:
            print(f"\nDROP_FALLBACK tickets ({len(drop_fallback)}): {drop_fallback}")


if __name__ == "__main__":
    main()
