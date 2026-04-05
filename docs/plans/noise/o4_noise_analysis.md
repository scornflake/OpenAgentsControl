# Noise Analysis: openai-4o/chatml.jsonl

## Summary

Scanned 3635 rows for large text blocks that don't contribute to conversation quality.

| Category | Count | Notes |
|---|---|---|
| Paddle Reseller Emails | 99 | Forwarded buyer inquiries with boilerplate |
| SWB Alert + Machine Info | 29 | System report dumps from apps |
| Crash Exception Traces | 15 | User-pasted crash dialogs |
| Paddle Bot Conversations | 12 | Reseller chatbot transcripts |

Total noise instances: **~155** (some rows have multiple categories)

---

## Category 1: Paddle Reseller Email Forwards

**Count: 99 rows** (27% of dataset)

### Pattern
```
Subject: Request regarding order NNNNNNN

Hi [Name],

Thank you for your inquiry.

Paddle acts as a reseller of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.

[Customer info, order number, product name]

---
[Paddle Bot:] ...
[Buyer:] ...
[Paddle Bot:] ...
...
```

### Why Noise
- Contains Paddle's boilerplate forwarding text
- Includes full chatbot transcripts (Paddle Bot: ...)
- Customer email/order info already in ticket metadata
- Adds no value to model training

### Example Row
Row 53: A buyer inquiry forwarded through Paddle's system with full email chain

---

## Category 2: SWB Alert with Machine Info

**Count: 29 rows**

### Pattern
```
Subject: Support for iShowU Studio [SWB Alert]

iShowU Studio
====================================
App version: 2.3.12
Build num: 1484

Error
====================================
"Cannot Open" - The operation couldn't be completed...

Machine Info
====================================
Software:
System Software Overview:
System Version: macOS 14.5 (23F79)
Kernel Version: Darwin 23.5.0
...
```

### Why Noise
- Machine Info section is a system dump, not user text
- App version/build already in ticket metadata
- Error message is sometimes useful, but Machine Info block is pure noise
- Often combined with crash traces

### Example Row
Row 146, 519, 768 - App error reports with full system profile dumps

---

## Category 3: Crash Exception Traces

**Count: 15 rows**

### Pattern
```
Subject: iShowU HD Classic unable to record

Application: iShowU HD Classic
Version:1888

iShowU HD was unable to capture. Unable to start capture. - *** Can't add a nil AVCaptureInput

Exception Trace:
0   CoreFoundation                      0x93970a14 __raiseError + 453
1   libobjc.A.dylib                     0xa6d6ac23 objc_exception_throw + 273
2   AVFoundation                        0x9004ce34 ...
...
```

### Why Noise
- Full stack traces from crash dialogs
- Memory addresses and hex values meaningless for training
- Template identical across rows (only addresses differ)
- Users paste full crash dialog verbatim

### Example Rows
Rows: 50, 1393, 1424, 1438, 1483, 1484, 1556, 1775, 2196, 2455, 2459, 2468, 2488, 2589, 3490

---

## Category 4: Paddle Bot Conversations

**Count: 12 rows** (subset of Category 1)

### Pattern
Same as Category 1 but includes full transcript:
```
Paddle Bot: Hi, I'm Kino, your virtual assistant...
Paddle Bot: [Button]Why do I have a charge from Paddle?...
Paddle Bot: Have a different question? Just ask.
Buyer: I'd like a refund
Paddle Bot: Let me take a look at that.
...
```

### Why Noise
- Reseller chatbot interaction not part of support conversation
- Adds no training value
- Includes internal Paddle flow controls (`[Button]`, `[Custom]payload=`)

---

## Cross-Check List

### Rows to manually verify:

**Crash Exception Traces:**
- [ ] Row 50 - iShowU HD Classic crash
- [ ] Row 1393 - iShowU HD Pro crash
- [ ] Row 1424 - display ID metadata dump
- [ ] Row 1438 - nil AVCaptureInput
- [ ] Row 1483, 1484, 1556, 1775, 2459, 2468, 2589, 3490 - similar crash traces

**SWB Alert Machine Info:**
- [ ] Row 146 - iShowU Studio error
- [ ] Row 519 - cannot open media
- [ ] Row 768 - iShowU Studio 2.3.16
- [ ] Row 908, 1039, 1067, 1105, 1132, 1180, 1201, 1268, 1327, 1384, 1421, 1469, 1532, 1569, 1593, 1621, 1718, 1763, 1780, 1827, 1870, 1891, 1950, 1978, 2029, 2071, 2091, 2107, 2124, 2156, 2167

**Paddle Reseller Emails:**
- [ ] Row 53, 126, 427, 2263, 2641, 2649 (and ~93 more)
- Pattern: `Paddle acts as a reseller`

---

## Recommendations for Measurement Script

The `analyze_sft_noise.py` should detect:

1. **Pattern: `Exception Trace:`** in user content → crash dump
2. **Pattern: `Machine Info` + `System Software Overview`** → system report
3. **Pattern: `Paddle acts as a reseller`** → reseller email
4. **Pattern: `Paddle Bot:`** → chatbot transcript
5. **Duplicate detection**: Long agent replies (>500 chars) with same first-50-chars template

---

## Existing Stripping

`strip_diagnostics.py` already handles:
- SWB support bundles (`APP AND LICENSING DETAILS`, etc.)
- Crash subject lines
- macOS crash pastes

**Not yet covered:**
- Paddle reseller emails (Category 1, 4)
- SWB Alert Machine Info blocks (Category 2) - these come from within-app alerts, not support bundles
- Crash Exception Traces (Category 3) - only caught if in quoted format or via legacy process detection