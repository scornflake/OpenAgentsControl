# Noise Filtering Pass 3: Improvement Plan

**Date**: 2026-04-07  
**Source**: Analysis of `tickets.ndjson` (7,646 tickets) and `chatml.jsonl` (3,634 records)  
**Analysis Script**: `server/analyze_noise_failures.py`

---

## Executive Summary

Stage 2 noise filtering is working for **95.4%** of tickets. However, **354 tickets (4.6%)** contain noise that should have been filtered. The main gaps are:

1. **Email headers (From/To/Date/Received)** — 470 tickets affected, NOT in the 12-category list
2. **12-category patterns detected but not dropped** — Config flags may be disabled
3. **Paddle metadata not fully extracted** — Buyer email, order number, product name remain

Stage 3 (answer selection) cleans up most noise, leaving only **0.7%** of chatml records with noise.

---

## Current State

### Tickets Analysis (tickets.ndjson)

| Metric | Value |
|--------|-------|
| Total tickets | 7,646 |
| Clean tickets | 7,292 (95.4%) |
| Tickets with noise | 354 (4.6%) |

### ChatML Analysis (chatml.jsonl)

| Metric | Value |
|--------|-------|
| Total records | 3,634 |
| Clean records | 3,608 (99.3%) |
| Records with noise | 26 (0.7%) |

---

## Failure Categories

### Category 1: Email Headers (NOT in 12-category list)

**Affected**: 470 tickets  
**Status**: ❌ NOT FILTERED — No detector exists

| Pattern | Tickets | Example |
|---------|---------|---------|
| `From: ...` | 206 | `From: Ivanna Zita <ivanna41@gmail.com>` |
| `To: ...` | 234 | `To: Tech <tech@tseac.ie>` |
| `Date: ...` | 131 | `Date: Thu, Aug 3, 2023 at 3:05 PM` |
| `Received: ...` | 1 | `Received: from mail-wr1-f44.google.com` |

**Example Ticket 100039** (37.5% noise):
```
From: Ivanna Zita <ivanna41@gmail.com>
Date: Thu, Aug 3, 2023 at 3:05 PM
To: <zitaied@telus.net>

Virus-free. www.avg.com

Hi,

I have an issue with iShowU Studio...
```

**Note**: Subject lines are NOT stripped (provides context per user request).

---

### Category 2: 12-Category Noise Detected But Not Dropped

**Affected**: ~100 tickets  
**Status**: ⚠️ DETECTED — Config flags may be disabled or extraction incomplete

| Category | Tickets | Detector Status | Issue |
|----------|---------|-----------------|-------|
| crash_trace | 42 | ✅ Fires | Not dropped (cfg flag?) |
| paddle_order_fwd | 34 | ✅ Fires | Not dropped (cfg flag?) |
| zendesk_merge | 14 | ✅ Fires | Extraction incomplete |
| paddle_footer | 9 | ✅ Fires | Extraction incomplete |
| stripe_notif | 4 | ✅ Fires | Not dropped (cfg flag?) |
| paddle_forward | 3 | ✅ Fires | Extraction incomplete |
| conv_id | 1 | ✅ Fires | Extraction incomplete |

**Example Ticket 100735** (crash_trace):
```
Exception Trace:
  File "main.py", line 42
    ...
```

The `find_crash_trace()` detector fires but the ticket passes through.

---

### Category 3: Paddle Forward Metadata

**Affected**: ~50 tickets  
**Status**: ⚠️ PARTIALLY FILTERED — Extraction leaves metadata behind

The `conv_id` and `paddle_forward` categories extract the user's question but leave behind:

| Metadata Pattern | Example |
|------------------|---------|
| `Buyer email: ...` | `Buyer email: sezphoenix@gmail.com` |
| `Order number: ...` | `Order number: 840836` |
| `Product name: ...` | `Product name: iShowU Instant` |
| `Conversation ID: ...` | `Conversation ID: 341d669f-3c4d-11ee-81ae-...` |

**Example Ticket 100287** (40.2% noise):
```
Subject: Tech support for iShowU Instant Order #840836

Hi Support team,

We have received a support request from one of your buyers...

Buyer query:
Sarah Robbins
Yesterday 17:46

Hi thank you, upon reentering i still get this issue?
Thank you x

--
Buyer email: sezphoenix@gmail.com
Order number: 840836
Product name: iShowU Instant

--
John

Conversation ID: 341d669f-3c4d-11ee-81ae-c803453737a8
```

---

### Category 4: Stage 3 Noise Leakage

**Affected**: 26 chatml records (0.7%)  
**Status**: ⚠️ LEAKAGE — Noise passes through Stage 3

| Category | Records | Noise % |
|----------|---------|---------|
| stripe_notif | 4 | 63-69% |
| Paddle boilerplate | 22 | 20-40% |

---

## Proposed Changes

### Change 1: Add Email Header Stripping

**File**: `server/training/zendesk/strip_noise.py`

Add new detector function:
```python
def find_email_header_block(content: str) -> tuple[int, int, str] | None:
    """
    Strip email header blocks (From, To, Date, Received) at start of content.
    
    Matches consecutive header lines that appear at the beginning of
    forwarded emails or Zendesk ticket exports.
    """
    # Match header block at start of content
    # Pattern: One or more header lines (From/To/Date/Received/Subject/Cc/Bcc)
    # followed by blank line
    pattern = r"^(?:(?:From|To|Date|Received|Subject|Cc|Bcc)\s*:[^\n]*\n)+\n"
    m = re.match(pattern, content, re.MULTILINE)
    if m:
        return m.start(), m.end(), "email_headers"
    return None
```

Add to `DETECTORS` list:
```python
DETECTORS = [
    find_email_header_block,  # NEW - must be early to catch header blocks
    find_swb_alert,
    find_crash_trace,
    # ... rest of detectors
]
```

Add config option to `NoiseStripConfig`:
```python
@dataclass(frozen=True)
class NoiseStripConfig:
    # ... existing fields
    strip_email_headers: bool = True  # NEW
```

Add handling in `strip_noise()`:
```python
if category == "email_headers" and cfg.strip_email_headers:
    # Strip from match to end (headers are always noise)
    cur = cur[:match_start].rstrip()
    events.append(("noise", "email_headers"))
    continue
```

**Update config**: `config/zendesk_body_strip.yaml`
```yaml
noise:
  strip_email_headers: true
```

---

### Change 2: Verify and Enable 12-Category Config Flags

**File**: `config/zendesk_body_strip.yaml`

Verify these flags are set to `true`:
```yaml
noise:
  drop_crash_trace: true
  drop_paddle_order_fwd: true
  drop_stripe_notif: true
  drop_paddle_bot: true
  drop_canned_cancel: true
  drop_eol_boilerplate: true
  drop_swb_alert: true
  strip_paddle_forward: true
  strip_zendesk_merge: true
  strip_conv_id: true
  strip_paddle_footer: true
  strip_bing_translate: true
```

**Investigation needed**: If flags are already `true`, debug why tickets aren't being dropped.

---

### Change 3: Improve Paddle Forward Extraction

**File**: `server/training/zendesk/strip_noise.py`

Update `extract_paddle_forward_payload_v2()` to also strip:
- `Buyer email: ...`
- `Order number: ...`
- `Product name: ...`
- `Conversation ID: ...`

```python
def extract_paddle_forward_payload_v2(content: str) -> tuple[str | None, str]:
    # ... existing extraction logic ...
    
    if extracted:
        # NEW: Strip remaining Paddle metadata
        extracted = re.sub(
            r"\n*Buyer email:\s*\S+@\S+\s*\n*", "", extracted
        )
        extracted = re.sub(
            r"\n*Order number:\s*\d+\s*\n*", "", extracted
        )
        extracted = re.sub(
            r"\n*Product name:\s*[^\n]+\s*\n*", "", extracted
        )
        extracted = re.sub(
            r"\n*Conversation ID:\s*[0-9a-f-]+\s*[0-9a-f-]+\s*[0-9a-f]+\s*\n*",
            "", extracted
        )
        extracted = extracted.strip()
        
        return extracted, "EXTRACT_QUESTION"
```

Similarly update `extract_conv_id_payload_v2()`.

---

### Change 4: Add Paddle Metadata Detector (Fallback)

**File**: `server/training/zendesk/strip_noise.py`

Add detector for Paddle metadata that wasn't fully extracted:
```python
def find_paddle_metadata(content: str) -> tuple[int, int, str] | None:
    """
    Detect Paddle metadata blocks (Buyer email, Order number, Product name).
    Used as fallback when extraction doesn't remove all metadata.
    """
    patterns = [
        r"Buyer email:\s*\S+@\S+",
        r"Order number:\s*\d+",
        r"Product name:\s*[^\n]+",
    ]
    for pattern in patterns:
        m = re.search(pattern, content)
        if m:
            # Find the full metadata block
            block_start = max(0, m.start() - 50)
            block_end = min(len(content), m.end() + 200)
            block = content[block_start:block_end]
            
            # Check if this is part of a larger metadata block
            if "Buyer email:" in block or "Order number:" in block:
                return block_start, block_end, "paddle_metadata"
    
    return None
```

---

## Implementation Order

| Priority | Change | Effort | Impact |
|----------|--------|--------|--------|
| 1 | Add email header stripping | Low | 470 tickets fixed |
| 2 | Verify 12-category config flags | Low | ~100 tickets fixed |
| 3 | Improve Paddle extraction | Medium | ~50 tickets fixed |
| 4 | Add Paddle metadata fallback | Low | Safety net |

**Estimated total effort**: 2-3 hours  
**Expected improvement**: 4.6% → <1% noise in tickets.ndjson

---

## Testing Plan

### Unit Tests

1. **Email header stripping**:
   ```python
   def test_email_header_stripping():
       text = "From: foo@bar.com\nTo: baz@qux.com\nDate: Mon\n\nActual content"
       result, events = strip_noise(text, cfg)
       assert "From:" not in result
       assert "Actual content" in result
   ```

2. **Paddle metadata removal**:
   ```python
   def test_paddle_metadata_removal():
       text = "User question\n\nBuyer email: foo@bar.com\nOrder number: 12345"
       result, events = strip_noise(text, cfg)
       assert "Buyer email:" not in result
       assert "Order number:" not in result
   ```

### Integration Tests

1. Run `./2-zendesk-to-ndjson.zsh` on test data
2. Verify noise percentage < 1% in output
3. Check no false positives (legitimate content preserved)

### Regression Tests

1. Run existing test suite: `pytest training/tests/`
2. Verify no tests broken by new detectors

---

## Success Criteria

| Metric | Current | Target |
|--------|---------|--------|
| tickets.ndjson noise rate | 4.6% | < 1% |
| Email header tickets | 470 | 0 |
| 12-category detection failures | ~100 | 0 |
| Paddle metadata leakage | ~50 | < 10 |
| chatml.jsonl noise rate | 0.7% | < 0.2% |

---

## Related Documentation

- [detail_stage2_oc.md](../../../../docs/detail_stage2_oc.md) — Noise category reference
- [understand_stage_2_oc.md](../../../../docs/understand_stage_2_oc.md) — Stage 2 documentation
- [o4_noise_extraction_change_2.md](../o4_noise_extraction_change_2.md) — Original noise analysis
- [strip_noise.py](../../../../server/training/zendesk/strip_noise.py) — Implementation
- [zendesk_body_strip.yaml](../../../../config/zendesk_body_strip.yaml) — Configuration

---

## Appendix: Analysis Script

The analysis was performed using `server/analyze_noise_failures.py`. Run with:

```bash
cd server/
python3 analyze_noise_failures.py
```

The script checks:
1. The 12 documented noise categories
2. Email headers (From, To, Date, Received) — NOT Subject
3. Noise percentage > 20% of content
4. Noise that obscures Q&A content
5. False positives (legitimate content removed)
