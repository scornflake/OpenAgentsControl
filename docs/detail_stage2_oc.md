# Detail: Noise Category Filtering in Stage 2

This document provides an **in-depth analysis** of where each noise category is applied in the Stage 2 sequence diagram. It complements `understand_stage_2_oc.md` by focusing specifically on the noise detection and filtering pipeline.

**Source**: Analysis of `o4_noise_extraction_change_2.md` (703 noise occurrences from 3635 rows)

---

## Overview: Where Noise Filtering Fits

Noise category filtering happens **inside `apply_body_strip_to_record()`** during the body stripping phase. This occurs **after** diagnostic checking but **before** author validation and token limits.

```mermaid
flowchart TD
    A[Read ticket JSON] --> B{Spam check}
    B -->|Skip| C[Skip ticket]
    B -->|Pass| D[Project fields]
    D --> E{Diagnostic check<br/>ticket_has_diagnostic_or_crash_noise}
    E -->|Drop| C
    E -->|Pass| F[apply_body_strip_to_record]
    F --> G[strip_noise<br/>← CATEGORIES APPLIED HERE]
    G --> H[Other strip phases]
    H --> I{Author validation}
    I --> J{Token limits}
    J --> K[Write NDJSON line]
    
    style G fill:#fff3e0
```

---

## Noise Categories Reference

From `o4_noise_extraction_change_2.md`, the 12 categories and their actions:

| Category | Count | Action | Pattern Feasibility |
|----------|-------|--------|---------------------|
| **canned_cancel** | 238 | DROP | drop |
| **paddle_forward** | 143 | EXTRACT_QUESTION / DROP | drop/improved_v2 |
| **eol_boilerplate** | 117 | DROP | drop |
| **paddle_footer** | 55 | STRIP SUFFIX | handled_by_paddle_forward |
| **zendesk_merge** | 33 | EXTRACT_MERGED | improved/medium |
| **swb_alert** | 29 | DROP | drop |
| **conv_id** | 22 | EXTRACT_PAYLOAD_V2 | improved_v2 |
| **stripe_notif** | 22 | DROP | drop |
| **crash_trace** | 16 | DROP | drop |
| **paddle_bot** | 12 | DROP | drop |
| **paddle_order_fwd** | 12 | DROP | drop |
| **bing_translate** | 3 | STRIP SUFFIX | easy |

---

## Detailed Sequence Diagram: Noise Detection Flow

```mermaid
sequenceDiagram
    participant R as run_to_ndjson
    participant BD as body_strip.py
    participant SP as strip_pipeline.py
    participant NS as strip_noise.py
    participant CC as find_canned_cancel
    participant PF as find_paddle_forward
    participant EB as find_eol_boilerplate
    participant PFE as find_paddle_email_footer
    participant ZM as find_zendesk_merge
    participant SWB as find_swb_alert
    participant CI as find_conversation_id
    participant SN as find_stripe_notif
    participant CT as find_crash_trace
    participant PB as find_paddle_bot
    participant POF as find_paddle_order_fwd
    participant BT as find_bing_translate

    Note over R,BD: Step: apply_body_strip_to_record
    R->>BD: apply_body_strip_to_record(obj, cfg, ticket_id)
    
    Note over BD,SP: Step: strip_one_text_with_events
    BD->>SP: strip_pipeline_run_with_events(text, cfg, events)
    
    Note over SP,NS: Step: strip_noise (after diagnostics)
    SP->>NS: strip_noise(text, cfg.noise)
    
    rect rgb(255, 230, 230)
        Note over NS: DROP CATEGORIES (entire ticket excluded)
        
        Note over NS,CC: canned_cancel (238 occurrences)
        NS->>CC: find_canned_cancel(text)
        alt match found
            CC-->>NS: (start, end, "canned_cancel")
            NS->>NS: DROP if cfg.drop_canned_cancel
            Note right of NS: Keep prefix before match<br/>Return empty if just greeting
        end
        
        Note over NS,EB: eol_boilerplate (117 occurrences)
        NS->>EB: find_eol_boilerplate(text)
        alt match found
            EB-->>NS: (start, end, "eol_boilerplate")
            NS->>NS: DROP if cfg.drop_eol_boilerplate
        end
        
        Note over NS,SWB: swb_alert (29 occurrences)
        NS->>SWB: find_swb_alert(text)
        alt match found
            SWB-->>NS: (start, end, "swb_alert")
            NS->>NS: DROP if cfg.drop_swb_alert
        end
        
        Note over NS,SN: stripe_notif (22 occurrences)
        NS->>SN: find_stripe_notif(text)
        alt match found
            SN-->>NS: (start, end, "stripe_notif")
            NS->>NS: DROP if cfg.drop_stripe_notif
        end
        
        Note over NS,CT: crash_trace (16 occurrences)
        NS->>CT: find_crash_trace(text)
        alt match found
            CT-->>NS: (start, end, "crash_trace")
            NS->>NS: DROP if cfg.drop_crash_trace
        end
        
        Note over NS,PB: paddle_bot (12 occurrences)
        NS->>PB: find_paddle_bot(text)
        alt match found
            PB-->>NS: (start, end, "paddle_bot")
            NS->>NS: DROP entire message (always noise)
        end
        
        Note over NS,POF: paddle_order_fwd (12 occurrences)
        NS->>POF: find_paddle_order_fwd(text)
        alt match found
            POF-->>NS: (start, end, "paddle_order_fwd")
            NS->>NS: DROP if cfg.drop_paddle_order_fwd
        end
    end
    
    rect rgb(255, 245, 230)
        Note over NS: EXTRACT CATEGORIES (keep useful content)
        
        Note over NS,PF: paddle_forward (143 occurrences)
        NS->>PF: find_paddle_forward(text)
        alt match found
            PF-->>NS: (start, end, "paddle_forward")
            NS->>NS: extract_paddle_forward_payload_v2(text)
            alt extraction successful
                NS-->>SP: Extracted question/content
            else extraction failed
                NS-->>SP: DROP or keep prefix
            end
        end
        
        Note over NS,ZM: zendesk_merge (33 occurrences)
        NS->>ZM: find_zendesk_merge(text)
        alt match found
            ZM-->>NS: (start, end, "zendesk_merge")
            NS->>NS: extract_zendesk_merge_payload(text)
            alt merged content found
                NS-->>SP: Extracted merged content
            end
        end
        
        Note over NS,CI: conv_id (22 occurrences)
        NS->>CI: find_conversation_id(text)
        alt match found
            CI-->>NS: (start, end, "conv_id")
            NS->>NS: extract_conv_id_payload_v2(text)
            alt payload extracted
                NS-->>SP: Extracted conversation payload
            end
        end
    end
    
    rect rgb(230, 255, 230)
        Note over NS: STRIP SUFFIX CATEGORIES (remove from match to EOF)
        
        Note over NS,PFE: paddle_footer (55 occurrences)
        NS->>PFE: find_paddle_email_footer(text)
        alt match found
            PFE-->>NS: (start, end, "paddle_footer")
            NS->>NS: Strip from match to end
            Note right of NS: cur = cur[:match_start]
        end
        
        Note over NS,BT: bing_translate (3 occurrences)
        NS->>BT: find_bing_translate(text)
        alt match found
            BT-->>NS: (start, end, "bing_translate")
            NS->>NS: Strip from match to end
            Note right of NS: cur = cur[:match_start]
        end
    end
    
    NS-->>SP: (stripped_text, events)
    SP-->>BD: (stripped_text, events)
    BD-->>R: void (mutated obj)
```

---

## Category Details: Where Each is Applied

### 1. canned_cancel (238 occurrences) — DROP

**Detector**: `find_canned_cancel()` in `strip_noise.py:66-70`

```python
def find_canned_cancel(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"I can confirm the subscription is cancelled", content)
    if m:
        return m.start(), m.end(), "canned_cancel"
    return None
```

**Action** (lines 396-403):
- If `cfg.drop_canned_cancel` is enabled:
  - Keep content **before** the match (prefix)
  - If prefix is just a greeting ("Hi", "Hello", etc.), return empty string
  - Otherwise return the prefix

**Example**: "Hi. I can confirm the subscription is cancelled" → "" (greeting-only prefix)

---

### 2. paddle_forward (143 occurrences) — EXTRACT_QUESTION / DROP

**Detector**: `find_paddle_forward()` in `strip_noise.py:49-56`

```python
def find_paddle_forward(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Paddle acts as a reseller", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    m = re.search(r"Paddle\.com abides by", content)
    if m:
        return m.start(), m.end(), "paddle_forward"
    return None
```

**Action** (lines 436-448):
- Calls `extract_paddle_forward_payload_v2()` for improved extraction
- Returns one of:
  - `EXTRACT_QUESTION`: User's actual question extracted
  - `EXTRACT_FORWARDED`: Forwarded content extracted
  - `DROP_PADDLE_BOT`: Paddle Bot conversation, drop entirely
  - `DROP_FALLBACK`: Extraction failed, keep prefix or drop

---

### 3. eol_boilerplate (117 occurrences) — DROP

**Detector**: `find_eol_boilerplate()` in `strip_noise.py:73-77`

```python
def find_eol_boilerplate(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"end-of-lifed early 2018", content)
    if m:
        return m.start(), m.end(), "eol_boilerplate"
    return None
```

**Action** (lines 404-407):
- If `cfg.drop_eol_boilerplate` is enabled:
  - Keep content **before** the match
  - Drop the boilerplate and everything after

---

### 4. paddle_footer (55 occurrences) — STRIP SUFFIX

**Detector**: `find_paddle_email_footer()` in `strip_noise.py:108-112`

```python
def find_paddle_email_footer(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"This email is a service from Paddle\.", content)
    if m:
        return m.start(), m.end(), "paddle_footer"
    return None
```

**Action** (lines 457-461):
- If `cfg.strip_paddle_footer` is enabled:
  - Strip from match position to end of text
  - `cur = cur[:match_start].rstrip()`

---

### 5. zendesk_merge (33 occurrences) — EXTRACT_MERGED

**Detector**: `find_zendesk_merge()` in `strip_noise.py:80-84`

```python
def find_zendesk_merge(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"was closed and merged into this request", content)
    if m:
        return m.start(), m.end(), "zendesk_merge"
    return None
```

**Action** (lines 450-454):
- If `cfg.strip_zendesk_merge` is enabled:
  - Calls `extract_zendesk_merge_payload()`
  - Extracts content after "Last comment in request #XXXX:"
  - Returns the merged content

---

### 6. swb_alert (29 occurrences) — DROP

**Detector**: `find_swb_alert()` in `strip_noise.py:21-39`

```python
def find_swb_alert(content: str) -> tuple[int, int, str] | None:
    # Multiple patterns for SWB Alert system dump
    m = re.search(r"Machine Info\n=+\nSoftware:\n\n\s*System Software Overview:", content)
    if m:
        return m.start(), m.end(), "swb_alert"
    # ... additional variants
    return None
```

**Action** (lines 408-411):
- If `cfg.drop_swb_alert` is enabled:
  - Keep content **before** the match
  - Drop the SWB alert and everything after

---

### 7. conv_id (22 occurrences) — EXTRACT_PAYLOAD_V2

**Detector**: `find_conversation_id()` in `strip_noise.py:101-105`

```python
def find_conversation_id(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Conversation ID: [0-9a-f-]+ [0-9a-f-]+ 898c321", content)
    if m:
        return m.start(), m.end(), "conv_id"
    return None
```

**Action** (lines 430-434):
- If `cfg.strip_conv_id` is enabled:
  - Calls `extract_conv_id_payload_v2()`
  - Extracts content after "Buyer query:" up to Conversation ID line
  - Returns the extracted payload

---

### 8. stripe_notif (22 occurrences) — DROP

**Detector**: `find_stripe_notif()` in `strip_noise.py:115-122`

```python
def find_stripe_notif(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"weren't able to charge the credit card", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    m = re.search(r"payment to shinywhitebox ltd was unsuccessful", content)
    if m:
        return m.start(), m.end(), "stripe_notif"
    return None
```

**Action** (lines 412-415):
- If `cfg.drop_stripe_notif` is enabled:
  - Keep content **before** the match
  - Drop the notification and everything after

---

### 9. crash_trace (16 occurrences) — DROP

**Detector**: `find_crash_trace()` in `strip_noise.py:42-46`

```python
def find_crash_trace(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Exception (?:Trace|Body):\n", content)
    if m:
        return m.start(), m.end(), "crash_trace"
    return None
```

**Action** (lines 416-419):
- If `cfg.drop_crash_trace` is enabled:
  - Keep content **before** the match
  - Drop the crash trace and everything after

---

### 10. paddle_bot (12 occurrences) — DROP

**Detector**: `find_paddle_bot()` in `strip_noise.py:59-63`

```python
def find_paddle_bot(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Paddle Bot:", content)
    if m and "Buyer:" in content:
        return m.start(), m.end(), "paddle_bot"
    return None
```

**Action** (lines 420-423):
- If `cfg.drop_paddle_bot` is enabled:
  - Return empty string (entire message is noise)

---

### 11. paddle_order_fwd (12 occurrences) — DROP

**Detector**: `find_paddle_order_fwd()` in `strip_noise.py:94-98`

```python
def find_paddle_order_fwd(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"Your Paddle Order", content)
    if m and "License Key" in content:
        return m.start(), m.end(), "paddle_order_fwd"
    return None
```

**Action** (lines 424-427):
- If `cfg.drop_paddle_order_fwd` is enabled:
  - Keep content **before** the match
  - Drop the order forward and everything after

---

### 12. bing_translate (3 occurrences) — STRIP SUFFIX

**Detector**: `find_bing_translate()` in `strip_noise.py:87-91`

```python
def find_bing_translate(content: str) -> tuple[int, int, str] | None:
    m = re.search(r"TRANSLATE with", content)
    if m:
        return m.start(), m.end(), "bing_translate"
    return None
```

**Action** (lines 463-467):
- If `cfg.strip_bing_translate` is enabled:
  - Strip from match position to end of text
  - `cur = cur[:match_start].rstrip()`

---

## Action Types Summary

### Type 1: DROP (7 categories)

These categories cause the **entire ticket** to be excluded from training data:

| Category | Condition | Behavior |
|----------|-----------|----------|
| canned_cancel | `cfg.drop_canned_cancel` | Keep prefix (empty if just greeting) |
| eol_boilerplate | `cfg.drop_eol_boilerplate` | Keep prefix |
| swb_alert | `cfg.drop_swb_alert` | Keep prefix |
| stripe_notif | `cfg.drop_stripe_notif` | Keep prefix |
| crash_trace | `cfg.drop_crash_trace` | Keep prefix |
| paddle_bot | `cfg.drop_paddle_bot` | Return empty string |
| paddle_order_fwd | `cfg.drop_paddle_order_fwd` | Keep prefix |

### Type 2: EXTRACT (3 categories)

These categories extract useful content and discard the noise:

| Category | Condition | Extracted Content |
|----------|-----------|-------------------|
| paddle_forward | `cfg.strip_paddle_forward` | User question or forwarded content |
| zendesk_merge | `cfg.strip_zendesk_merge` | Merged ticket content |
| conv_id | `cfg.strip_conv_id` | Conversation payload after "Buyer query:" |

### Type 3: STRIP SUFFIX (2 categories)

These categories remove noise from the match position to end of text:

| Category | Condition | Behavior |
|----------|-----------|----------|
| paddle_footer | `cfg.strip_paddle_footer` | Remove "This email is a service from Paddle..." |
| bing_translate | `cfg.strip_bing_translate` | Remove "TRANSLATE with..." widget |

---

## Configuration: NoiseStripConfig

All noise categories are controlled by `NoiseStripConfig` in `strip_config.py`:

```python
@dataclass(frozen=True)
class NoiseStripConfig:
    enabled: bool
    drop_canned_cancel: bool
    drop_eol_boilerplate: bool
    drop_swb_alert: bool
    drop_stripe_notif: bool
    drop_crash_trace: bool
    drop_paddle_bot: bool
    drop_paddle_order_fwd: bool
    strip_paddle_forward: bool
    strip_zendesk_merge: bool
    strip_conv_id: bool
    strip_paddle_footer: bool
    strip_bing_translate: bool
```

**Configuration file**: `config/zendesk_body_strip.yaml` under the `noise:` section.

---

## Detector Execution Order

The detectors run in this order (from `DETECTORS` list in `strip_noise.py:125-138`):

1. `find_swb_alert`
2. `find_crash_trace`
3. `find_paddle_bot`
4. `find_paddle_forward`
5. `find_canned_cancel`
6. `find_eol_boilerplate`
7. `find_zendesk_merge`
8. `find_bing_translate`
9. `find_paddle_order_fwd`
10. `find_conversation_id`
11. `find_paddle_email_footer`
12. `find_stripe_notif`

**Important**: The first matching detector wins for that category. Multiple categories can match the same text, but each category is processed independently.

---

## Integration with Main Sequence

This detailed noise detection flow integrates into the main Stage 2 sequence at this point:

```mermaid
sequenceDiagram
    participant R as run_to_ndjson
    participant SP as spam.py
    participant FC as fields_config.py
    participant BD as body_strip.py
    participant NS as strip_noise.py
    participant AU as authors_config.py
    participant TK as ticket_field_tokens.py
    participant OUT as tickets.ndjson

    R->>SP: skip_reason_for_stored_export
    R->>FC: project_record
    R->>BD: ticket_has_diagnostic_or_crash_noise
    Note over BD: Diagnostic check (before noise)
    
    R->>BD: apply_body_strip_to_record
    Note over BD,NS: ← NOISE CATEGORIES APPLIED HERE
    BD->>NS: strip_noise (12 detectors run)
    
    R->>AU: validate_agent_comment_authors
    R->>TK: skip_reason_oversized_fields
    R->>OUT: write NDJSON line
```

---

## Related Documentation

- [understand_stage_2_oc.md](understand_stage_2_oc.md) — Main Stage 2 documentation
- [o4_noise_extraction_change_2.md](plans/noise/in depth/o4_noise_extraction_change_2.md) — Noise analysis source data
- [strip_noise.py](../server/training/zendesk/strip_noise.py) — Noise detection implementation
- [strip_config.py](../server/training/zendesk/strip_config.py) — Configuration dataclasses
