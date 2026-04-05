# Noise Extraction Details: Pre / Match / Post (CHANGE_1)

**Generated**: from `chatml.jsonl` (3635 rows)
**Total noise occurrences found**: 703

**Change_1 actions:**
- DROP: 446
- EXTRACT_QUESTION: 100
- SKIP handled_by_paddle_forward: 55
- FALLBACK: 44
- EXTRACT_MERGED: 33
- EXTRACT_PAYLOAD: 22
- EXTRACT: 3

For each occurrence, we show the **full** content:
- **Pre**: content before the noise match
- **Match**: the noise pattern itself
- **Post**: content after the noise match
- **Useful in**: where the actual question/answer lives (`pre`, `post`, `both`, `neither`, `drop`, `payload`, `user_question`, `merged_content`)
- **Pattern feasible**: whether simple regex can strip this (`easy`, `medium`, `hard`, `drop`, `improved`)
- **Action**: what change_1 will do with this record

---

## Summary: Pattern Feasibility by Category

| Category | Count | Useful in PRE | Useful in POST | Useful in BOTH | Useful in NEITHER | DROP | Payload | Pattern feasible |
|----------|-------|---------------|----------------|----------------|-------------------|------|---------|------------------|
| canned_cancel | 238 | 0 | 0 | 0 | 0 | 238 | 0 | drop |
| paddle_forward | 143 | 0 | 43 | 0 | 0 | 0 | 100 | improved/medium |
| eol_boilerplate | 117 | 0 | 0 | 0 | 0 | 117 | 0 | drop |
| paddle_footer | 55 | 55 | 0 | 0 | 0 | 0 | 0 | handled_by_paddle_forward |
| zendesk_merge | 34 | 0 | 1 | 0 | 0 | 0 | 33 | improved/medium |
| swb_alert | 29 | 0 | 0 | 0 | 0 | 29 | 0 | drop |
| conv_id | 22 | 0 | 0 | 0 | 0 | 0 | 22 | improved |
| stripe_notif | 22 | 0 | 0 | 0 | 0 | 22 | 0 | drop |
| crash_trace | 16 | 0 | 0 | 0 | 0 | 16 | 0 | drop |
| paddle_bot | 12 | 0 | 0 | 0 | 0 | 12 | 0 | drop |
| paddle_order_fwd | 12 | 0 | 0 | 0 | 0 | 12 | 0 | drop |
| bing_translate | 3 | 3 | 0 | 0 | 0 | 0 | 0 | easy |

---


## bing_translate

### Ticket 108227 (line 630, user)

**Useful in**: pre | **Pattern feasible**: easy | **Action**: EXTRACT

**Pre**:
```
Subject: iShowU Studio 2 Crashing on Record

Hi I bought IShow Studio 2 on Bundlehunt now no longer works, the recording does not start the countdown is 3-2 then missing 1 and does not start, what problem? help are on M 2


```

**Match**:
```
TRANSLATE with ![]() x

English

Arabic Hebrew Polish
Bulgarian Hindi Portuguese
Catalan Hmong Daw Romanian
Chinese Simplified Hungarian Russian
Chinese Traditional Indonesian Slovak
Czech Italian Slovenian
Danish Japanese Spanish
Dutch Klingon Swedish
English Korean Thai
Estonian Latvian Turkish
Finnish Lithuanian Ukrainian
French Malay Urdu
German Maltese Vietnamese
Greek Norwegian Welsh
Haitian Creole Persian

 ![]()

  ![]() ![]() ![]()

TRANSLATE with ![]()

 COPY THE URL BELOW

  ![]()

  ![]() Back

EMBED THE SNIPPET BELOW IN YOUR SITE ![]()

Enable collaborative features and customize widget: Bing Webmaster Portal

Back
```

**Post**:
```
(empty)
```

---

### Ticket 108418 (line 759, user)

**Useful in**: pre | **Pattern feasible**: easy | **Action**: EXTRACT

**Pre**:
```
Subject: Problem with ishow studio 2

Hi, I did the new update and it doesn't work again


```

**Match**:
```
TRANSLATE with ![]() x

English

Arabic Hebrew Polish
Bulgarian Hindi Portuguese
Catalan Hmong Daw Romanian
Chinese Simplified Hungarian Russian
Chinese Traditional Indonesian Slovak
Czech Italian Slovenian
Danish Japanese Spanish
Dutch Klingon Swedish
English Korean Thai
Estonian Latvian Turkish
Finnish Lithuanian Ukrainian
French Malay Urdu
German Maltese Vietnamese
Greek Norwegian Welsh
Haitian Creole Persian

 ![]()

  ![]() ![]() ![]()

TRANSLATE with ![]()

 COPY THE URL BELOW

  ![]()

  ![]() Back

EMBED THE SNIPPET BELOW IN YOUR SITE ![]()

Enable collaborative features and customize widget: Bing Webmaster Portal

Back
```

**Post**:
```
(empty)
```

---

### Ticket 108492 (line 810, user)

**Useful in**: pre | **Pattern feasible**: easy | **Action**: EXTRACT

**Pre**:
```
Subject: Studio2 crashing on launch (don't know why)

Hello Neil no the problem is the same nothing has changed


```

**Match**:
```
TRANSLATE with ![]() x

English

Arabic Hebrew Polish
Bulgarian Hindi Portuguese
Catalan Hmong Daw Romanian
Chinese Simplified Hungarian Russian
Chinese Traditional Indonesian Slovak
Czech Italian Slovenian
Danish Japanese Spanish
Dutch Klingon Swedish
English Korean Thai
Estonian Latvian Turkish
Finnish Lithuanian Ukrainian
French Malay Urdu
German Maltese Vietnamese
Greek Norwegian Welsh
Haitian Creole Persian

 ![]()

  ![]() ![]() ![]()

TRANSLATE with ![]()

 COPY THE URL BELOW

  ![]()

  ![]() Back

EMBED THE SNIPPET BELOW IN YOUR SITE ![]()

Enable collaborative features and customize widget: Bing Webmaster Portal

Back
```

**Post**:
```
(empty)
```

---


## canned_cancel

### Ticket 100065 (line 4, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100072 (line 5, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100078 (line 6, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100144 (line 10, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100146 (line 11, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100147 (line 12, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100160 (line 15, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100171 (line 17, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100172 (line 18, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100193 (line 20, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100227 (line 24, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100233 (line 25, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100239 (line 26, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100286 (line 28, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100322 (line 31, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100498 (line 33, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100545 (line 37, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100550 (line 38, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100648 (line 44, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100668 (line 46, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100762 (line 52, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100795 (line 55, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100796 (line 56, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100874 (line 58, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100924 (line 61, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 100949 (line 62, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 104906 (line 63, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 104907 (line 64, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 104926 (line 65, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 104950 (line 69, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 104974 (line 71, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105072 (line 75, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105087 (line 77, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105140 (line 81, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105304 (line 91, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105306 (line 93, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105321 (line 94, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105357 (line 95, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105375 (line 97, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105377 (line 99, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105391 (line 100, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105392 (line 101, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105420 (line 104, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105434 (line 105, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105488 (line 115, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105527 (line 119, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105546 (line 121, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105547 (line 122, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105602 (line 130, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105620 (line 133, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105621 (line 134, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105673 (line 139, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105769 (line 149, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105771 (line 150, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105799 (line 154, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105800 (line 155, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105802 (line 156, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105850 (line 164, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105862 (line 165, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105874 (line 169, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 105998 (line 179, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106001 (line 180, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106039 (line 182, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106084 (line 184, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106242 (line 194, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106274 (line 198, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106355 (line 204, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106370 (line 206, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106399 (line 210, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106451 (line 215, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106553 (line 226, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106609 (line 231, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106638 (line 234, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106640 (line 236, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106663 (line 239, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106674 (line 244, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106686 (line 250, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106708 (line 256, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106709 (line 257, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106869 (line 270, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 106871 (line 271, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107028 (line 284, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107032 (line 286, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107095 (line 292, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107103 (line 296, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107104 (line 297, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107455 (line 310, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107730 (line 348, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107756 (line 368, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107764 (line 373, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107776 (line 378, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107782 (line 381, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107787 (line 383, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107791 (line 384, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107798 (line 388, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107800 (line 389, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107801 (line 390, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107802 (line 391, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107806 (line 392, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107822 (line 400, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107826 (line 403, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107830 (line 404, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107834 (line 405, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107841 (line 409, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107846 (line 413, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107855 (line 418, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107860 (line 420, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107866 (line 424, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107868 (line 425, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107870 (line 427, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107875 (line 430, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107887 (line 438, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107891 (line 442, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107902 (line 445, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107915 (line 455, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107929 (line 464, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107935 (line 467, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107938 (line 468, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107957 (line 480, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 107997 (line 503, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108003 (line 508, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108006 (line 509, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108018 (line 518, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108025 (line 521, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108028 (line 523, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108030 (line 525, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108033 (line 527, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108035 (line 529, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108049 (line 536, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108053 (line 538, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108069 (line 546, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108092 (line 556, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108097 (line 560, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108098 (line 561, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108099 (line 562, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108105 (line 566, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108111 (line 570, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108112 (line 571, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108141 (line 583, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108148 (line 587, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108167 (line 597, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108178 (line 602, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108194 (line 610, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108200 (line 612, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108205 (line 616, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108207 (line 618, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108212 (line 620, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108214 (line 621, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108217 (line 623, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108224 (line 628, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108238 (line 638, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108242 (line 639, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108276 (line 657, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108278 (line 658, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108355 (line 725, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108364 (line 731, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108375 (line 737, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108376 (line 738, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108414 (line 756, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108416 (line 757, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108433 (line 770, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108438 (line 772, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108442 (line 776, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108448 (line 779, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108462 (line 789, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108470 (line 795, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108486 (line 806, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108487 (line 807, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108521 (line 827, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108530 (line 832, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108533 (line 835, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108537 (line 837, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108545 (line 841, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108546 (line 842, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108553 (line 846, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108560 (line 849, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108591 (line 866, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108631 (line 882, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108633 (line 884, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108634 (line 885, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108635 (line 886, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108659 (line 903, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108663 (line 905, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108767 (line 950, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108768 (line 951, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108774 (line 954, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108798 (line 967, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108811 (line 977, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108816 (line 980, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108825 (line 986, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108826 (line 987, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108876 (line 1014, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108900 (line 1025, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108921 (line 1033, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108932 (line 1039, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108940 (line 1043, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108947 (line 1047, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108954 (line 1052, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108961 (line 1055, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108980 (line 1066, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108982 (line 1068, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108986 (line 1071, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 108991 (line 1074, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109009 (line 1086, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109026 (line 1091, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109032 (line 1096, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109033 (line 1097, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109111 (line 1131, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109123 (line 1133, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109130 (line 1137, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109136 (line 1141, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109173 (line 1163, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109184 (line 1172, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109190 (line 1178, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109194 (line 1182, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109205 (line 1189, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109214 (line 1194, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109218 (line 1197, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109224 (line 1201, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109252 (line 1220, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109254 (line 1222, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109285 (line 1242, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109287 (line 1243, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109288 (line 1244, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109289 (line 1245, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109350 (line 1265, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109364 (line 1270, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109398 (line 1274, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109470 (line 1282, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109472 (line 1283, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109473 (line 1284, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109505 (line 1291, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109524 (line 1296, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109563 (line 1321, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109572 (line 1325, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109693 (line 1339, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109714 (line 1348, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---

### Ticket 109717 (line 1349, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Canned cancellation confirmation - no training value

---


## conv_id

### Ticket 100287 (line 29, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Tech support for iShowU Instant Order #840836

Hi Support team,


We have received a support request from one of your buyers, please can you assist them with query described below


Buyer query:
 Sarah Robbins
Yesterday 17:46


Hi thank you, upon reentering i still get this issue?
Thank you x




--
Buyer email: sezphoenix@gmail.com
Order number: 840836 
Product name:iShowU Instant


--

John
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech support for iShowU Instant Order #840836

Hi Support team,


We have received a support request from one of your buyers, please can you assist them with query described below


Buyer query:
 Sarah Robbins
Yesterday 17:46


Hi thank you, upon reentering i still get this issue?
Thank you x




--
Buyer email: sezphoenix@gmail.com
Order number: 840836 
Product name:iShowU Instant


--

John








Conversation ID: 341d669f-3c4d-11ee-81ae-c803453737a8 341d669f-3c4d-11ee-81ae-c803453737a8 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 105471 (line 110, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Michelle
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech issue iShowU Instant Order #53437918

Hi Support team,


We have received a support request from one of your buyers, please can you assist them with query described below


Buyer query:
 Hi, I purchased this software to use on my macbook... when I updated it today, it just quits and I can no longer use. Is there a way to fix this or may I receive a refund if there is no fix?
Thanks




Buyer email: butterflyfromvenus@gmail.com
Order number: 53437918
Product name: iShowU Instant


Kind regards, 


Michelle
 







Conversation ID: f74b5ed7-69bd-11ee-928a-492bf7a7dc1b f74b5ed7-69bd-11ee-928a-492bf7a7dc1b 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 106637 (line 233, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
John
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Re: Su pedido de iShowU Instant Advanced Features Order #55915240

Hi Support team,


We have received a refund request from one of your buyers, please can you assist them with their query. 


Buyer refund request:
 dr_t_romero@yahoo.es
Wednesday 20:19


I thank you for giving me a solution and not overdoing it with a VIRTUAL CHAT, but rather giving me a refund, since I CANNOT access the purchase I made
Thank you
--


Buyer email: dr_t_romero@yahoo.es
Order number: 55915240


--Kind regards,

John







Conversation ID: 24cbaa08-9b87-11ee-872e-4f5413589704 24cbaa08-9b87-11ee-872e-4f5413589704 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 107687 (line 328, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
**Jliburd**Yesterday 04:25



Hi,

Sorry for the delay with this. My Mac OS is 11.7.8 (Big Sur).

I retrieved my license key (`F20F580D-DC10FA00-27D8BB04-F51CDEF4-E337F29D)`but it still did not work

Thanks for your assistance.

Jo-Anne



**Jliburd** Feb 14 03:31



Thank you. However, when I enter my license key (F20F580D-DC10FA00-27D8BB04-F51CDEF4-E337F29D), I just get a message "unspecified error".

Jo-Anne



**Jliburd** Feb 11 09:40



Hello,

I purchased iShowU Studio several years ago. I just tried to open it and it is prompting me for the license key to activate the app. This happened to me a couple of years ago and you were able to reset the key (see email chain below). Would you be able to do so again? Thank you very much.

**Order Number/ Invoice:** #726126
**Transaction:** 9K877337HS0140256

Buyer email: jliburd@hotmail.com

Order #726126

Product name: iShowU Studio



--

Jia

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Technical Concern for iShowU Studio - Order #726126

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:


**Jliburd**Yesterday 04:25



Hi,

Sorry for the delay with this. My Mac OS is 11.7.8 (Big Sur).

I retrieved my license key (`F20F580D-DC10FA00-27D8BB04-F51CDEF4-E337F29D)`but it still did not work

Thanks for your assistance.

Jo-Anne



**Jliburd** Feb 14 03:31



Thank you. However, when I enter my license key (F20F580D-DC10FA00-27D8BB04-F51CDEF4-E337F29D), I just get a message "unspecified error".

Jo-Anne



**Jliburd** Feb 11 09:40



Hello,

I purchased iShowU Studio several years ago. I just tried to open it and it is prompting me for the license key to activate the app. This happened to me a couple of years ago and you were able to reset the key (see email chain below). Would you be able to do so again? Thank you very much.

**Order Number/ Invoice:** #726126
**Transaction:** 9K877337HS0140256

Buyer email: jliburd@hotmail.com

Order #726126

Product name: iShowU Studio



--

Jia

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 17e74446-d279-11ee-bf10-31afccc0480e 17e74446-d279-11ee-bf10-31afccc0480e 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 107801 (line 390, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request for Order number: 59910836

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:

I didn't use the app and I didn't know it was paid I deleted the application, but I want a refund Please give me a refund.



Buyer email: dodohg12@naver.com



Product name: SWB Audio App



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request for Order number: 59910836

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:

I didn't use the app and I didn't know it was paid I deleted the application, but I want a refund Please give me a refund.



Buyer email: dodohg12@naver.com



Product name: SWB Audio App



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 37b9943e-f57d-11ee-b807-f3c06e457ac9 37b9943e-f57d-11ee-b807-f3c06e457ac9 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 107823 (line 401, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Tech issue Instant + Advanced Features Order #60651212

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:

User: hello, i've just buy the "Advanced Features" but it doesn't work in the application, it's locked




Buyer email: yo@macguff.fr

Order #60651212

Product name: Instant + Advanced Features








 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech issue Instant + Advanced Features Order #60651212

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:

User: hello, i've just buy the "Advanced Features" but it doesn't work in the application, it's locked




Buyer email: yo@macguff.fr

Order #60651212

Product name: Instant + Advanced Features








 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: aead5dd4-fbe8-11ee-86d2-575ada2d05de aead5dd4-fbe8-11ee-86d2-575ada2d05de 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 107840 (line 408, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Tech Support Needed for iShowU Instant Advanced Order 60933667

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Buyer email: omerfg@gmail.com

Order number: 60933667

Product name: iShowU Instant Advanced



--

Nathan

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech Support Needed for iShowU Instant Advanced Order 60933667

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Buyer email: omerfg@gmail.com

Order number: 60933667

Product name: iShowU Instant Advanced



--

Nathan

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 8c744b0c-02de-11ef-97ee-0accb8b8d44c 8c744b0c-02de-11ef-97ee-0accb8b8d44c 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 107985 (line 498, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request Order #62278055-108991001

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request: "Re: I need to cancel the V6 upgrade as my MAC IOS is 12.7 and can’t handle it. Please refund . Thx"





Buyer email: jimhead3@me.com

Order number: 62278055-108991001

Product name: iShowU Yearly



--

Aki

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request Order #62278055-108991001

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request: "Re: I need to cancel the V6 upgrade as my MAC IOS is 12.7 and can’t handle it. Please refund . Thx"





Buyer email: jimhead3@me.com

Order number: 62278055-108991001

Product name: iShowU Yearly



--

Aki

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: b0e348ca-2ce6-11ef-8e25-6dd3cbe48548 b0e348ca-2ce6-11ef-8e25-6dd3cbe48548 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108200 (line 612, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request for iShowU Yearly - Order #64439406-115535979

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:



취소 원해

구매 취소


Buyer email: bo3960bo@naver.com

Order #64439406-115535979

Product name: iShowU Yearly



--

Jia

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request for iShowU Yearly - Order #64439406-115535979

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:



취소 원해

구매 취소


Buyer email: bo3960bo@naver.com

Order #64439406-115535979

Product name: iShowU Yearly



--

Jia

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 31ed89fd-6633-11ef-90b9-9844459b3228 31ed89fd-6633-11ef-90b9-9844459b3228 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108377 (line 739, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: License code not received for SWB Audio App - Order #59834569-102684060

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



User: I'm loooking for my SWB Audio Capture Registration Code


User: Resend Licence Code


Buyer email: glennotf@gmail.com

Order number: 59834569-102684060

Product name: SWB Audio App



--

Naiya

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: License code not received for SWB Audio App - Order #59834569-102684060

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



User: I'm loooking for my SWB Audio Capture Registration Code


User: Resend Licence Code


Buyer email: glennotf@gmail.com

Order number: 59834569-102684060

Product name: SWB Audio App



--

Naiya

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 16d64471-7f78-11ef-a008-2dc8255df4a7 16d64471-7f78-11ef-a008-2dc8255df4a7 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108445 (line 777, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund for SWB Audio App Order #65469483

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:



I would greatly appreciate your assistance in processing a refund for this charge. If I do not receive a response within the next three business days, I may need to consider reaching out to PayPal to pursue a formal dispute.



Buyer email: katieweber.812@gmail.com

Order number: 65469483

Product name: SWB Audio App



--

Paola C.

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund for SWB Audio App Order #65469483

Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query.



Buyer refund request:



I would greatly appreciate your assistance in processing a refund for this charge. If I do not receive a response within the next three business days, I may need to consider reaching out to PayPal to pursue a formal dispute.



Buyer email: katieweber.812@gmail.com

Order number: 65469483

Product name: SWB Audio App



--

Paola C.

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 859e49cf-8c8b-11ef-ae16-f1ea837b6289 859e49cf-8c8b-11ef-ae16-f1ea837b6289 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108566 (line 851, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Tech Support Needed for “iShowU Instant Advanced Features” Order 15460325

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:

_Brian Kelly_

_•_

_Today 12:14_

_To: Paddle_

_Show more_

_Hi Philip,_

_I have tried activation the software again with the code I have with no luck._

_Any help welcome._

_Kind regards_

_Brian_



_I am running OSX 10.15.7._

_Code used:_



_( 6F08F762-4D03FF95-1C458C01-919568BF-A8036791 )_



Buyer email: bjkelly79@gmail.com

Order number: 15460325

Product name: iShowU Instant Advanced Features



--

Cha

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech Support Needed for “iShowU Instant Advanced Features” Order 15460325

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:

_Brian Kelly_

_•_

_Today 12:14_

_To: Paddle_

_Show more_

_Hi Philip,_

_I have tried activation the software again with the code I have with no luck._

_Any help welcome._

_Kind regards_

_Brian_



_I am running OSX 10.15.7._

_Code used:_



_( 6F08F762-4D03FF95-1C458C01-919568BF-A8036791 )_



Buyer email: bjkelly79@gmail.com

Order number: 15460325

Product name: iShowU Instant Advanced Features



--

Cha

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: d6e52d40-ad91-11ef-b274-1a9241d9abae d6e52d40-ad91-11ef-b274-1a9241d9abae 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108670 (line 909, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Support request for Order number: 68346280 and 68346663

Jan 4, 2025



Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Hi,

I think I made an error.

I ordered iShowU Instant (Receipt # 68346280) under this email address enrico@justaddwater.tv.

Then I ordered iShowU V6 (Receipt # 68346663) , thinking it was an upgrade, under my other email enricomad@gamail.com.

I used the same credit card for both purchases (AMEX ending in 3018).

These programs look pretty much the same.

Did I double buy?

Shall I cancel the Instant version?

Please advise.

Thanks!

Enrico Madonna



Buyer email: enrico@justaddwater.tv

Order number: 68346280 and 68346663



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Support request for Order number: 68346280 and 68346663

Jan 4, 2025



Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Hi,

I think I made an error.

I ordered iShowU Instant (Receipt # 68346280) under this email address enrico@justaddwater.tv.

Then I ordered iShowU V6 (Receipt # 68346663) , thinking it was an upgrade, under my other email enricomad@gamail.com.

I used the same credit card for both purchases (AMEX ending in 3018).

These programs look pretty much the same.

Did I double buy?

Shall I cancel the Instant version?

Please advise.

Thanks!

Enrico Madonna



Buyer email: enrico@justaddwater.tv

Order number: 68346280 and 68346663



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: e2285664-ccdb-11ef-ac61-39053e6019db e2285664-ccdb-11ef-ac61-39053e6019db 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108673 (line 911, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: iShowU V6 Order #61754708

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



THIS IS WHAT I GET IT WONT LET ME LOG IN OR USE THE PROGRAM ????

--

Buyer email: paulhardcastle19@mac.com

Order number: 61754708

Order email: lewispaul3@mac.com



--

John

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: iShowU V6 Order #61754708

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



THIS IS WHAT I GET IT WONT LET ME LOG IN OR USE THE PROGRAM ????

--

Buyer email: paulhardcastle19@mac.com

Order number: 61754708

Order email: lewispaul3@mac.com



--

John

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: a8420356-cd36-11ef-a97b-c20badef34e4 a8420356-cd36-11ef-a97b-c20badef34e4 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108756 (line 946, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Support request for Order number: 69386784

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Will it be changed to the one purchased from the above account?
If I change it like that, will there be no problem with using it?
If not, please process the refund and I will make a new payment.
Thank you.



Buyer email: wlddyalsrud@naver.com

Order number: **69386784**



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Support request for Order number: 69386784

Hi Support team,



We have received a support request from one of your buyers, please can you assist them with query described below



Buyer query:



Will it be changed to the one purchased from the above account?
If I change it like that, will there be no problem with using it?
If not, please process the refund and I will make a new payment.
Thank you.



Buyer email: wlddyalsrud@naver.com

Order number: **69386784**



--

All the best,
Jor

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 744e0c71-e532-11ef-923a-d989cf9a24bf 744e0c71-e532-11ef-923a-d989cf9a24bf 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108780 (line 957, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request - iShowU Yearly || Order #69416336

February 12, 2025 at 06:23


Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query?



Buyer refund request:

User: 환불해줘



Buyer email: **kdy0839@daum.net**

iShowU Yearly || Order #69416336



Thank you for your help!



--

Fred

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request - iShowU Yearly || Order #69416336

February 12, 2025 at 06:23


Hi Support team,



We have received a refund request from one of your buyers, please can you assist them with their query?



Buyer refund request:

User: 환불해줘



Buyer email: **kdy0839@daum.net**

iShowU Yearly || Order #69416336



Thank you for your help!



--

Fred

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 69567ac1-eaf0-11ef-a4ca-99b1b0cc810f 69567ac1-eaf0-11ef-a4ca-99b1b0cc810f 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108858 (line 1005, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Assistance with iShowU V6 + Studio 2 - Order # 70834178

Dear Support Team,



We have received a support request from one of your buyers. Can you please assist them with the query described below?



- - - - - - - - - - -

Buyer query:_ _



**March 25, 2025 at 19:16:12**

I cannot open and use iShowU V6.

I purchased the bundle (perpetual license) of iShowU V6 and iShowU Studio 2.

When I open the app, it says to check the cart page … which is asking me to buy it AGAIN.

Help! I bought it, how can I use it?

Richard Grantner

_- - - - - - - - - - - _



Buyer email: **rgg.shopping.1@gmail.com**

Order number: **70834178**
Product name: **iShowU V6 + Studio 2**



Thank you for your help!



--

Ellie

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Assistance with iShowU V6 + Studio 2 - Order # 70834178

Dear Support Team,



We have received a support request from one of your buyers. Can you please assist them with the query described below?



- - - - - - - - - - -

Buyer query:_ _



**March 25, 2025 at 19:16:12**

I cannot open and use iShowU V6.

I purchased the bundle (perpetual license) of iShowU V6 and iShowU Studio 2.

When I open the app, it says to check the cart page … which is asking me to buy it AGAIN.

Help! I bought it, how can I use it?

Richard Grantner

_- - - - - - - - - - - _



Buyer email: **rgg.shopping.1@gmail.com**

Order number: **70834178**
Product name: **iShowU V6 + Studio 2**



Thank you for your help!



--

Ellie

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 9268c85f-09d1-11f0-830a-235a8262c71d 9268c85f-09d1-11f0-830a-235a8262c71d 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108880 (line 1015, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Assistance with 600616

Dear Support Team,



We have received a support request from one of your buyers. Can you please assist them with the query described below?



- - - - - - - - - - -

Buyer query:_ _



_"Dear Reader,_

_Again i want to reactivate my IShowu on a new macbook, but the license key doesn't work._

_How can i still use the programm?_

_Thanks and kind regards,_

_Marcella"_

_- - - - - - - - - - - _



Buyer email: **mlanghout@hotmail.com**

Order number: 600616
Product name: iShowU Instant



Thank you for your help!



--


Mariana C

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Assistance with 600616

Dear Support Team,



We have received a support request from one of your buyers. Can you please assist them with the query described below?



- - - - - - - - - - -

Buyer query:_ _



_"Dear Reader,_

_Again i want to reactivate my IShowu on a new macbook, but the license key doesn't work._

_How can i still use the programm?_

_Thanks and kind regards,_

_Marcella"_

_- - - - - - - - - - - _



Buyer email: **mlanghout@hotmail.com**

Order number: 600616
Product name: iShowU Instant



Thank you for your help!



--


Mariana C

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: f660f881-12c1-11f0-bac3-7d6f3188b563 f660f881-12c1-11f0-bac3-7d6f3188b563 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108915 (line 1030, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request - ID: Order #71389241

Apr 16, 2025



Dear Support Team,



We have received a refund request from one of your buyers. Can you please assist them with their query?



_- - - - - - - - - - - _

Buyer refund request:

Hi, I just bought the license for iShowU Instant instead of iShowU v6, which I purchased two days ago (see the email below and the attached receipt). Can you please issue a refund and send me the confirmation? Thank you. Antonio



_- - - - - - - - - - - _



Buyer email: **antonio.nieto.rodriguez@gmail.com**

# Order #71389241



Thank you for your help!



--

Fred

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request - ID: Order #71389241

Apr 16, 2025



Dear Support Team,



We have received a refund request from one of your buyers. Can you please assist them with their query?



_- - - - - - - - - - - _

Buyer refund request:

Hi, I just bought the license for iShowU Instant instead of iShowU v6, which I purchased two days ago (see the email below and the attached receipt). Can you please issue a refund and send me the confirmation? Thank you. Antonio



_- - - - - - - - - - - _



Buyer email: **antonio.nieto.rodriguez@gmail.com**

# Order #71389241



Thank you for your help!



--

Fred

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 28fc94fc-1f0a-11f0-bfd4-aa21b2cd8e1e 28fc94fc-1f0a-11f0-bfd4-aa21b2cd8e1e 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 108995 (line 1077, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Subject: Refund Request - ID: ORDER

Dear Support Team,



We have received a refund request from one of your buyers. Can you please assist them with their query?



_- - - - - - - - - - - _

Buyer refund request:

_"I want a refund on the last order_ _#72289808__."_

_- - - - - - - - - - - _



Buyer email: **rene.hoeger@gmx.de**

Order number: **72289808**

Product name: **Instant + Advanced Features**



Thank you for your help!



--

Vijeta

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Refund Request - ID: ORDER

Dear Support Team,



We have received a refund request from one of your buyers. Can you please assist them with their query?



_- - - - - - - - - - - _

Buyer refund request:

_"I want a refund on the last order_ _#72289808__."_

_- - - - - - - - - - - _



Buyer email: **rene.hoeger@gmx.de**

Order number: **72289808**

Product name: **Instant + Advanced Features**



Thank you for your help!



--

Vijeta

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: e0115cb3-37e2-11f0-8435-29a821070876 e0115cb3-37e2-11f0-8435-29a821070876 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 109060 (line 1112, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
** • Today 04:52 (**June 24, 2025**))



So the license code is the password to the account ?



Sincerely,

Jimmy Le



**LJ Day Off** •Today 04:51 (**June 24, 2025**)



i cannot create an account. it says customer already exist. i tried "forgot password", no email come to my inbox. thanks !



_- - - - - - - - - - - _



Buyer email: **ljdayoff@gmail.com**

Order number: **73137538**
Product name: **SWB Audio App**



Thank you for your help!



--

Elie

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Subject: Tech support needed for SWB Audio App. Order number: 73137538.

Dear Support Team,



We have received a support request from one of your buyers. Can you please assist them with the query described below?



First contact: **June 24, 2025**)

- - - - - - - - - - -

Buyer query:_ _



**LJ Day Off** • Today 04:52 (**June 24, 2025**))



So the license code is the password to the account ?



Sincerely,

Jimmy Le



**LJ Day Off** •Today 04:51 (**June 24, 2025**)



i cannot create an account. it says customer already exist. i tried "forgot password", no email come to my inbox. thanks !



_- - - - - - - - - - - _



Buyer email: **ljdayoff@gmail.com**

Order number: **73137538**
Product name: **SWB Audio App**



Thank you for your help!



--

Elie

 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 5777d317-5143-11f0-8f69-16319e2132fd 5777d317-5143-11f0-8f69-16319e2132fd 898c321
```

**Post**:
```
(empty)
```

---

### Ticket 109060 (line 1112, user)

**Useful in**: payload | **Pattern feasible**: improved | **Action**: EXTRACT_PAYLOAD

**Extracted Payload** (conversation content):
```
Dear Support Team,

We have received a refund request from one of your buyers. Can you please assist them with their query?

First contact: **June 24, 2025**.

_- - - - - - - - - - - _

Buyer refund request:

"Hi,

I was able to reset my password and logged in. With the key activated but i could not get this to work. I would like to get my money back from the purchase. Ive try everything all day and still no luck. Thanks


Sincerely,

Jimmy Le"

_- - - - - - - - - - - _

Buyer email: **ljdayoff@gmail.com**

Order number: **73137538**

Product name: **SWB Audio App.**

Thank you for your help!



--

Inês


 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌
```

**Pre**:
```
(empty)
```

**Match**:
```
Dear Support Team,

We have received a refund request from one of your buyers. Can you please assist them with their query?

First contact: **June 24, 2025**.

_- - - - - - - - - - - _

Buyer refund request:

"Hi,

I was able to reset my password and logged in. With the key activated but i could not get this to work. I would like to get my money back from the purchase. Ive try everything all day and still no luck. Thanks


Sincerely,

Jimmy Le"

_- - - - - - - - - - - _

Buyer email: **ljdayoff@gmail.com**

Order number: **73137538**

Product name: **SWB Audio App.**

Thank you for your help!



--

Inês


 ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌ ‌  Conversation ID: 5777d317-5143-11f0-8f69-16319e2132fd 746f4dfc-51cc-11f0-b91e-c9a366762c51 898c321
```

**Post**:
```
(empty)
```

---


## crash_trace

### Ticket 60652 (line 1393, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 60713 (line 1424, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 60735 (line 1438, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 60804 (line 1483, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 60805 (line 1484, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 60936 (line 1556, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 61328 (line 1775, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 62076 (line 2196, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 63704 (line 2306, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 65498 (line 2455, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 65553 (line 2459, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 65565 (line 2468, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 65971 (line 2488, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 67276 (line 2589, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 68768 (line 3490, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---

### Ticket 100735 (line 50, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Crash stack trace - technical dump noise

---


## eol_boilerplate

### Ticket 60349 (line 1352, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60604 (line 1362, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60620 (line 1372, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60623 (line 1374, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60636 (line 1380, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60638 (line 1381, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60654 (line 1394, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60655 (line 1395, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60722 (line 1428, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60754 (line 1450, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60756 (line 1452, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60796 (line 1476, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60880 (line 1525, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60881 (line 1526, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60909 (line 1543, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60922 (line 1551, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 60983 (line 1578, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61056 (line 1619, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61144 (line 1669, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61146 (line 1670, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61148 (line 1671, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61153 (line 1674, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61163 (line 1679, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61180 (line 1691, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61202 (line 1704, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61204 (line 1705, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61214 (line 1708, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61265 (line 1736, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61280 (line 1747, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61282 (line 1749, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61372 (line 1809, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61445 (line 1851, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61533 (line 1902, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61545 (line 1908, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61549 (line 1911, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61565 (line 1916, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61592 (line 1937, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61601 (line 1944, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61610 (line 1950, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61618 (line 1954, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61638 (line 1965, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61651 (line 1971, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61675 (line 1986, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61694 (line 1993, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61695 (line 1994, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61720 (line 2006, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61748 (line 2022, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61767 (line 2035, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61796 (line 2052, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61811 (line 2062, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61840 (line 2080, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61849 (line 2082, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61857 (line 2084, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61917 (line 2101, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61922 (line 2106, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61923 (line 2107, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 61990 (line 2143, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62038 (line 2174, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62045 (line 2178, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62049 (line 2182, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62095 (line 2205, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62299 (line 2217, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62736 (line 2222, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 62796 (line 2230, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 63115 (line 2252, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 63173 (line 2259, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 63223 (line 2260, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 63250 (line 2266, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64387 (line 2349, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64464 (line 2355, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64657 (line 2370, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64734 (line 2372, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64739 (line 2374, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 64993 (line 2390, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65002 (line 2396, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65264 (line 2410, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65433 (line 2442, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65446 (line 2450, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65447 (line 2451, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65498 (line 2455, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65553 (line 2459, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65560 (line 2464, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 65565 (line 2468, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 66967 (line 2536, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67273 (line 2588, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67276 (line 2589, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67308 (line 2610, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67408 (line 2661, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67447 (line 2685, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67502 (line 2728, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67507 (line 2729, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67514 (line 2733, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67576 (line 2781, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67587 (line 2790, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67900 (line 3006, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67913 (line 3016, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67915 (line 3018, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 67949 (line 3039, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68023 (line 3081, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68108 (line 3116, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68138 (line 3131, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68654 (line 3420, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68729 (line 3464, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68742 (line 3472, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68797 (line 3506, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 68814 (line 3516, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 76541 (line 3573, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 76580 (line 3577, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 100287 (line 29, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 100321 (line 30, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 100697 (line 49, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 100735 (line 50, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 105012 (line 73, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 105763 (line 148, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 106902 (line 272, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 108734 (line 936, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---

### Ticket 108789 (line 963, assistant)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: End-of-life boilerplate - duplicated across many tickets

---


## paddle_bot

### Ticket 63247 (line 2263, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67361 (line 2641, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67377 (line 2649, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67757 (line 2910, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67797 (line 2939, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67810 (line 2948, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 67957 (line 3046, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 68460 (line 3311, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 68662 (line 3423, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 100774 (line 53, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 105574 (line 126, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---

### Ticket 107870 (line 427, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle bot conversation - irrelevant bot transcript

---


## paddle_footer

### Ticket 60744 (line 1443, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 60807 (line 1485, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 60807 (line 1485, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 60917 (line 1550, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61144 (line 1669, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61432 (line 1842, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61447 (line 1853, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61447 (line 1853, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61463 (line 1861, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61463 (line 1861, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61494 (line 1880, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61506 (line 1889, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61733 (line 2012, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61733 (line 2012, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61774 (line 2040, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61780 (line 2045, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61815 (line 2064, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61839 (line 2079, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61925 (line 2109, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 61952 (line 2123, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 63053 (line 2247, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 64579 (line 2362, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 65268 (line 2412, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 65322 (line 2417, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 65322 (line 2417, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 65750 (line 2476, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 65974 (line 2491, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 66718 (line 2517, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 66718 (line 2517, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 66718 (line 2517, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 66718 (line 2517, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 66718 (line 2517, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67282 (line 2594, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67282 (line 2594, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67333 (line 2624, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67422 (line 2670, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67484 (line 2714, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67663 (line 2849, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67794 (line 2936, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67908 (line 3013, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67926 (line 3025, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67926 (line 3025, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67926 (line 3025, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67926 (line 3025, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67941 (line 3033, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 67972 (line 3051, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 68370 (line 3264, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 68379 (line 3268, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 68484 (line 3326, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 68485 (line 3327, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 68613 (line 3400, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 76576 (line 3574, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 76644 (line 3597, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 76644 (line 3597, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---

### Ticket 76800 (line 3633, user)

**Action**: SKIP handled_by_paddle_forward

**Reason**: This pattern is handled by paddle_forward processing

---


## paddle_forward

### Ticket 60622 (line 1373, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

steve clark, Jan 13, 17:48 GMT

This is a follow-up to your previous request #414197 "Re: Your iShowU Instant Pad..."

Hi the app seems to be recording my voice but won't play any sound on the play back?

the app is also no longer showing in my App Store purchases?

not sure what has happened can you look into it for me please

I purchased app in November

licence key below

A2D576FE-F6ADEA2D-26E34F07-D37354CC-DD68E6C4




Steve Clark
07763602386
twitter @offthatcouchfit
www.offthatcouchfitness.co.uk

Fun Fitness For All with busy Lifestyles
Triathlon Coaching From beginners to Kona Qualifiers
Raced KONA Hawaii World Champs 2013 Raced The Dream
```

**Pre**:
```
Jill Cuaresma, Jan 14, 20:40 GMT

Hi Steve,

Thanks for keeping in touch. Sorry to hear you've run into this issue.


```

**Match**:
```
Paddle acts as a reseller and payment gateway of this product so for your concern/question, please allow me to refer you directly to the seller (bcc'd) for further assistance. We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist Steve with the issue described below.

- Customer Email: steveclarkswfc@hotmail.com
- Order Number: 10119319 | https://vendors.paddle.com/orders/detail/10119319

* * *
_**Customer's message:**_

_**steve clark **Yesterday 17:48_
_This is a follow-up to your previous request #414197 "Re: Your iShowU Instant Pad..."_

_Hi the app seems to be recording my voice but won't play any sound on the play back?_
_the app is also no longer showing in my App Store purchases?_
_not sure what has happened can you look into it for me please_
_I purchased app in November_

_licence key below_
_A2D576FE-F6ADEA2D-26E34F07-D37354CC-DD68E6C4_

_best regards_
_Steve Clark_

_**steve clark **Yesterday 17:50_
_Hi this was my order_

_App no longer in my App Store purchases though any ideas?_

_Sound no longer working on my recordings even though everything turned on?_

_best regards _

_Steve Clark_
_07763602386_
_twitter @offthatcouchfit_
_www.offthatcouchfitness.co.uk_

_Fun Fitness For All with busy Lifestyles_
_Triathlon Coaching From beginners to Kona Qualifiers_
_Raced KONA Hawaii World Champs 2013 Raced The Dream_

_-----------------------------------------------------------------------------------------_
_**From:** Paddle <help@paddle.com>
**Sent:** 05 November 2019 14:07
**To:** steve@offthatcouchfitness.co.uk <steve@offthatcouchfitness.co.uk>
**Subject:** Your order: iShowU Instant_


 ![](https://paddle.s3.amazonaws.com/vendors/email/logo/11223/YD03FTOpRnSzPUlfHjeQ_swb.png)
via **Paddle.com**

# Order confirmation #10119319 PAID

Thank you for your purchase!
View your invoice, where you add/edit your invoice address.



* * *

Kind regards,
Jill

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

steve clark, Jan 13, 17:48 GMT

This is a follow-up to your previous request #414197 "Re: Your iShowU Instant Pad..."

Hi the app seems to be recording my voice but won't play any sound on the play back?

the app is also no longer showing in my App Store purchases?

not sure what has happened can you look into it for me please

I purchased app in November

licence key below

A2D576FE-F6ADEA2D-26E34F07-D37354CC-DD68E6C4




Steve Clark
07763602386
twitter @offthatcouchfit
www.offthatcouchfitness.co.uk

Fun Fitness For All with busy Lifestyles
Triathlon Coaching From beginners to Kona Qualifiers
Raced KONA Hawaii World Champs 2013 Raced The Dream
```

---

### Ticket 60632 (line 1379, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Steven Qua, Jan 16, 12:35 GMT

Hi there


Just did the upgrade to ishowu instant. However after putting in the registration key, the app wont open. Keeps crashing, i get the send report to apple window.



please advise
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Noel Bryan Sison, Jan 17, 10:36 GMT

Hi Steven,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: stevenqua@gmail.com
- Order Number: 11235119


* * *
**Customer's message:**
**Steven Qua**Yesterday 12:35
Hi there

Just did the upgrade to ishowu instant. However after putting in the registration key, the app wont open. Keeps crashing, i get the send report to apple window.

* * *


Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Steven Qua, Jan 16, 12:35 GMT

Hi there


Just did the upgrade to ishowu instant. However after putting in the registration key, the app wont open. Keeps crashing, i get the send report to apple window.



please advise
```

---

### Ticket 60662 (line 1399, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Victor Frailing, Jan 27, 18:41 GMT

I seem to be having trouble with the camera on my imac since I installed Ishowu.
Vic
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Charleen Gecoso, Jan 28, 20:11 GMT

Dear Victor,

Thanks for getting in touch. Apologies for any inconvenience caused.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist Victor with the issue described below.

- Customer Email: victorfrailing@gmail.com
- Order Number: 10834842

* * *
_Original Email:_

I seem to be having trouble with the camera on my imac since I installed Ishowu.
Vic

* * *

Charleen

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Victor Frailing, Jan 27, 18:41 GMT

I seem to be having trouble with the camera on my imac since I installed Ishowu.
Vic
```

---

### Ticket 60667 (line 1401, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

James Higgins, Jan 28, 21:37 GMT

I am having trouble with the screen capture size.  I am selecting area, confirming with show area, and the program continues to record the entire screen.  I have checked settings numerous times.


I owned the IshowU version for years without issues.



James Higgins

james@vargaimaging.com
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Jan 29, 12:39 GMT

Hi James,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). We have forwarded your e-mail to the seller and their support team will be delighted to help you! They will follow up shortly.

Just a quick note for the developer - Please assist James with the issue described below.

- Customer Email: james@vargaimaging.com
- Order Number: 11435811


* * *
_Original Email:_
_**James Higgins**Yesterday 21:37_
_I am having trouble with the screen capture size.  I am selecting area, confirming with show area, and the program continues to record the entire screen.  I have checked settings numerous times. _


_I owned the IshowU version for years without issues. _

* * *

Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

James Higgins, Jan 28, 21:37 GMT

I am having trouble with the screen capture size.  I am selecting area, confirming with show area, and the program continues to record the entire screen.  I have checked settings numerous times.


I owned the IshowU version for years without issues.



James Higgins

james@vargaimaging.com
```

---

### Ticket 60744 (line 1443, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

White Door, Feb 18, 04:47 GMT

Hi,


I have purchased the product - but the trial overlay continues to be on all the videos.



Can you please advise a fix.



Cheers,



Nigel.





 ![](https://help.paddle.com/attachments/token/BtrCLImGE6KYhhdqKY5acRxTH/?name=whitedoor_email5.jpg)


Nigel King :: White Door Event Photography :: Mobile: 021-616-021

www.whitedoor.co.nz :: facebook.com/whitedoorphoto



--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Ma Alyzza Mesia, Feb 18, 13:56 GMT

Hi Nigel,

Thank you for your email.

We're sorry to hear that some features are not woking.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Nigel with the issue described below.

- Customer Email: info@whitedoor.co.nz
- Order Number: 11824150


* * *
_**Original Email:**_

**White Door**Today 04:47
Hi,
I have purchased the product - but the trial overlay continues to be on all the videos.
Can you please advise a fix.
Cheers,

Nigel.


* * *

Kind regards,
Lyzza

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

White Door, Feb 18, 04:47 GMT

Hi,


I have purchased the product - but the trial overlay continues to be on all the videos.



Can you please advise a fix.



Cheers,



Nigel.





 ![](https://help.paddle.com/attachments/token/BtrCLImGE6KYhhdqKY5acRxTH/?name=whitedoor_email5.jpg)


Nigel King :: White Door Event Photography :: Mobile: 021-616-021

www.whitedoor.co.nz :: facebook.com/whitedoorphoto



--------------------------------
This email is a service from Paddle.









[XZ4W79-GZ28]
```

---

### Ticket 60771 (line 1460, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Portrait XO, Feb 24, 12:44 GMT

I'm having trouble unlocking this app...please help
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Ma Alyzza Mesia, Feb 25, 13:43 GMT

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Portrait with the issue described below.

- Customer Email: portraittunes@gmail.com
- Order Number: 11924646


* * *
_**Original Email:**_

**Portrait XO**Yesterday 12:44
I'm having trouble unlocking this app...please help

 ![](https://help.paddle.com/attachments/token/w6d5fG78zsQ4TNTVoucbEQC1U/?name=Screenshot 2020-02-24 at 1.43.56 PM.png)


* * *

Lyzza

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Portrait XO, Feb 24, 12:44 GMT

I'm having trouble unlocking this app...please help
```

---

### Ticket 60807 (line 1485, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Neil Clayton, Mar 10, 17:32 GMT

Hi all!

I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses?  thank you!

--------------------------------
```

**Pre**:
```
Subject: Contact form - Wondering how you're getting on with SDK 4.0.3

Camille Jean Jacobo, Mar 11, 00:05 GMT

Dearest Neil,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Neil with the issue described below.

- Customer Email: neil@shinywhitebox.com
- Order Number: 11702900

* * *
_**Original Email:**_

_**Neil Clayton **Yesterday 17:32_

_Hi all!_
_I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses? thank you!_

* * *
Have a marvelous day!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Neil Clayton, Mar 10, 17:32 GMT

Hi all!

I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses?  thank you!

--------------------------------
This email is a service from Paddle.









[Q5KDEX-G4M4]
```

---

### Ticket 60807 (line 1485, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Neil Clayton, Mar 10, 17:32 GMT

Hi all!

I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses?  thank you!

--------------------------------
```

**Pre**:
```
Neil Clayton, Mar 11, 21:36 GMT

Ummm….


This is a message to your own internal team.

I.e: the Paddle SDK appears broken and I’m trying to get a fix.



I’ve heard nothing from paddle for days; and this is now a blocking issue for me to release my software.



How can I get an update on my “chat” msg?

Michal’s last response to me was last week.

Attachment(s):
Screen Shot 2020-03-12 at 10.36.13 AM.png - https://help.paddle.com/attachments/token/uJc64k3lKzaNeJYAEGlyF6LDo/?name=Screen Shot 2020-03-12 at 10.36.13 AM.png

----------------------------------------------

Camille Jean Jacobo, Mar 11, 00:05 GMT

Dearest Neil,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Neil with the issue described below.

- Customer Email: neil@shinywhitebox.com
- Order Number: 11702900

* * *
_**Original Email:**_

_**Neil Clayton **Yesterday 17:32_

_Hi all!_
_I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses? thank you!_

* * *
Have a marvelous day!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Neil Clayton, Mar 10, 17:32 GMT

Hi all!

I've an outstandanding message in my dashboard (shinywhitebox ltd) that hasn't been answered in a few days... just wondering if I might please get an update on the state of SDK4 and upgrade of feature licenses?  thank you!

--------------------------------
This email is a service from Paddle.









[Q5KDEX-G4M4]
```

---

### Ticket 60824 (line 1495, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Ryan Devir, Mar 13, 19:19 GMT

Hi,


I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time.



Best,

Ryan
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Tom Gesim, Mar 17, 01:36 GMT

Hi Ryan,

Thank you for your email and we apologize if you have issues with the software.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Ryan with the issue described below.

- Customer Email: ryan.devir@gmail.com
- Order Number: 12222187


* * *
_**Original Email:**_

**Ryan Devir **Friday 19:19
**_Hi,_**


**_I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time._**

**_Best,_**
**_Ryan_**


* * *


Regards,
Tom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Ryan Devir, Mar 13, 19:19 GMT

Hi,


I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time.



Best,

Ryan
```

---

### Ticket 60824 (line 1495, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Ryan Devir, Mar 13, 19:19 GMT

Hi,


I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time.



Best,

Ryan
```

**Pre**:
```
Ryan Devir, Mar 17, 01:48 GMT

Thank you for your email! Luckily, I was able to figure it out and have been enjoying using the product! Thanks again.


Best,

Ryan

----------------------------------------------

Tom Gesim, Mar 17, 01:36 GMT

Hi Ryan,

Thank you for your email and we apologize if you have issues with the software.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They should follow up shortly.

Just a quick note for the developer - Please assist Ryan with the issue described below.

- Customer Email: ryan.devir@gmail.com
- Order Number: 12222187


* * *
_**Original Email:**_

**Ryan Devir **Friday 19:19
**_Hi,_**


**_I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time._**

**_Best,_**
**_Ryan_**


* * *


Regards,
Tom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Ryan Devir, Mar 13, 19:19 GMT

Hi,


I just purchased ishowu and I also downloaded the audio capture plug-in so that I can record in app audio/internal audio. I've installed it twice now and restarted my computer twice, but still when I open up ishowu it won't allow me to record that audio. Is there a way to fix this issue? Thank you for your time.



Best,

Ryan
```

---

### Ticket 60916 (line 1549, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Lupine Works LLC, Mar 25, 16:40 GMT

I purchased this software and am HIGHLY disappointed in the quality of the recordings.   Everytime i record a clip the audio is not clear and muffled and sometimes even mutes the sound.   I need to request and refund.   Please advise how i need to proceed.





Corey Smith



Lupineworks LLC.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Daryl Novela, Mar 27, 10:12 GMT

Hi Corey,

Thank you for reaching out.

I'm sorry to hear about the issue. I understand that this is the reason you would like to get a refund. Please be advised that we only offer limited support so we forward this to our seller support team for further assistance.

However, if you still wish to proceed with the refund request, 
```

**Match**:
```
Paddle.com abides by the refund policies of its vendors, so I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: lupineworks@gmail.com
- Order Number: 12333445

* * *
**Customer's message:**
**Lupine Works LLCWednesday 16:40**
**I purchased this software and am HIGHLY disappointed in the quality of the recordings.   Everytime i record a clip the audio is not clear and muffled and sometimes even mutes the sound.   I need to request and refund.   Please advise how i need to proceed.**


**Corey Smith**

**Lupineworks LLC.**

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Lupine Works LLC, Mar 25, 16:40 GMT

I purchased this software and am HIGHLY disappointed in the quality of the recordings.   Everytime i record a clip the audio is not clear and muffled and sometimes even mutes the sound.   I need to request and refund.   Please advise how i need to proceed.





Corey Smith



Lupineworks LLC.
```

---

### Ticket 60917 (line 1550, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Miguel Rechichi, Mar 25, 17:09 GMT



 ![](https://help.paddle.com/attachments/token/VOpNmDFzGZgJL0roYShriUVe3/?name=logostudio.jpg)







I did not have code for activation of advanced function after purchase.

Could you send it to me?

regards

Studio Oculistico Dr. Miguel Rechichi

Via Sirleto 35, 88100 Catanzaro, Italy
Mobile     +39 3886597614
MAIL2     studiorechichisegreteria@gmail.com
PEC:       miguel.rechichi@pec.libero.it



--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Grace Mayo, Mar 27, 10:41 GMT

Hi Dr. Miguel,

Thanks for reaching out.

Sorry to know that you haven't received your activation email.

It also looks like the email doesn't have the download link.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller (Bcc'd).

I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Dr. Miguel with the issue described below.

- Customer Email: studiorechichisegreteria@gmail.com
- Order Number: 13393182

* * *
**Original Email:**

**Miguel Rechichi **Wednesday 17:09

I did not have code for activation of advanced function after purchase.

Could you send it to me?

regards

Studio Oculistico Dr. Miguel Rechichi

* * *


Kind Regards,
Grace

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Miguel Rechichi, Mar 25, 17:09 GMT



 ![](https://help.paddle.com/attachments/token/VOpNmDFzGZgJL0roYShriUVe3/?name=logostudio.jpg)







I did not have code for activation of advanced function after purchase.

Could you send it to me?

regards

Studio Oculistico Dr. Miguel Rechichi

Via Sirleto 35, 88100 Catanzaro, Italy
Mobile     +39 3886597614
MAIL2     studiorechichisegreteria@gmail.com
PEC:       miguel.rechichi@pec.libero.it



--------------------------------
This email is a service from Paddle.









[8DVMGP-4X2M]
```

---

### Ticket 60955 (line 1563, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Jill Cuaresma, Mar 30, 20:53 BST

Hi Charlie,

Thanks for getting in touch. I'm sorry to hear you've run into this issue.

I have checked on your order and it appears there has been a successful activation of your **iShowU Instant Advanced Features** license on 2020-03-26 22:35:09 with the email address cdawg80@yahoo.com. I understand you're getting an error code asking for a valid license.


```

**Match**:
```
Paddle acts as a reseller and payment gateway of this product so for this concern, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Charlie with the issue described below.

- Customer Email: cdawg80@yahoo.com
- Order Number: 13435661


* * *
_**Original Email:**_

_**Charlie Ray **Friday 03:09_
_Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter._

_Regards, Charlie Ray_


> _
* * *


Jill

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

---

### Ticket 60955 (line 1563, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

**Pre**:
```
Charlie Ray, Mar 31, 16:58 BST

I seem to have resolved this matter, thanks for your assistance with my issue .. Vr/Charlie

----------------------------------------------

Jill Cuaresma, Mar 30, 20:53 BST

Hi Charlie,

Thanks for getting in touch. I'm sorry to hear you've run into this issue.

I have checked on your order and it appears there has been a successful activation of your **iShowU Instant Advanced Features** license on 2020-03-26 22:35:09 with the email address cdawg80@yahoo.com. I understand you're getting an error code asking for a valid license.


```

**Match**:
```
Paddle acts as a reseller and payment gateway of this product so for this concern, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Charlie with the issue described below.

- Customer Email: cdawg80@yahoo.com
- Order Number: 13435661


* * *
_**Original Email:**_

_**Charlie Ray **Friday 03:09_
_Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter._

_Regards, Charlie Ray_


> _
* * *


Jill

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

---

### Ticket 60955 (line 1563, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

**Pre**:
```
Jill Cuaresma, Apr 1, 04:01 BST

Hi Charlie,

I'm glad to know your concern has now been sorted out.

Don't hesitate to get back in touch if anything else comes up.

Take care and stay healthy and safe!

Kind regards,
Jill

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Charlie Ray, Mar 31, 16:58 BST

I seem to have resolved this matter, thanks for your assistance with my issue .. Vr/Charlie

----------------------------------------------

Jill Cuaresma, Mar 30, 20:53 BST

Hi Charlie,

Thanks for getting in touch. I'm sorry to hear you've run into this issue.

I have checked on your order and it appears there has been a successful activation of your **iShowU Instant Advanced Features** license on 2020-03-26 22:35:09 with the email address cdawg80@yahoo.com. I understand you're getting an error code asking for a valid license.


```

**Match**:
```
Paddle acts as a reseller and payment gateway of this product so for this concern, please allow me to refer you directly to the seller (bcc'd). I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Charlie with the issue described below.

- Customer Email: cdawg80@yahoo.com
- Order Number: 13435661


* * *
_**Original Email:**_

_**Charlie Ray **Friday 03:09_
_Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter._

_Regards, Charlie Ray_


> _
* * *


Jill

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Charlie Ray, Mar 27, 02:09 GMT

Hi I keep getting a error stating a valid license code is required. I had a version of IShowU instant on my new Mac but it would not capture from the screen. I would give me a gray matte over the area that I was trying to capture. So I purchased another license for the system I’m currently using a new iMac Pro. I still get the same error code for the license although its for a different email address and new license code. I really love your product, have used it for a number of years. Thanks for any help you can give me with this matter.
```

---

### Ticket 61036 (line 1609, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

little@tinybun.com, Apr 3, 08:29 BST

Apparently I can’t use it

I will need a refund.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Charleen Gecoso, Apr 6, 20:29 BST

Hi Darlie,

Thanks for getting in touch. I am sorry to hear that the product did not work for you.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: little@tinybun.com
- Order Number: 13609517

* * *
**Customer's message:**

Apparently I can’t use it
I will need a refund.

 ![](https://help.paddle.com/attachments/token/kp7GBl8a3YDHPzmiJPhF4Cj87/?name=Screen Shot 2020-04-03 at 12.27.46 AM.png)

* * *

Charleen

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

little@tinybun.com, Apr 3, 08:29 BST

Apparently I can’t use it

I will need a refund.
```

---

### Ticket 61046 (line 1612, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Russell Anderson, Apr 4, 20:58 BST

I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451

1russellanderson@gmail.com

SCillusions.com
```

**Pre**:
```
Subject: Re: Finish your iShowU Instant (+ Advanced Features) and iShowU Studio 2 purchase...

Gemma De Mesa, Apr 7, 14:05 BST

Hi Russell,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Russell with the issue described below.

- Customer Email: 1russellanderson@gmail.com
- Order Number:


* * *
_**Original Email:**_

**Russell Anderson**Saturday 20:58
I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451
1russellanderson@gmail.com
SCillusions.com

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Russell Anderson, Apr 4, 20:58 BST

I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451

1russellanderson@gmail.com

SCillusions.com
```

---

### Ticket 61046 (line 1612, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Russell Anderson, Apr 4, 20:58 BST

I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451

1russellanderson@gmail.com

SCillusions.com
```

**Pre**:
```
Russell Anderson, Apr 7, 14:48 BST

Thanks,
I have installed and used iShowU Studio 2 over the weekend.

I like it so far and have figured out how to record the screen with sound from the app which is one of the things I wanted to do.

I have dragged the front and ends to the appropriate points that I wanted to keep. I really enjoy it so far!

Hoping to get an answer before my trial is up...



Russell Anderson
803-387-9451

1russellanderson@gmail.com

SCillusions.com

----------------------------------------------

Gemma De Mesa, Apr 7, 14:05 BST

Hi Russell,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Russell with the issue described below.

- Customer Email: 1russellanderson@gmail.com
- Order Number:


* * *
_**Original Email:**_

**Russell Anderson**Saturday 20:58
I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451
1russellanderson@gmail.com
SCillusions.com

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Russell Anderson, Apr 4, 20:58 BST

I have over a terabyte of space on my Mac And have done all of the updates but it tops out with the Sierra operating system. Can mine system run the full ‘package’ that you offer? That was the only reason I backed out...


Russell Anderson
803-387-9451

1russellanderson@gmail.com

SCillusions.com
```

---

### Ticket 61113 (line 1652, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Andrew Paffrath, Apr 11, 03:26 BST

Latency is so awful on this tool that it is literally unusable for its intended purpose. Requesting a refund.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Apr 14, 04:45 BST

Hi Andrew,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: andrew.medium@gmail.com
- Order Number: 13793415


* * *
**Customer's message:**
**Andrew Paffrath**Saturday 03:26
Latency is so awful on this tool that it is literally unusable for its intended purpose. Requesting a refund.

* * *

Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Andrew Paffrath, Apr 11, 03:26 BST

Latency is so awful on this tool that it is literally unusable for its intended purpose. Requesting a refund.
```

---

### Ticket 61144 (line 1669, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Gennaro Fiondella, Apr 16, 17:00 BST

Dear Gemma,


Thank you for email I am just a little puzzled Have both I have ‘ I show U’ and I show you instant are they both the same App software program if so I show U is not working and I paid $28 and $ 18 doe ‘I show U instant please  could you send me another Download for ‘ I shoe you’ as I cannot activate it to put in the pass work I have now macOS Catalina. Thank you I look forward to hearing from you soon.



Kind Regards



Gennaro

----------------------------------------------

Gemma De Mesa, Apr 15, 12:00 BST

Hi Gennaro,

Thanks for getting in touch. I hope this email finds you well.

Licenses are usually sent via email shortly after the receipt. I've copied your license code below - make sure to copy the code without spaces.

License:



iShowU Instant
shinywhitebox ltd DOWNLOAD



**License Key**

**07C3D634-915B6B2A-8CD2F58C-BAF7D398-7BC866F3**


Also, I have reset the copy of the License Key to accordionacademy@talktalk.net.

If there is anything else that I can further assist, please feel free to send us a message and I'll be happy to help you.

Take care and stay healthy and safe.

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Gennaro Fiondella, Apr 14, 00:09 BST



Dear paddle.com


I have paid for an app called ishowu but I was charged but I did not receive the license code so that I could down loathe app

please can you resend me the code or refund the money Thank you I look forward to hearing from you soon.



Kind Regards



Gennaro Fiondella

Attachment(s):
Screenshot 2020-04-14 at 00.08.05 copy.pdf - https://help.paddle.com/attachments/token/aRtu1CAJdzlg6ART6DZ00s8d3/?name=Screenshot 2020-04-14 at 00.08.05 copy.pdf

--------------------------------
```

**Pre**:
```
Subject: download app

Daryl Novela, Apr 17, 11:25 BST

Hi Gennaro,

Thank you for your email.

Sorry to hear about this. Upon checking here, the licenses have been activated on 15th Apr 2020. I have resent to your email the download link with the license key for your reference.


```

**Match**:
```
Paddle acts as a reseller of this product so for your questions, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gennaro with the issue described below.

- Customer Email: accordionacademy@talktalk.net
- Order Number: 13853269 and 13909358

* * *
_**Original Email:**_
_**Gennaro FiondellaYesterday 17:00**_
_**Dear Gemma,**_


_**Thank you for email I am just a little puzzled Have both I have ‘ I show U’ and I show you instant are they both the same App software program if so I show U is not working and I paid $28 and $ 18 doe ‘I show U instant please  could you send me another Download for ‘ I shoe you’ as I cannot activate it to put in the pass work I have now macOS Catalina. Thank you I look forward to hearing from you soon.**_

_**Kind Regards**_

_**Gennaro**_

* * *


Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Gennaro Fiondella, Apr 16, 17:00 BST

Dear Gemma,


Thank you for email I am just a little puzzled Have both I have ‘ I show U’ and I show you instant are they both the same App software program if so I show U is not working and I paid $28 and $ 18 doe ‘I show U instant please  could you send me another Download for ‘ I shoe you’ as I cannot activate it to put in the pass work I have now macOS Catalina. Thank you I look forward to hearing from you soon.



Kind Regards



Gennaro

----------------------------------------------

Gemma De Mesa, Apr 15, 12:00 BST

Hi Gennaro,

Thanks for getting in touch. I hope this email finds you well.

Licenses are usually sent via email shortly after the receipt. I've copied your license code below - make sure to copy the code without spaces.

License:



iShowU Instant
shinywhitebox ltd DOWNLOAD



**License Key**

**07C3D634-915B6B2A-8CD2F58C-BAF7D398-7BC866F3**


Also, I have reset the copy of the License Key to accordionacademy@talktalk.net.

If there is anything else that I can further assist, please feel free to send us a message and I'll be happy to help you.

Take care and stay healthy and safe.

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Gennaro Fiondella, Apr 14, 00:09 BST



Dear paddle.com


I have paid for an app called ishowu but I was charged but I did not receive the license code so that I could down loathe app

please can you resend me the code or refund the money Thank you I look forward to hearing from you soon.



Kind Regards



Gennaro Fiondella

Attachment(s):
Screenshot 2020-04-14 at 00.08.05 copy.pdf - https://help.paddle.com/attachments/token/aRtu1CAJdzlg6ART6DZ00s8d3/?name=Screenshot 2020-04-14 at 00.08.05 copy.pdf

--------------------------------
This email is a service from Paddle.









[44QODD-5K0M]
```

---

### Ticket 61275 (line 1745, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

AJ Jenkins, Apr 29, 06:37 BST

Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Apr 30, 04:07 BST

Hi AJ,

Thank you for your email.

Sorry to hear that you had a hard time using the software.


```

**Match**:
```
Paddle acts as a reseller of this product so for this matter, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist AJ with the issue described below.

- Customer Email: ajjenkinsmusic@gmail.com
- Order Number: 14267032


* * *
_**Original Email:**_
**AJ Jenkins**Yesterday 06:37
Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.

* * *

Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

AJ Jenkins, Apr 29, 06:37 BST

Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.
```

---

### Ticket 61275 (line 1745, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

AJ Jenkins, Apr 29, 06:37 BST

Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Noel Bryan Sison, Apr 30, 04:07 BST

Hi AJ,

Thank you for your email.

Sorry to hear that you had a hard time using the software.


```

**Match**:
```
Paddle acts as a reseller of this product so for this matter, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist AJ with the issue described below.

- Customer Email: ajjenkinsmusic@gmail.com
- Order Number: 14267032


* * *
_**Original Email:**_
**AJ Jenkins**Yesterday 06:37
Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.

* * *

Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

AJ Jenkins, Apr 29, 06:37 BST

Your software does not work for me. Tried many YouTube videos and even instructions on your site. The software would not pick up audio from the software. I like a refund please.
```

---

### Ticket 61432 (line 1842, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

QBSD Enterprise Accounts, May 21, 2020, 2:41:52 PM GMT 1

Hi Team



Is there anything to renew or upgrade on this license? Customer is asking for a quote





Many thanks,

Evelina

![http://ftp.qbssoftware.com/Public/Banners/QBSD%20Logo(sign).png](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![Facebook](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![Twitter](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![LinkedIn](https://help.paddle.com/attachments/token/bWVym0Q4zO3Ziya7jsP2lBwvw/?name=image004.png)

![YouTube](https://help.paddle.com/attachments/token/W6Hj0Y3bDV6UNn8rexuwV4nHp/?name=image005.png)

Account Manager

| +44 (0)  20 8733 7136   |

evelina@qbsd.co.uk

**_We deliver_**

| +44 (0)  20 8733 7110   |

www.qbsdistribution.com

![http://ftp.qbssoftware.com/Public/Banners/nitrobanner.png](https://help.paddle.com/attachments/token/vNam5VheGPZ9Tcr0FalYKbOd3/?name=image006.png)

**From:** Paddle [mailto:help@paddle.com]
**Sent:** 05 June 2019 12:05
**To:** Purchases <purchases@qbs.co.uk>
**Subject:** Your Instant + Advanced Features Paddle.com Order POR233007-2



**This email originated outside of QBS Software Ltd. Please help keep our organization and  partners safe. It's up to us; think before you click.**

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**Instant + Advanced Features**

**shinywhitebox ltd**



**License Key**

BEE48F06-F273638B-A9BA2972-9D8FCCA6-6CED0B10



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![](http://ea.pstmrk.it/open/djJfMjAxOTA2MDVfMjczMDdfNTA0MTNfbG9ja2VyXzlmZjI4Nzg1LTY4ZDQtNGQ4NC1iOTAyLTgwNGVhMzBkMzlkOF9wdXJjaGFzZXNAcWJzc29mdHdhcmUuY29tXyJQYWRkbGUiIDxoZWxwQHBhZGRsZS5jb20 X1lvdXIgSW5zdGFudCArIEFkdmFuY2VkIEZlYXR1cmVzIFBhZGRsZS5jb20gT3JkZXI=)

--------------------------------
```

**Pre**:
```
Subject: RE: Your Instant + Advanced Features Paddle.com Order POR233007-2 / PON2927822

Noel Bryan Sison, May 22, 2020, 5:13:37 AM GMT 1

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: enterprise.accounts@qbsd.co.uk


* * *
_**Original Email:**_
**QBSD Enterprise Accounts**Yesterday 14:41
Hi Team
Is there anything to renew or upgrade on this license? Customer is asking for a quote
Many thanks,
Evelina

![](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![](https://help.paddle.com/attachments/token/bWVym0Q4zO3Ziya7jsP2lBwvw/?name=image004.png)

![](https://help.paddle.com/attachments/token/W6Hj0Y3bDV6UNn8rexuwV4nHp/?name=image005.png)

Account Manager

| +44 (0)  20 8733 7136   |

evelina@qbsd.co.uk

**_We deliver_**

| +44 (0)  20 8733 7110   |

www.qbsdistribution.com

 ![](https://help.paddle.com/attachments/token/vNam5VheGPZ9Tcr0FalYKbOd3/?name=image006.png)
**From:** Paddle [mailto:help@paddle.com]
**Sent:** 05 June 2019 12:05
**To:** Purchases <purchases@qbs.co.uk>
**Subject:** Your Instant + Advanced Features Paddle.com Order POR233007-2
**This email originated outside of QBS Software Ltd. Please help keep our organization and  partners safe. It's up to us; think before you click.**

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**Instant + Advanced Features**

**shinywhitebox ltd**

**License Key**

BEE48F06-F273638B-A9BA2972-9D8FCCA6-6CED0B10

**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!



* * *

Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

QBSD Enterprise Accounts, May 21, 2020, 2:41:52 PM GMT 1

Hi Team



Is there anything to renew or upgrade on this license? Customer is asking for a quote





Many thanks,

Evelina

![http://ftp.qbssoftware.com/Public/Banners/QBSD%20Logo(sign).png](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![Facebook](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![Twitter](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![LinkedIn](https://help.paddle.com/attachments/token/bWVym0Q4zO3Ziya7jsP2lBwvw/?name=image004.png)

![YouTube](https://help.paddle.com/attachments/token/W6Hj0Y3bDV6UNn8rexuwV4nHp/?name=image005.png)

Account Manager

| +44 (0)  20 8733 7136   |

evelina@qbsd.co.uk

**_We deliver_**

| +44 (0)  20 8733 7110   |

www.qbsdistribution.com

![http://ftp.qbssoftware.com/Public/Banners/nitrobanner.png](https://help.paddle.com/attachments/token/vNam5VheGPZ9Tcr0FalYKbOd3/?name=image006.png)

**From:** Paddle [mailto:help@paddle.com]
**Sent:** 05 June 2019 12:05
**To:** Purchases <purchases@qbs.co.uk>
**Subject:** Your Instant + Advanced Features Paddle.com Order POR233007-2



**This email originated outside of QBS Software Ltd. Please help keep our organization and  partners safe. It's up to us; think before you click.**

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**Instant + Advanced Features**

**shinywhitebox ltd**



**License Key**

BEE48F06-F273638B-A9BA2972-9D8FCCA6-6CED0B10



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![](http://ea.pstmrk.it/open/djJfMjAxOTA2MDVfMjczMDdfNTA0MTNfbG9ja2VyXzlmZjI4Nzg1LTY4ZDQtNGQ4NC1iOTAyLTgwNGVhMzBkMzlkOF9wdXJjaGFzZXNAcWJzc29mdHdhcmUuY29tXyJQYWRkbGUiIDxoZWxwQHBhZGRsZS5jb20 X1lvdXIgSW5zdGFudCArIEFkdmFuY2VkIEZlYXR1cmVzIFBhZGRsZS5jb20gT3JkZXI=)

--------------------------------
This email is a service from Paddle.









[3Q729R-QRQL]
```

---

### Ticket 61446 (line 1852, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Kelly Willoughby, May 23, 2020, 11:32:03 PM GMT 1

This is the third (3rd) iShowU app that I've purchased since Thursday of last week.
Neither of the first 2 License numbers allowed me to open and use them! I've

had no communications from you since last Thursday. I have projects that I need to

 finish! So today I purchased the iShowU Advanced Featured version.It is recording

a video that deliberately cannot be viewed as the clear image  recorded! As I previously

stated I've owned and worked with iShowU since 2016 or 2017 and was very satisfied

with it.PLEASE HELP ME TO ACTIVATE this app to open and work properly.
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Sarah Jane Alcoseba, May 26, 2020, 11:29:47 AM GMT 1

Hi Kelly,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Kelly with the issue described below.

- Customer Email: kellywilloughby87@gmail.com
- Order Number: 14865152 / 14809899

* * *
_**Original Email:**_
**Kelly Willoughby**Saturday 23:32
This is the third (3rd) iShowU app that I've purchased since Thursday of last week.
Neither of the first 2 License numbers allowed me to open and use them! I've
had no communications from you since last Thursday. I have projects that I need to
 finish! So today I purchased the iShowU Advanced Featured version.It is recording
a video that deliberately cannot be viewed as the clear image  recorded! As I previously
stated I've owned and worked with iShowU since 2016 or 2017 and was very satisfied
with it.PLEASE HELP ME TO ACTIVATE this app to open and work properly.

* * *


Kind regards,
Sarah

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Kelly Willoughby, May 23, 2020, 11:32:03 PM GMT 1

This is the third (3rd) iShowU app that I've purchased since Thursday of last week.
Neither of the first 2 License numbers allowed me to open and use them! I've

had no communications from you since last Thursday. I have projects that I need to

 finish! So today I purchased the iShowU Advanced Featured version.It is recording

a video that deliberately cannot be viewed as the clear image  recorded! As I previously

stated I've owned and worked with iShowU since 2016 or 2017 and was very satisfied

with it.PLEASE HELP ME TO ACTIVATE this app to open and work properly.
```

---

### Ticket 61455 (line 1856, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Joshua Martin, May 26, 2020, 10:40:04 AM GMT 1

There isn't much to show in a screen shot. I opened the software on my user account and it works. When I tried to open it in my wife's user account it asked for the product key again. When I insert my info email and key it says that the key is not valid. So bottom line is the software works in my user account, but I need it to work in my wife's account. If the software is account bound (single user) and not computer bound (all users) I would like to have a new key issued so I can put it on my wife's account, and the then you can void my other key.



Thank you

Joshua Martin

----------------------------------------------

Noel Bryan Sison, May 22, 2020, 3:15:52 AM GMT 1

Hi Joshua,

Thanks for getting in touch.

Can you please send us the screenshot of the error that you encounter?

Looking forward to your response.

Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Joshua Martin, May 21, 2020, 10:34:39 AM GMT 1

I was purchasing this software for my wife's use and I opened it in my user profile on our MAC. When my wife logged in, the software asked for activation key again and it won't accept my key. Is this because I did this on my user account already? If so I would like to have my license moved to my wife's user account. I still want the software just don't need 2 licences. Please advise and assist.


Thank you very much
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Garri Luz, May 26, 2020, 11:49:53 PM GMT 1

Hi Joshua,

Thank you for reverting back to us.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow us to refer you directly to the seller who is bcc'd here. We have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Joshua with the issue described below.

- Customer Email: josh.k.martin@gmail.com
- Order Number: 14808864


* * *
_**Original Email:**_

I was purchasing this software for my wife's use and I opened it in my user profile on our MAC. When my wife logged in, the software asked for activation key again and it won't accept my key. Is this because I did this on my user account already? If so I would like to have my license moved to my wife's user account. I still want the software just don't need 2 licences. Please advise and assist.

_I opened the software on my user account and it works. When I tried to open it in my wife's user account it asked for the product key again. When I insert my info email and key it says that the key is not valid. So bottom line is the software works in my user account, but I need it to work in my wife's account. If the software is account bound (single user) and not computer bound (all users) I would like to have a new key issued so I can put it on my wife's account, and the then you can void my other key._




* * *


Kind Regards,

Garri

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Joshua Martin, May 26, 2020, 10:40:04 AM GMT 1

There isn't much to show in a screen shot. I opened the software on my user account and it works. When I tried to open it in my wife's user account it asked for the product key again. When I insert my info email and key it says that the key is not valid. So bottom line is the software works in my user account, but I need it to work in my wife's account. If the software is account bound (single user) and not computer bound (all users) I would like to have a new key issued so I can put it on my wife's account, and the then you can void my other key.



Thank you

Joshua Martin

----------------------------------------------

Noel Bryan Sison, May 22, 2020, 3:15:52 AM GMT 1

Hi Joshua,

Thanks for getting in touch.

Can you please send us the screenshot of the error that you encounter?

Looking forward to your response.

Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Joshua Martin, May 21, 2020, 10:34:39 AM GMT 1

I was purchasing this software for my wife's use and I opened it in my user profile on our MAC. When my wife logged in, the software asked for activation key again and it won't accept my key. Is this because I did this on my user account already? If so I would like to have my license moved to my wife's user account. I still want the software just don't need 2 licences. Please advise and assist.


Thank you very much
```

---

### Ticket 61463 (line 1861, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
--------------------------------
```

**Pre**:
```
Noel Bryan Sison, Jun 6, 2020, 1:51:42 AM GMT 1

Dear Partner,

Please see the email that we sent to you previously:
====================================================================
**Noel Bryan Sison**May 22 05:13(assign)
Hi there,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: enterprise.accounts@qbsd.co.uk


* * *
_**Original Email:**_
**QBSD Enterprise Accounts**Yesterday 14:41
Hi Team
Is there anything to renew or upgrade on this license? Customer is asking for a quote
Many thanks,
Evelina

![](https://help.paddle.com/attachments/token/TFfMFSPS9mqvXwd8V8yfUzNrh/?name=image001.png)

**Evelina Plonyte**

![](https://help.paddle.com/attachments/token/NVEYOv86Xuw4gGvoUsBHIYr6A/?name=image002.png)

![](https://help.paddle.com/attachments/token/V8BtRgr2h79Ivu6E1dBO1Qe1x/?name=image003.png)

![](https://help.paddle.com/attachments/token/bWVym0Q4zO3Ziya7jsP2lBwvw/?name=image004.png)

![](https://help.paddle.com/attachments/token/W6Hj0Y3bDV6UNn8rexuwV4nHp/?name=image005.png)

Account Manager

| +44 (0)  20 8733 7136   |

evelina@qbsd.co.uk

**_We deliver_**

| +44 (0)  20 8733 7110   |

www.qbsdistribution.com

 ![](https://help.paddle.com/attachments/token/vNam5VheGPZ9Tcr0FalYKbOd3/?name=image006.png)
**From:** Paddle [mailto:help@paddle.com]
**Sent:** 05 June 2019 12:05
**To:** Purchases <purchases@qbs.co.uk>
**Subject:** Your Instant + Advanced Features Paddle.com Order POR233007-2
**This email originated outside of QBS Software Ltd. Please help keep our organization and  partners safe. It's up to us; think before you click.**

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**Instant + Advanced Features**

**shinywhitebox ltd**

**License Key**

BEE48F06-F273638B-A9BA2972-9D8FCCA6-6CED0B10

**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

====================================================================


Kind Regards,
Bryan

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


--------------------------------
This email is a service from Paddle.









[22ZLM7-KXDR]
```

---

### Ticket 61491 (line 1878, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Allyssa Jones, Jun 3, 2020, 9:22:45 PM GMT 1

Hello!


I appreciate the quick response! I am a little confused- I was asking about iShowU Instant advanced features, which has a different license key. You sent me the link and key for iShowU Studio 2. Screenshots of each product with license key are


 attached. Please advise?




Allyssa
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Maridom Berdon, Jun 4, 2020, 9:05:44 AM GMT 1

Hi Allyssa,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Allyssa with the issue described below.

- Customer Email: allyssa@jonescnc.com
- Order Number: 15078977


* * *
_**Original Email:**_

**Allyssa Jones**Tuesday 01:46
The download button is missing from my advanced features purchase page.


**Allyssa Jones**Yesterday 21:22
Hello!

I appreciate the quick response! I am a little confused- I was asking about iShowU Instant advanced features, which has a different license key. You sent me the link and key for iShowU Studio 2. Screenshots of each product with license key are
 ![](https://help.paddle.com/attachments/token/iWEbTci2A4ae31GU4DzCTEAOd/?name=Instant.png) ![](https://help.paddle.com/attachments/token/Bi67Kz4cRHdSxcwOYqM5Hz5oS/?name=Studio 2.png) ![](https://help.paddle.com/attachments/token/QF3E59FF0mKvEnnkhm3XgRYuB/?name=Instant advanced features.png)
 attached. Please advise?

Thank you,
Allyssa

* * *

Kind regards,
Dom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Allyssa Jones, Jun 3, 2020, 9:22:45 PM GMT 1

Hello!


I appreciate the quick response! I am a little confused- I was asking about iShowU Instant advanced features, which has a different license key. You sent me the link and key for iShowU Studio 2. Screenshots of each product with license key are


 attached. Please advise?




Allyssa
```

---

### Ticket 61494 (line 1880, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Daniel Bertolino, Jun 2, 2020, 6:58:01 PM GMT 1

I can not activate the licence!!!!






> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627

----------------------------------------------

Daniel Bertolino, Jun 2, 2020, 6:33:30 PM GMT 1

I have just tried with FaceTime it is not working.

For daniel.bertolino@vialemonde.qc.ca





Any advice?









> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Charleen Gecoso, Jun 4, 2020, 6:00:10 PM GMT 1

Hi Daniel,

Thanks for getting in touch.

I've looked into this for you and it appears you were able to activate the license.

I'm sorry to learn about the issue you are having with Facetime. 
```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Daniel with the issue described below.

- Customer Email: daniel.bertolino@vialemonde.qc.ca
- Order Number: 15093906

* * *
_**Original Email:**_

I can not activate the licence!!!!


> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627


I have just tried with FaceTime it is not working.
For daniel.bertolino@vialemonde.qc.ca

Any advice?

* * *

Kind Regards,
Charleen

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Daniel Bertolino, Jun 2, 2020, 6:58:01 PM GMT 1

I can not activate the licence!!!!






> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627

----------------------------------------------

Daniel Bertolino, Jun 2, 2020, 6:33:30 PM GMT 1

I have just tried with FaceTime it is not working.

For daniel.bertolino@vialemonde.qc.ca





Any advice?









> Le 2 juin 2020 à 13:09, Paddle <help@paddle.com> a écrit :
>
>
> 5B901FE0-1C70BEBD-FF51DC32-C299D07F-6212B627

--------------------------------
This email is a service from Paddle.









[8DVKQE-VDZ5]
```

---

### Ticket 61506 (line 1889, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

HQLin, Jun 6, 2020, 2:21:13 AM GMT 1





 ![](https://mail-online.nosdn.127.net/smad65d70f52ecda09f8c3746745b99d70.jpg)
HQLin

hqlin2012@163.com

签名由网易邮箱大师定制

 I have purchased Advanced Features .

Attachment(s):
截屏2020-06-06 上午9.15.50.png - https://help.paddle.com/attachments/token/GPhsksGq42IoW3vxmcDbJ7Nal/?name=%E6%88%AA%E5%B1%8F2020-06-06+%E4%B8%8A%E5%8D%889.15.50.png

--------------------------------
```

**Pre**:
```
Subject: can't remove watermark

Camille Jean, Jun 8, 2020, 12:09:25 AM GMT 1

Dearest Qinglin,

Thank you for your email. We are hoping that you're doing fine despite the global situation.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Qinglin with the issue described below.

- Customer Email: hqlin2012@163.com
- Order Number: 14144451

* * *
_**Original Email:**_

_**HQLin **Saturday 02:21_

 _![](https://mail-online.nosdn.127.net/smad65d70f52ecda09f8c3746745b99d70.jpg)_ _HQLin_
_hqlin2012@163.com_

_签名由 网易邮箱大师 定制_

_I have purchased Advanced Features ._

_can't remove watermark_

* * *
Have a marvelous day and stay safe!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

HQLin, Jun 6, 2020, 2:21:13 AM GMT 1





 ![](https://mail-online.nosdn.127.net/smad65d70f52ecda09f8c3746745b99d70.jpg)
HQLin

hqlin2012@163.com

签名由网易邮箱大师定制

 I have purchased Advanced Features .

Attachment(s):
截屏2020-06-06 上午9.15.50.png - https://help.paddle.com/attachments/token/GPhsksGq42IoW3vxmcDbJ7Nal/?name=%E6%88%AA%E5%B1%8F2020-06-06+%E4%B8%8A%E5%8D%889.15.50.png

--------------------------------
This email is a service from Paddle.









[XZ4PKG-LL0K]
```

---

### Ticket 61544 (line 1907, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Mike Bobadilla, Jun 12, 2020, 11:09:19 PM GMT 1

Hi,


Can I have a refund please? I have been using it just isn't working for me. The software works fine, I just am going to go in a different direction.




Mike
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jollie Eugenio, Jun 14, 2020, 11:24:24 AM GMT 1

Hi Mike,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: mike.c.bobadilla@gmail.com
- Order Number: 14910552


* * *
**Customer's message:**

**Mike Bobadilla **Friday 23:09

Hi,

Can I have a refund please? I have been using it just isn't working for me. The software works fine, I just am going to go in a different direction.

Thanks,
Mike

* * *

Kind regards,
Jollie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Mike Bobadilla, Jun 12, 2020, 11:09:19 PM GMT 1

Hi,


Can I have a refund please? I have been using it just isn't working for me. The software works fine, I just am going to go in a different direction.




Mike
```

---

### Ticket 61582 (line 1928, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Allan Gildea, Jun 21, 2020, 8:37 PM GMT 1

Hi guys, please can I refund for my product.



Thanks,



Allan



Allan Gildea
(+44) 7754 391 292



Video & Motion Graphics :

www.allangildea.com



Voice Over :

www.allangildeavoice.com
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Elie Tario, Jun 23, 2020, 5:02 PM GMT 1

Hi Allan,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: allangildea@rocketmail.com
- Order Number: **15502944**

* * *
**Customer's message:**

**Allan Gildea **Sunday 20:37

Hi guys, please can I refund for my product.

Thanks,

Allan

Allan Gildea
(+44) 7754 391 292


Video & Motion Graphics :
www.allangildea.com

Voice Over :
www.allangildeavoice.com

* * *

Kind Regards,
Elie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Allan Gildea, Jun 21, 2020, 8:37 PM GMT 1

Hi guys, please can I refund for my product.



Thanks,



Allan



Allan Gildea
(+44) 7754 391 292



Video & Motion Graphics :

www.allangildea.com



Voice Over :

www.allangildeavoice.com
```

---

### Ticket 61585 (line 1931, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Dexter Baptiste, Jun 22, 2020, 12:57 AM GMT 1

The basic key works, but the advance features key does not?



Dexter Baptiste
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Katrina Boticario, Jun 23, 2020, 11:55 PM GMT 1

Hi Dexter,

Thank you for getting in touch.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Dexter with the issue described below.

- Customer Email: dexter25@msn.com
- Order Number: 15506201


* * *
**Customer's message:**

**Dexter Baptiste**
Yesterday 00:57
The basic key works, but the advance features key does not?


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Dexter Baptiste, Jun 22, 2020, 12:57 AM GMT 1

The basic key works, but the advance features key does not?



Dexter Baptiste
```

---

### Ticket 61589 (line 1935, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Ivanix F, Jun 24, 2020, 8:35 AM GMT 1

Hi, yes it says that version needs a higher os version.


Ivan FERNANDEZ
```

**Pre**:
```
Subject: RE: Your iShowU Instant Paddle.com Order

Grace Mayo, Jun 24, 2020, 1:54 PM GMT 1

Hi Ivanix,

Thanks for your reply.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works, please allow me to refer you directly to the seller who is Bcc'd here.

I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Ivanix with the issue described below.

- Customer Email: flipvan@hotmail.com
- Order Number: 5949272

* * *
**Original Email:**

**Ivanix F **Today 02:26

Hi, I need to install the software in macOS High Sierra 10.13.6

**Ivanix F **Today 08:35

Hi, yes it says that version needs a higher os version.

* * *

Kind Regards,
Grace

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Ivanix F, Jun 24, 2020, 8:35 AM GMT 1

Hi, yes it says that version needs a higher os version.


Ivan FERNANDEZ
```

---

### Ticket 61605 (line 1946, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Edson Sean, Jun 26, 2020, 2:31 PM GMT 1

Good morning. I just downloaded the ishowu app for my mac but realized its not compatible with my version of mac OS (10.10.5) Is there a version I can use? If not hwo do I get a refund? Thank you for your time
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

June Jay Malaras, Jun 28, 2020, 8:07 AM GMT 1

Hi Edson,

Thank you for your email and I'm sorry to hear about what happened. I also understand that this is also the reason you consider requesting a refund.

A gentle reminder that Paddle only offers limited support (e-commerce and checkout process), so we forward this to the seller (shinywhitebox ltd) for further technical assistance with the product.

However, if you still wish to proceed with the refund request, please be informed that 
```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: edsonsean01@gmail.com
- Order Number: 15610467


* * *
**Customer's message:**

**Edson Sean**Friday 14:31
Good morning. I just downloaded the ishowu app for my mac but realized its not compatible with my version of mac OS (10.10.5) Is there a version I can use? If not hwo do I get a refund? Thank you for your time

* * *



Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Edson Sean, Jun 26, 2020, 2:31 PM GMT 1

Good morning. I just downloaded the ishowu app for my mac but realized its not compatible with my version of mac OS (10.10.5) Is there a version I can use? If not hwo do I get a refund? Thank you for your time
```

---

### Ticket 61660 (line 1975, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Elie Tario, Jul 14, 2020, 12:46 AM GMT 1

Hi Michal,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Michal with the issue described below.

- Customer Email: kekommi@yahoo.com
- Order Number: **16081639**

* * *
_**Original Email:**_

**Michal Strauss **Saturday 17:39
How do I record in video the internal mic of the computer?

* * *


Elie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

---

### Ticket 61660 (line 1975, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

**Pre**:
```
Michal Strauss, Jul 16, 2020, 2:30 PM GMT 1

Hi,



I purchased IShowYou on Sunday and still don't know how to make it record from the internal audio of the computer, unaffected by external noise. Is there a manual? or someone I can speak to by phone to help me out?

----------------------------------------------

Elie Tario, Jul 14, 2020, 12:46 AM GMT 1

Hi Michal,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Michal with the issue described below.

- Customer Email: kekommi@yahoo.com
- Order Number: **16081639**

* * *
_**Original Email:**_

**Michal Strauss **Saturday 17:39
How do I record in video the internal mic of the computer?

* * *


Elie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

---

### Ticket 61660 (line 1975, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Michal Strauss, Jul 16, 2020, 2:30 PM GMT 1

Hi,



I purchased IShowYou on Sunday and still don't know how to make it record from the internal audio of the computer, unaffected by external noise. Is there a manual? or someone I can speak to by phone to help me out?

----------------------------------------------

Elie Tario, Jul 14, 2020, 12:46 AM GMT 1

Hi Michal,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Michal with the issue described below.

- Customer Email: kekommi@yahoo.com
- Order Number: **16081639**

* * *
_**Original Email:**_

**Michal Strauss **Saturday 17:39
How do I record in video the internal mic of the computer?

* * *


Elie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

**Pre**:
```
Jill Cuaresma, Jul 18, 2020, 1:59 AM GMT 1

Dear Michal,

Thank you for your response.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works so we have forwarded your e-mail to the vendor support team who will be better able to address your concern.

Generally, 3-5 business days are required to receive a response from the provider. However, I understand the urgency of your concern so I have checked on the vendor's website and found the below resources that might be of some help:

**Legacy Docs**

- iShowU Studio Manual
- iShowU HD Manual
- iShowU Manual

https://support.shinywhitebox.com/hc/en-us

Alternatively, you can also submit a support request to https://support.shinywhitebox.com/hc/en-us/requests/new, they may be able to provide a quicker response here.

Nonetheless, if there is no response received within the deadline, you can be sure that we will make the necessary follow-ups.

Thank you for your patience and understanding.

Kind regards,
Jill

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Michal Strauss, Jul 16, 2020, 2:30 PM GMT 1

Hi,



I purchased IShowYou on Sunday and still don't know how to make it record from the internal audio of the computer, unaffected by external noise. Is there a manual? or someone I can speak to by phone to help me out?

----------------------------------------------

Elie Tario, Jul 14, 2020, 12:46 AM GMT 1

Hi Michal,

Thank you for your email.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Michal with the issue described below.

- Customer Email: kekommi@yahoo.com
- Order Number: **16081639**

* * *
_**Original Email:**_

**Michal Strauss **Saturday 17:39
How do I record in video the internal mic of the computer?

* * *


Elie

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Michal Strauss, Jul 11, 2020, 5:39 PM GMT 1

How do I record in video the internal mic of the computer?
```

---

### Ticket 61688 (line 1988, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Gemma De Mesa, Jul 19, 2020, 3:07 AM GMT 1

Hi BallAxX33,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist BallAxX33 with the issue described below.

- Customer Email: aschmotzer11@gmail.com
- Order Number: 16217533


* * *
_**Original Email:**_

**BallAxX33 XD**Thursday 19:33
Hello,

I am very frustrated and wanted some help, how do I reset back to the factory settings for this program?  When I first recorded I didn’t get any feedback or echo but now I can’t seem to capture audio on my computer without getting this horrible echo when I am playing a video to talk over.

I also paid for the Advanced version but when I attempt to access it keeps asking for additional money and will not accept my code.  Please help and thank you in advance.
```

---

### Ticket 61733 (line 2012, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Dave Kimble, Jul 28, 2020, 7:34 AM GMT 1

This is a follow-up to your previous request #705888 "Re: Your order: iShowU Instant"

Hi,

It's been a week and this hasn't been solved. I have a project with a time crunch so I had to use a different tool.

Can you please cancel my order ?

Thanks,

Dave

--------------------------------
```

**Pre**:
```
Grace Mayo, Jul 30, 2020, 11:40 AM GMT 1

Hi Dave,

We appreciate your follow up message.

Sorry to hear that you haven't heard back yet from the seller.

I understand that you have decided to get a refund because the product did not work. 
```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works and for this product, we also abide by the seller's refund policies.

The seller who's already looped in on this email thread (Bcc'd) will either contact you directly or respond to this email thread.

* * *
Hi Partner (shinywhitebox ltd),

We would appreciate a reply to Dave's query since July 23rd.

**Dave Kimble **Tuesday 07:34

Hi,
It's been a week and this hasn't been solved. I have a project with a time crunch so I had to use a different tool.

Can you please cancel my order ?

Thanks,
Dave

* * *
**Original email:**

**Charleen Gecoso Jul 23 23:15**

**Hi Dave,

Thanks for getting in touch.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

I'm sorry to learn about the issue you are having.

Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Dave with the issue described below.

- Customer Email: boulder.kimbles@gmail.com
- Order Number: 16334131**


* * *
**_Original Email:_

I can't seem to be able to have it output an mp3. I have a large amount of audio I need captured as mp3 (the devices that will use the audio don't support mp4).

Is this a preference option I can set?

Thanks,
Dave**


* * *

Kind Regards,
Grace

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Dave Kimble, Jul 28, 2020, 7:34 AM GMT 1

This is a follow-up to your previous request #705888 "Re: Your order: iShowU Instant"

Hi,

It's been a week and this hasn't been solved. I have a project with a time crunch so I had to use a different tool.

Can you please cancel my order ?

Thanks,

Dave

--------------------------------
This email is a service from Paddle.









[XZVMD0-G6ZQ]
```

---

### Ticket 61756 (line 2028, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

**Pre**:
```
Subject: Re: Your iShowU Studio 2 Paddle.com Order

Katrina Boticario, Aug 2, 2020, 10:07 PM GMT 1

Hi Rachel,

Thank you for getting in touch.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Rachel with the issue described below.

- Customer Email: rachel_bruce@hotmail.co.uk
- Order Number: 16565158


* * *
**Customer's message:**

**Rachel Bruce**
Friday 15:01
Hi there

I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.

Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

---

### Ticket 61756 (line 2028, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

**Pre**:
```
Gemma De Mesa, Aug 8, 2020, 8:44 AM GMT 1

Dear Rachel,

Good day! This is a follow up to your previous request.

The vendor has responded. I've copied it below in case you missed it.

--------------------------------------------------------------------------

**Neil Clayton, Aug 3, 2020, 10:45 AM GMT 12:**
Sure. Can do. This is done.

Best Regards,
Neil Clayton
shinywhitebox ltd

--------------------------------------------------------------------------

the vendor has processed a refund, kindly allow 3-5 business days for the refund to post on your account depending on your bank's processing time.

If there is anything else that I can further assist, please feel free to send us a message and I'll be happy to help you.

Take care and stay healthy and safe.

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Katrina Boticario, Aug 2, 2020, 10:07 PM GMT 1

Hi Rachel,

Thank you for getting in touch.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Rachel with the issue described below.

- Customer Email: rachel_bruce@hotmail.co.uk
- Order Number: 16565158


* * *
**Customer's message:**

**Rachel Bruce**
Friday 15:01
Hi there

I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.

Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

---

### Ticket 61756 (line 2028, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

**Pre**:
```
Gemma De Mesa, Aug 8, 2020, 8:48 AM GMT 1

Dear Rachel,

Good day! This is a follow up to your previous request.

The vendor has responded. I've copied it below in case you missed it.

--------------------------------------------------------------------------


**_Neil Clayton, Aug 3, 2020, 10:45 AM GMT 12:_**

**_Sure. Can do. This is done._**

**_Best Regards,_**

**_Neil Clayton
shinywhitebox ltd_**


--------------------------------------------------------------------------

the vendor has processed a refund, kindly allow 3-5 business days for the refund to post on your account depending on your bank's processing time.

If there is anything else that I can further assist, please feel free to send us a message and I'll be happy to help you.

Take care and stay healthy and safe.

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Gemma De Mesa, Aug 8, 2020, 8:44 AM GMT 1

Dear Rachel,

Good day! This is a follow up to your previous request.

The vendor has responded. I've copied it below in case you missed it.

--------------------------------------------------------------------------

**Neil Clayton, Aug 3, 2020, 10:45 AM GMT 12:**
Sure. Can do. This is done.

Best Regards,
Neil Clayton
shinywhitebox ltd

--------------------------------------------------------------------------

the vendor has processed a refund, kindly allow 3-5 business days for the refund to post on your account depending on your bank's processing time.

If there is anything else that I can further assist, please feel free to send us a message and I'll be happy to help you.

Take care and stay healthy and safe.

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Katrina Boticario, Aug 2, 2020, 10:07 PM GMT 1

Hi Rachel,

Thank you for getting in touch.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Rachel with the issue described below.

- Customer Email: rachel_bruce@hotmail.co.uk
- Order Number: 16565158


* * *
**Customer's message:**

**Rachel Bruce**
Friday 15:01
Hi there

I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.

Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.


* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Rachel Bruce, Jul 31, 2020, 3:01 PM GMT 1

Hi there



I downloaded this as I needed to export pro res 422, not settings however let me change the frame rate which I need to be 25 rather than 30. I will have to use the ishowu instant instead so I have deactivated my license for studio2.



Am I able to get a refund on this product as I cannot use it? I exported one video to test but it’s not going to be suitable for what I need it for.




Rachel x
```

---

### Ticket 61774 (line 2040, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Empyreanrule, Aug 7, 2020, 2:44 AM GMT 1

Hi June,



What you said is interesting and leads to 2 questions:



> 1) How many devices can a license key be associated with?
>
>
>
> 2) How many devices is my license key currently associated with?
>
>
>
> 3) How do I self update which devices the key is associated with? I tend to upgrade my computers so it'll be great if I can do this myself.





Warmly,



Eli

----------------------------------------------

June Jay Malaras, Aug 5, 2020, 7:14 AM GMT 1

Hi Eli,

Thank you for getting in touch.

Upon checking, you have fully utilized the allowable usages of your license key.

No worries, I have reset the license activation key. You should now be able to activate your product.

Please let me k​now if you require further assistance.

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Empyreanrule, Aug 3, 2020, 7:42 AM GMT 1

Hello,

I own a desktop and a laptop. I'd like to install iShowU Instant on both my computers but it seems I can only register the license for 1 device?

Please help!

Thanks in advance =)
Eli

--------------------------------
```

**Pre**:
```
Subject: Activating License

Katrina Boticario, Aug 8, 2020, 11:08 PM GMT 1

Hi Eli,

Thank you for getting back to us, this is Katrina stepping in for June.

Please be reminded that you can use this key up to four (4) devices. Currently there's two successful activation for your iShowU Instant.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works so for your last question, please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help Empyreanrule with the issue described below.

- Customer Email: empyreanrule@gmail.com
- Order Number: 729281


* * *
**Customer's message:**

**Empyreanrule**
Yesterday 02:44
Hi June,

What you said is interesting and leads to 2 questions:


> 1) How many devices can a license key be associated with?
>
>
> 2) How many devices is my license key currently associated with?
>
>
> 3) How do I self update which devices the key is associated with? I tend to upgrade my computers so it'll be great if I can do this myself.

* * *

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Empyreanrule, Aug 7, 2020, 2:44 AM GMT 1

Hi June,



What you said is interesting and leads to 2 questions:



> 1) How many devices can a license key be associated with?
>
>
>
> 2) How many devices is my license key currently associated with?
>
>
>
> 3) How do I self update which devices the key is associated with? I tend to upgrade my computers so it'll be great if I can do this myself.





Warmly,



Eli

----------------------------------------------

June Jay Malaras, Aug 5, 2020, 7:14 AM GMT 1

Hi Eli,

Thank you for getting in touch.

Upon checking, you have fully utilized the allowable usages of your license key.

No worries, I have reset the license activation key. You should now be able to activate your product.

Please let me k​now if you require further assistance.

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Empyreanrule, Aug 3, 2020, 7:42 AM GMT 1

Hello,

I own a desktop and a laptop. I'd like to install iShowU Instant on both my computers but it seems I can only register the license for 1 device?

Please help!

Thanks in advance =)
Eli

--------------------------------
This email is a service from Paddle.









[KZV65K-WPDY]
```

---

### Ticket 61780 (line 2045, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Darren Yan, Aug 7, 2020, 2:43 PM GMT 1

 Hi:



It’s not working.  See video.



Please help.



Regards,

Darren

Attachment(s):
Screen Recording 2020-08-07 at 9.40.46 PM.mov - https://help.paddle.com/attachments/token/xH7FTxrDSkAbPFN3k526aLpth/?name=Screen Recording 2020-08-07 at 9.40.46 PM.mov

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Michelle Berdon, Aug 10, 2020, 7:26 AM GMT 1

Hi Darren,

Thank you for your email.

I'm sorry to hear that you're having issues using the software and that we're not able to get back to you sooner. We are currently receiving a really high volume of customer requests.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Darren with the issue described below.

- Customer Email: darren_yan@icloud.com
- Order Number: 16742313


* * *
_**Original Email:**_

**Darren Yan **Friday 14:43
Hi:

It’s not working.  See video.

Please help.

Regards,
Darren

* * *

If there's anything else I can help you with, please let me know.

I hope you have a lovely day.

Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Darren Yan, Aug 7, 2020, 2:43 PM GMT 1

 Hi:



It’s not working.  See video.



Please help.



Regards,

Darren

Attachment(s):
Screen Recording 2020-08-07 at 9.40.46 PM.mov - https://help.paddle.com/attachments/token/xH7FTxrDSkAbPFN3k526aLpth/?name=Screen Recording 2020-08-07 at 9.40.46 PM.mov

--------------------------------
This email is a service from Paddle.









[3Q4664-3Q7L]
```

---

### Ticket 61815 (line 2064, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Randy Corpuz, Aug 16, 2020, 2:10 AM GMT 1

I need the download link for the advanced features.



--

Randy Corpuz, Ph.D.

Assistant Professor

Department of Psychology and The Honors College

Director, The FINCH Lab

University of Massachusetts Boston

Office: M-4-262

P: 617.287.6369

UMB faculty webpage



**From:** Paddle <help@paddle.com>
**Date:** Saturday, August 15, 2020 at 6:00 PM
**To:** Randy Corpuz <Randy.Corpuz@umb.edu>
**Subject:** Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order



[EXTERNAL SENDER]

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

052AF34B-B9F7A0E2-909B5424-D08C7AE3-0EB52D6C



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9NtIQO5Osv91qYkVXPhlAf6Bwq2ldHIN_Gb06_9_VP7fXZzvPYHIKMrwU_jqyHCqBxL7iGuNQsz0ONry0VyHVtTa7WCLfPURSKyyndd_v4EN4T7-_nyeiV_sBwq4bcULWi1GTwcLjkfw7wZGA43jQA78VH9lzcsSGkAon8w2bqp5upZqEAIuRscVxiO5X-paUTeYOPOGE36PZhM3-6fVbMtEOjWTSPvo0sCjgEcLqwMrJBqwNtfC2d6mGsVRYwGOXreC_meG5oPqDXMRU8A_06lOk99cglytaRuqWzZL3rgNkkNcBwZG3esVdPNAsTY2UHPAu7vLPlX4hOPUJhMCYtDWVRge7d59eEinWux-jdwfLSaqJYTt6yNUQXly5792lCqaZc0hc3gWoK0Ia34cc-A)

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Jollie Eugenio, Aug 19, 2020, 7:35 AM GMT 1

Hi Randy,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Randy with the issue described below.

- Customer Email: randy.corpuz@umb.edu
- Order Number: 16943983


* * *
_**Original Email:**_

**Randy Corpuz **Sunday 02:10

I need the download link for the advanced features.

--
Randy Corpuz, Ph.D.
Assistant Professor
Department of Psychology and The Honors College
Director, The FINCH Lab
University of Massachusetts Boston
Office: M-4-262
P: 617.287.6369
UMB faculty webpage

* * *

Kind regards,
Jollie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Randy Corpuz, Aug 16, 2020, 2:10 AM GMT 1

I need the download link for the advanced features.



--

Randy Corpuz, Ph.D.

Assistant Professor

Department of Psychology and The Honors College

Director, The FINCH Lab

University of Massachusetts Boston

Office: M-4-262

P: 617.287.6369

UMB faculty webpage



**From:** Paddle <help@paddle.com>
**Date:** Saturday, August 15, 2020 at 6:00 PM
**To:** Randy Corpuz <Randy.Corpuz@umb.edu>
**Subject:** Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order



[EXTERNAL SENDER]

![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)

**Your Paddle Order**

![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

052AF34B-B9F7A0E2-909B5424-D08C7AE3-0EB52D6C



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9NtIQO5Osv91qYkVXPhlAf6Bwq2ldHIN_Gb06_9_VP7fXZzvPYHIKMrwU_jqyHCqBxL7iGuNQsz0ONry0VyHVtTa7WCLfPURSKyyndd_v4EN4T7-_nyeiV_sBwq4bcULWi1GTwcLjkfw7wZGA43jQA78VH9lzcsSGkAon8w2bqp5upZqEAIuRscVxiO5X-paUTeYOPOGE36PZhM3-6fVbMtEOjWTSPvo0sCjgEcLqwMrJBqwNtfC2d6mGsVRYwGOXreC_meG5oPqDXMRU8A_06lOk99cglytaRuqWzZL3rgNkkNcBwZG3esVdPNAsTY2UHPAu7vLPlX4hOPUJhMCYtDWVRge7d59eEinWux-jdwfLSaqJYTt6yNUQXly5792lCqaZc0hc3gWoK0Ia34cc-A)

--------------------------------
This email is a service from Paddle.









[WV6PL4-DRXZ]
```

---

### Ticket 61839 (line 2079, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Xtina Turner, Aug 22, 2020, 7:47 PM GMT 1

Hello!


I’ve purchased for iShowU Instant but it isn’t valid for my computer System (I have Mac OS 10.13.6), so the application doesn’t work. Is there some earlier version for my Mac (a MacBook Pro from late 2011)?





I had bought another older version with licensing ten years ago (iShowU HD Pro) but I can’t install sound drivers, so I can’t record the internal sound. Anyway iShowUAudioCapture doesn’t work.



Could you help me? How can I get the suitable drivers for my computer?





Thanks a lot,



Cristina Bustamante

--------------------------------
```

**Pre**:
```
Subject: #17127903

Gemma De Mesa, Aug 26, 2020, 2:22 AM GMT 1

Hi Cristina,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

my apologies as I have checked on the website it requires OS X 10.14.4 or later version. You can visit this link for reference.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Xtina with the issue described below.

- Customer Email: xtinaturner@hotmail.com
- Order Number: 1712790


* * *
_**Original Email:**_

**Xtina Turner**Saturday 19:47
Hello!

I’ve purchased for iShowU Instant but it isn’t valid for my computer System (I have Mac OS 10.13.6), so the application doesn’t work. Is there some earlier version for my Mac (a MacBook Pro from late 2011)?


I had bought another older version with licensing ten years ago (iShowU HD Pro) but I can’t install sound drivers, so I can’t record the internal sound. Anyway iShowUAudioCapture doesn’t work.

Could you help me? How can I get the suitable drivers for my computer?


Thanks a lot,

Cristina Bustamante

Kind Regards,
Gemma

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Xtina Turner, Aug 22, 2020, 7:47 PM GMT 1

Hello!


I’ve purchased for iShowU Instant but it isn’t valid for my computer System (I have Mac OS 10.13.6), so the application doesn’t work. Is there some earlier version for my Mac (a MacBook Pro from late 2011)?





I had bought another older version with licensing ten years ago (iShowU HD Pro) but I can’t install sound drivers, so I can’t record the internal sound. Anyway iShowUAudioCapture doesn’t work.



Could you help me? How can I get the suitable drivers for my computer?





Thanks a lot,



Cristina Bustamante

--------------------------------
This email is a service from Paddle.









[XZVZZX-ZR9K]
```

---

### Ticket 61925 (line 2109, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Mutant Worm, Sep 3, 2020, 8:11 GMT 1

Hi,


Unfortunately iShowU doesn’t do what I wanted it to. It’s because I can’t get **iShowU Audio Capture** installed despite hours of trying.



Recording my desktop was the purpose of my buy so it is useless to me. I had to record yesterday by putting a microphone next to my speakers and that’s nuts.



FYI: I had an old trial from a few years back so I couldn’t test it on my current OSX High Sierra.



All these fixes were useless to me: https://support.shinywhitebox.com/hc/en-us/articles/360011145851-iShowU-Audio-Capture-kext-install-problems



Is it possible for you to revoke my License Key and for me to get my money back?



Kind regards,



Frank Boxman





check out our animation against litter!

--------------------------------
```

**Pre**:
```
Subject: Re: Your order: iShowU Instant - iShowU Audio Capture not working

Tom Gesim, Sep 6, 2020, 15:36 GMT 1

Hi Frank,

Thank you for getting in touch, sorry to know about this if the software did not work the way you want it to work.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: frank@mutantworm.com
- Order Number:  17447504

* * *
**Customer's message:**

**Mutant Worm**Thursday 08:11
Hi,
Unfortunately iShowU doesn’t do what I wanted it to. It’s because I can’t get **iShowU Audio Capture** installed despite hours of trying.
Recording my desktop was the purpose of my buy so it is useless to me. I had to record yesterday by putting a microphone next to my speakers and that’s nuts.
FYI: I had an old trial from a few years back so I couldn’t test it on my current OSX High Sierra.
All these fixes were useless to me: https://support.shinywhitebox.com/hc/en-us/articles/360011145851-iShowU-Audio-Capture-kext-install-problems

Is it possible for you to revoke my License Key and for me to get my money back?

Kind regards,

Frank Boxman

* * *

Regards,
Tom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Mutant Worm, Sep 3, 2020, 8:11 GMT 1

Hi,


Unfortunately iShowU doesn’t do what I wanted it to. It’s because I can’t get **iShowU Audio Capture** installed despite hours of trying.



Recording my desktop was the purpose of my buy so it is useless to me. I had to record yesterday by putting a microphone next to my speakers and that’s nuts.



FYI: I had an old trial from a few years back so I couldn’t test it on my current OSX High Sierra.



All these fixes were useless to me: https://support.shinywhitebox.com/hc/en-us/articles/360011145851-iShowU-Audio-Capture-kext-install-problems



Is it possible for you to revoke my License Key and for me to get my money back?



Kind regards,



Frank Boxman





check out our animation against litter!

--------------------------------
This email is a service from Paddle.









[WV6V05-932D]
```

---

### Ticket 61952 (line 2123, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

kanina@mac.com, Sep 12, 2020, 16:46 GMT 1

Hello. 

I recently purchased IShowU. 

The first video that I created had video, but when I uploaded it both to Vimeo and my learning management system, the audio track wasn't working, i.e. there was no sound. 

This is a major problem. 

Please advise on what needs to be done to adjust the settings to fix this.

Thanks,

Kanina

--------------------------------
```

**Pre**:
```
Subject: No Sound In Youtube Upload

Jollie Eugenio, Sep 15, 2020, 4:39 GMT 1

Hi Kanina,

Thank you for your email.

I apologize for the delayed response as we have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern and for the issue that you've encountered with your purchase.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works, please allow me to refer you directly to the seller who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Kanina with the issue described below.

- Customer Email: kanina@mac.com
- Order Number: 17699170


* * *
_**Original Email:**_

**kanina@mac.com **Saturday 16:46

Hello.

I recently purchased IShowU.

The first video that I created had video, but when I uploaded it both to Vimeo and my learning management system, the audio track wasn't working, i.e. there was no sound.

This is a major problem.

Please advise on what needs to be done to adjust the settings to fix this.

Thanks,
Kanina

* * *

Kind regards,
Jollie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

kanina@mac.com, Sep 12, 2020, 16:46 GMT 1

Hello. 

I recently purchased IShowU. 

The first video that I created had video, but when I uploaded it both to Vimeo and my learning management system, the audio track wasn't working, i.e. there was no sound. 

This is a major problem. 

Please advise on what needs to be done to adjust the settings to fix this.

Thanks,

Kanina

--------------------------------
This email is a service from Paddle.









[446Y3Q-WGRD]
```

---

### Ticket 62096 (line 2206, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Maridom Berdon, Oct 19, 2020, 4:09 GMT 1

Hi Gerard,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gerard with the issue described below.

- Customer Email: glroche@gmail.com
- Order Number: 18144014


* * *
_**Original Email:**_
**Gerard Roche**Wednesday 08:18
I am looking at my Shiny White Box iShowYou Instant Advanced Features license key, but the download page for the app does not accept the number.  It’s very long and so I’ve tried several times with no luck.  I then tried retrieving my key to verify it and was sent a message from Paddle that I have NO order history with Shiny White Box.  This is ridiculous!
Gerard
```

---

### Ticket 63053 (line 2247, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Laurie Kain, Nov 5, 2020, 16:48 GMT

Hello,


I have a mac and your program is loaded on the  computer under my name and log in however, I need to allow another person on the same mac to access it without using my login. How do I do that?



--

Thanks,

Laurie Kain

Senior Digital Media Producer

BCI Communications, Inc.

Office: 970-375-4592

--------------------------------
```

**Pre**:
```
Subject: Using Program

Garri Luz, Nov 7, 2020, 16:44 GMT

Dear Laurie,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Laurie with the issue described below.

- Customer Email: lkain@bcimedia.com
- Order Number: 19276825


* * *
_**Original Email:**_

Help!!! I deactivated the license and cannot reactivate it.

_I have a mac and your program is loaded on the  computer under my name and log in however, I need to allow another person on the same mac to access it without using my login. How do I do that? _


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Laurie Kain, Nov 5, 2020, 16:48 GMT

Hello,


I have a mac and your program is loaded on the  computer under my name and log in however, I need to allow another person on the same mac to access it without using my login. How do I do that?



--

Thanks,

Laurie Kain

Senior Digital Media Producer

BCI Communications, Inc.

Office: 970-375-4592

--------------------------------
This email is a service from Paddle.









[22000O-EXZR]
```

---

### Ticket 63116 (line 2253, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

janiemerickel@gmail.com, Nov 7, 2020, 19:05 GMT

Hey I was charged twice, some wacky internet thing no doubt, (I did hit one of the 404 errors) but it looks like I have the product as this is the second email, and I see my credit card has been "charged" twice - can you do your magic and get one of them to fall off?  This one?  I'll use the license key on the first one I received.



Thank you!



Janie
```

**Pre**:
```
Subject: oops - charged twice - Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Michelle Berdon, Nov 9, 2020, 18:20 GMT

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: janiemerickel@gmail.com
- Order Number: 19648563


* * *
**Customer's message:**

**janiemerickel@gmail.com **Saturday 19:05
Hey I was charged twice, some wacky internet thing no doubt, (I did hit one of the 404 errors) but it looks like I have the product as this is the second email, and I see my credit card has been "charged" twice - can you do your magic and get one of them to fall off?  This one?  I'll use the license key on the first one I received.

Thank you!

Janie

* * *

Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

janiemerickel@gmail.com, Nov 7, 2020, 19:05 GMT

Hey I was charged twice, some wacky internet thing no doubt, (I did hit one of the 404 errors) but it looks like I have the product as this is the second email, and I see my credit card has been "charged" twice - can you do your magic and get one of them to fall off?  This one?  I'll use the license key on the first one I received.



Thank you!



Janie
```

---

### Ticket 63247 (line 2263, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 19128739

Hi Sabra,
Thank you for your inquiry.

```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.
Just a quick note for the developer - Please assist Sabra with the issue described below.

- Customer Email: jeff@sideroad.media
- Order Number: 19128739
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot: 
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: 
refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: 
i didn't

Paddle Bot: I see. Sorry about that.

Paddle Bot: Where are you seeing a charge from us?
[Button]Credit card | Paypal

Buyer: 
Credit card

Paddle Bot: What's the 
last 4 digits of the card
 used for the order?

Buyer: 
1028

Paddle Bot: And the transaction date (
Month-Day-Year
)?

Buyer: 
10/22/20

Paddle Bot: I need the purchase amount, please.

Buyer: 
26.42

Paddle Bot: Please verify your email address for this transaction, hint: j***@s***.media?

Buyer: 
jeff@sideroad.media

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on October 22nd 2020 for $26.42.

Paddle Bot: Would you like a refund issued for this?

Buyer: 
yes

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: 
yes. please use a different email address to reach me: sabra@sideroad.media

Paddle Bot: Sorry, I'm not sure how to handle that. Can you rephrase please? (remember I'm a bot, I understand simple responses better)

Paddle Bot: Would you like me to email them for you?

Buyer: 
yes. sabra@sideroad.media

Paddle Bot: Sorry, I'm not sure how to handle that. Can you try asking another way? (remember I'm a bot, I understand simple responses better)

Paddle Bot: Would you like me to email them for you?

Buyer: 
yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use jeff@sideroad.media?

Buyer: 
bo

Paddle Bot: Sorry, I didn't quite get that.

Paddle Bot: Should we use jeff@sideroad.media?

Buyer: 
no

Paddle Bot: What email should we use to contact you?

Buyer: 
sabra@sideroad.media
```

---

### Ticket 63569 (line 2299, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

gabecolors@gmail.com, Nov 20, 2020, 22:51 GMT

I really just bought this product because I was told it would get me the "SWB Audio Capture" replacement for iShowU for my Mac OBS audio purposes.
First, I installed it but nothing list SWB Audio is showing up in OBS or Audio controls.

Second, I can't login on your site.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri Luz, Nov 22, 2020, 21:48 GMT

Hi Gabriel,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Gabriel with the issue described below.

- Customer Email: gabecolors@gmail.com
- Order Number: 20066301


* * *
_**Original Email:**_

I really just bought this product because I was told it would get me the "SWB Audio Capture" replacement for iShowU for my Mac OBS audio purposes.
First, I installed it but nothing list SWB Audio is showing up in OBS or Audio controls.
Second, I can't login on your site.
thanks


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

gabecolors@gmail.com, Nov 20, 2020, 22:51 GMT

I really just bought this product because I was told it would get me the "SWB Audio Capture" replacement for iShowU for my Mac OBS audio purposes.
First, I installed it but nothing list SWB Audio is showing up in OBS or Audio controls.

Second, I can't login on your site.
```

---

### Ticket 64579 (line 2362, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Landon.Collis@demdaco.com, Dec 8, 2020, 17:12 GMT

iShowU Instant Advanced Features

Hello!

Yesterday I purchased a license for your product and I accidentally purchased two separate licenses but only need just one.  Can you please refund the license below as it was not necessary?  I have installed the other one purchased.

Thank you,

**LANDON COLLIS **| Photographer

5000 W. 134th Street Leawood, Kansas 66209 (webextlink://5000%20W.%20134th%20Street%20Leawood,%20Kansas%2066209)

c. 816.803.6068

o. 913.402.6800 x 443

DEMDACO.com



![signature_1456501422](cid:image001.png@01D6CD52.7B6F4370)







**From:** Paddle <help@paddle.com>
**Date:** Monday, December 7, 2020 at 3:01 PM
**To:** Landon Collis <Landon.Collis@demdaco.com>
**Subject:** Your Instant + Advanced Features Order



![Image removed by sender.](cid:~WRD0000.jpg)

**Your Paddle Order**

![Image removed by sender.](cid:~WRD0000.jpg)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

415F54CC-C8B65F2D-E5597807-AC0396A2-2BC0E330



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![Image removed by sender.](cid:~WRD0000.jpg)

--------------------------------
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Order

Michelle Berdon, Dec 10, 2020, 16:57 GMT

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: landon.collis@demdaco.com
- Order Number: 21186072/ 21185880


* * *
**Customer's message:**

**Landon.Collis@demdaco.com **Tuesday 17:12
iShowU Instant Advanced Features
Hello!
Yesterday I purchased a license for your product and I accidentally purchased two separate licenses but only need just one.  Can you please refund the license below as it was not necessary?  I have installed the other one purchased.
Thank you,
**LANDON COLLIS **| Photographer
5000 W. 134th Street Leawood, Kansas 66209 (webextlink://5000%20W.%20134th%20Street%20Leawood,%20Kansas%2066209)
c. 816.803.6068
o. 913.402.6800 x 443
DEMDACO.com

**From:** Paddle <help@paddle.com>
**Date:** Monday, December 7, 2020 at 3:01 PM
**To:** Landon Collis <Landon.Collis@demdaco.com>
**Subject:** Your Instant + Advanced Features Order

**Your Paddle Order**

**iShowU Instant Advanced Features**

**shinywhitebox ltd**

**License Key**

415F54CC-C8B65F2D-E5597807-AC0396A2-2BC0E330

* * *
Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Landon.Collis@demdaco.com, Dec 8, 2020, 17:12 GMT

iShowU Instant Advanced Features

Hello!

Yesterday I purchased a license for your product and I accidentally purchased two separate licenses but only need just one.  Can you please refund the license below as it was not necessary?  I have installed the other one purchased.

Thank you,

**LANDON COLLIS **| Photographer

5000 W. 134th Street Leawood, Kansas 66209 (webextlink://5000%20W.%20134th%20Street%20Leawood,%20Kansas%2066209)

c. 816.803.6068

o. 913.402.6800 x 443

DEMDACO.com



![signature_1456501422](cid:image001.png@01D6CD52.7B6F4370)







**From:** Paddle <help@paddle.com>
**Date:** Monday, December 7, 2020 at 3:01 PM
**To:** Landon Collis <Landon.Collis@demdaco.com>
**Subject:** Your Instant + Advanced Features Order



![Image removed by sender.](cid:~WRD0000.jpg)

**Your Paddle Order**

![Image removed by sender.](cid:~WRD0000.jpg)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

415F54CC-C8B65F2D-E5597807-AC0396A2-2BC0E330



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![Image removed by sender.](cid:~WRD0000.jpg)

--------------------------------
This email is a service from Paddle.









[446RWL-YO4O]
```

---

### Ticket 64657 (line 2370, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

digitalmindproductions@gmail.com, Dec 10, 2020, 18:29 GMT

Hello!
I purchased this to upgrade an old version of iShowU I had, but now I'm stuck where I can't use this either. I have a 2012 MAC tower with OS High Sierra. I can't upgrade to an OS higher than that on a 2012, so is there a version of this that isn't the newest/latest that might be a fit for my computer? 'Cause right now, this one is out and so is the old one I had and I've wasted a purchase.

Much appreciated,

Paul Preston
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri Luz, Dec 12, 2020, 18:38 GMT

Dear Paul,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Paul with the issue described below.

- Customer Email: digitalmindproductions@gmail.com
- Order Number: 19394850


* * *
_**Original Email:**_

Hello!
I purchased this to upgrade an old version of iShowU I had, but now I'm stuck where I can't use this either. I have a 2012 MAC tower with OS High Sierra. I can't upgrade to an OS higher than that on a 2012, so is there a version of this that isn't the newest/latest that might be a fit for my computer? 'Cause right now, this one is out and so is the old one I had and I've wasted a purchase.
Much appreciated,
Paul Preston


* * *

Kind Regards,
Garri

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

digitalmindproductions@gmail.com, Dec 10, 2020, 18:29 GMT

Hello!
I purchased this to upgrade an old version of iShowU I had, but now I'm stuck where I can't use this either. I have a 2012 MAC tower with OS High Sierra. I can't upgrade to an OS higher than that on a 2012, so is there a version of this that isn't the newest/latest that might be a fit for my computer? 'Cause right now, this one is out and so is the old one I had and I've wasted a purchase.

Much appreciated,

Paul Preston
```

---

### Ticket 64990 (line 2388, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

mezzigue@free.fr, Dec 16, 2020, 16:43 GMT

Hello, I just purchased the update for IshowU Instant.I had an old version.It does not work on my system.I'm on MAc 10.12.5I wanted to change the verion because I wanted to capture the sound of my screenshot.Do you have a solution please.I'm very bored.Excuse me for my English I am French.Looking forward to hearing from you.Didier
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Tomas Gesim, Dec 18, 2020, 16:43 GMT

Hi Didier,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Didier with the issue described below.

- Customer Email: mezzigue@free.fr
- Order Number: 21424753

* * *
_**Original Email:**_

**mezzigue@free.fr**Wednesday 16:43
Hello, I just purchased the update for IshowU Instant. I had an old version. It does not work on my system. I'm on MAc 10.12.5 I wanted to change the verion because I wanted to capture the sound of my screenshot. Do you have a solution please. I'm very bored. Excuse me for my English I am French. Looking forward to hearing from you. Didier


* * *

Tom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

mezzigue@free.fr, Dec 16, 2020, 16:43 GMT

Hello, I just purchased the update for IshowU Instant.I had an old version.It does not work on my system.I'm on MAc 10.12.5I wanted to change the verion because I wanted to capture the sound of my screenshot.Do you have a solution please.I'm very bored.Excuse me for my English I am French.Looking forward to hearing from you.Didier
```

---

### Ticket 64997 (line 2393, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Philip Poreno, Dec 19, 2020, 9:36 GMT

Hi Eric,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: eric.andrew.wiley@gmail.com
- Order Number: 19305756

* * *
**Customer's message:**

**eric.andrew.wiley@gmail.com**Yesterday 20:02
Hey paddle,

I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100


* * *
Kind Regards,
Philip

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

---

### Ticket 64998 (line 2394, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

eric.andrew.wiley@gmail.com, Dec 19, 2020, 18:33 GMT

BCC is unacceptable, from what you've written, you've shrugged off responsibility with no recourse available for me; please respond with a suitable path for me to take the requisite steps to complete this perfectly reasonable request.


Thank you



Eric Wiley

----------------------------------------------

Philip Poreno, Dec 19, 2020, 9:36 GMT

Hi Eric,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: eric.andrew.wiley@gmail.com
- Order Number: 19305756

* * *
**Customer's message:**

**eric.andrew.wiley@gmail.com**Yesterday 20:02
Hey paddle,

I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100


* * *
Kind Regards,
Philip

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

---

### Ticket 64998 (line 2394, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

**Pre**:
```
Ma Alyzza Mesia, Dec 20, 2020, 8:36 GMT

Hello Eric,

Thank you for getting back to us. Hope you are doing well.

I understand that you need to fix the issue urgently. Paddle is a software reseller and we help software companies around the world to sell their products. Rest assured that once they got our request, this will be addressed asap.

To set a proper expectation, the vendor usually responds within 3-5 business days from the time of escalation. So we ask for your patience, as we give them time to respond. In case there is no response within the deadline, you can be sure that we will make the necessary follow-ups.

We hope for your patience and understanding.

Kind regards,
Lyza

Paddle Support | London, UK | Paddle.net

----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 19, 2020, 18:33 GMT

BCC is unacceptable, from what you've written, you've shrugged off responsibility with no recourse available for me; please respond with a suitable path for me to take the requisite steps to complete this perfectly reasonable request.


Thank you



Eric Wiley

----------------------------------------------

Philip Poreno, Dec 19, 2020, 9:36 GMT

Hi Eric,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: eric.andrew.wiley@gmail.com
- Order Number: 19305756

* * *
**Customer's message:**

**eric.andrew.wiley@gmail.com**Yesterday 20:02
Hey paddle,

I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100


* * *
Kind Regards,
Philip

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

eric.andrew.wiley@gmail.com, Dec 18, 2020, 20:02 GMT

Hey paddle,


I'd like to not use your service anymore and would like to cancel the subscription that I have with you. Please reach out to me regarding this at 917 423 9100






Eric Wiley
```

---

### Ticket 65268 (line 2412, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

Daryl Novela, Dec 29, 2020, 4:50 GMT

Hi Hiroshi,

I'm sorry to hear that you are having trouble activating the license.

I have looked into this for you, and it appears that the order was linked to bbb@b.email.ne.jp.


```

**Match**:
```
Paddle acts as a reseller of this product so for this issue, please allow me to refer you directly to the vendor who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Hiroshi with the issue described below.

- Customer Email: htake999@gmail.com
- Email linked to the order: bbb@b.email.ne.jp
- Order Number: 3293883

* * *
_**Original Email:**_
**htake999@gmail.com**Sunday 05:01
Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?
(I am activating the software in my new iMac mini.)
Sincerely,
Hiroshi Takemoto

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
This email is a service from Paddle.









[8DW338-VL80]
```

---

### Ticket 65322 (line 2417, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

htake999@gmail.com, Dec 30, 2020, 4:13 GMT

Dear Mr Novela,


Thank you for your prompt reply.

I am waiting the email from the support team of ShinyWhiteBox.

(I tried the address of bbb@b.email.ne.jp, but it also didn’t work.)

Than you, again.



Sincerely,

Hiroshi Takemoto

----------------------------------------------

Daryl Novela, Dec 29, 2020, 4:50 GMT

Hi Hiroshi,

I'm sorry to hear that you are having trouble activating the license.

I have looked into this for you, and it appears that the order was linked to bbb@b.email.ne.jp.


```

**Match**:
```
Paddle acts as a reseller of this product so for this issue, please allow me to refer you directly to the vendor who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Hiroshi with the issue described below.

- Customer Email: htake999@gmail.com
- Email linked to the order: bbb@b.email.ne.jp
- Order Number: 3293883

* * *
_**Original Email:**_
**htake999@gmail.com**Sunday 05:01
Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?
(I am activating the software in my new iMac mini.)
Sincerely,
Hiroshi Takemoto

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
This email is a service from Paddle.









[8DW338-VL80]
```

---

### Ticket 65322 (line 2417, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
```

**Pre**:
```
June Jay Malaras, Dec 31, 2020, 1:55 GMT

Hi Hiroshi,

Thank you for getting back to us. We do understand the importance of this issue to be resolved the soonest time as possible.

Just to set a proper expectation that they usually respond within 3-5 business days from the time of escalation. So we ask for your patience, as we give them time to respond. In case there is no response within the deadline, you can be sure that we will make the necessary follow-ups.

 Thank you for your patience and understanding.

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

htake999@gmail.com, Dec 30, 2020, 4:13 GMT

Dear Mr Novela,


Thank you for your prompt reply.

I am waiting the email from the support team of ShinyWhiteBox.

(I tried the address of bbb@b.email.ne.jp, but it also didn’t work.)

Than you, again.



Sincerely,

Hiroshi Takemoto

----------------------------------------------

Daryl Novela, Dec 29, 2020, 4:50 GMT

Hi Hiroshi,

I'm sorry to hear that you are having trouble activating the license.

I have looked into this for you, and it appears that the order was linked to bbb@b.email.ne.jp.


```

**Match**:
```
Paddle acts as a reseller of this product so for this issue, please allow me to refer you directly to the vendor who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Hiroshi with the issue described below.

- Customer Email: htake999@gmail.com
- Email linked to the order: bbb@b.email.ne.jp
- Order Number: 3293883

* * *
_**Original Email:**_
**htake999@gmail.com**Sunday 05:01
Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?
(I am activating the software in my new iMac mini.)
Sincerely,
Hiroshi Takemoto

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

htake999@gmail.com, Dec 27, 2020, 5:01 GMT

Dear Sir or Madam,
Than you sending my license code on my request.

I just entered it to the License Code box (and of course my Email Address) and pressed the Activate License icon, but it did not work. Only an Error box appeared.

What is wrong? Could you please tell me how can I activate the software?

(I am activating the software in my new iMac mini.)

Sincerely,

Hiroshi Takemoto



--------------------------------
This email is a service from Paddle.









[8DW338-VL80]
```

---

### Ticket 65355 (line 2434, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

irmendo7@yahoo.com, Jan 3, 2021, 5:51 GMT

The Application is not working anymore please let me know what I can do or just refund the money

because I have purchase so many times this software for all my computers

it work at the beginning and then stop this time is only been 2 months since I purchase now is frozen and is not working.

Please let me know what can you do to solve this software problem thank you.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Katrina Boticario, Jan 5, 2021, 0:06 GMT

Hi there,

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.

I'm sorry to learn about the issue you are having.


```

**Match**:
```
Paddle acts as a reseller of this product and abides by the refund policies of its vendors. We have limited technical knowledge about how this product works please allow me to refer you directly to their support team (bcc'd) who will be better able to assist you.

Just a quick note for the developer - please help the customer with the issue described below.

- Customer Email: irmendo7@yahoo.com
- Order Number: 19239226


* * *
**Customer's message:**

**irmendo7@yahoo.com**
Sunday 05:51
The Application is not working anymore please let me know what I can do or just refund the money
because I have purchase so many times this software for all my computers
it work at the beginning and then stop this time is only been 2 months since I purchase now is frozen and is not working.
Please let me know what can you do to solve this software problem thank you.

* * *
Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

irmendo7@yahoo.com, Jan 3, 2021, 5:51 GMT

The Application is not working anymore please let me know what I can do or just refund the money

because I have purchase so many times this software for all my computers

it work at the beginning and then stop this time is only been 2 months since I purchase now is frozen and is not working.

Please let me know what can you do to solve this software problem thank you.
```

---

### Ticket 65750 (line 2476, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

jaachild@comcast.net, Jan 14, 2021, 0:09 GMT



> Yes, I can. I tested it today. Can I edit using the software or do I need the advanced features?



 Thank you.

 Janice Child

----------------------------------------------

Renz Robbie Diaz, Jan 13, 2021, 22:32 GMT

Hi there,

Thank you for patiently waiting.

I can see that you have successfully activated the software on January 10, 2020. Could you please confirm if you are now able to use the software? Please see the screenshot below.

 ![](https://paddle.zendesk.com/attachments/token/BByk6D2pKCzyUN8jt9biCfrJo/?name=inline-1498346768.png)​

Looking forward to your response.

Kind regards,
Renz

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Michelle Berdon, Jan 12, 2021, 22:42 GMT

Hi tehre,

I am currently coordinating this with our relevant team and I'll send you a reply as soon as we get an update from our team.

I appreciate your understanding and patience in this matter.

So sorry for the inconvenience and we hope you have a lovely day despite what you experienced.

Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net

----------------------------------------------

jaachild@comcast.net, Jan 10, 2021, 23:20 GMT

No dialog presented for me to paste my license key into the software when I opened it. Did it just automatically fill in the correct information?  Here is the license key I received in email.

Thank you.

> On 01/10/2021 6:03 PM Paddle <help@paddle.com> wrote:
>
>
>
>
>
> ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
> Your Paddle Order
>
> ![](https://paddle.s3.amazonaws.com/user/11223/kqdd5XWUR3y3vPZ1cSjN_icon_with_shadow.png)
> iShowU Instant
>
> shinywhitebox ltd
> DOWNLOAD
>
>
>
> License Key
>
> 6A306EED-BEFD809F-FAF6D6C4-0ED10EA9-70678694
>
>
>
> Instructions & Information
>
> Activating your app is easy, just follow the simple steps below...
>
> 1. If you haven't already, download the app by clicking the "Download" button.
> 2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
> 3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
> 4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
> Any problems? Just reply to this email.
>
>
>
>
>
>
>
>
> ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg90B62oFmqc3yBz8pmkH3cwvnw8w4uLKBe6rkiJ6NBbt6cKiA2NGTbPp0KNSxhMvwG8vEUFQGLhMZPMbzQzu3UV2S4s2E7MCBrYvkWpGvwJaUGTHv-0kUj7sKZts-frtiJztHrg9J5ObYQPvbI8_q8gI00OqLh-15Q7ZUwtF8J4he7sPGg-oI1r2-yIxmOOm_f0Bq0ZfgqnXYa_gan9rgdjnlYHPzwbhtZzNeXfQvQFKnOZceE24ToLwNYoDPy3QzMbJ3nz6QWsYwm5SQW1MbDZxXgfJIiq0wjrHRAYwkqQzKz3sE1suIkd6lh73DmBb-Bb5rnLfGhRjp3E8wy-KvI0uVaURpiUsX7wfsakPmKjus)

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Shella Santos, Jan 17, 2021, 8:19 GMT

Hi Janice,

Thank you for your email.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works. So for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist jaachild@comcast.net with the issue described below.

- Customer Email: jaachild@comcast.net
- Order Number: 22060099


* * *
_**Original Email:**_

**jaachild@comcast.net**Thursday 00:09

> Yes, I can. I tested it today. Can I edit using the software or do I need the advanced features?

Thank you.
Janice Child

* * *

I hope you have a lovely day.

Kind regards,
Shella

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

jaachild@comcast.net, Jan 14, 2021, 0:09 GMT



> Yes, I can. I tested it today. Can I edit using the software or do I need the advanced features?



 Thank you.

 Janice Child

----------------------------------------------

Renz Robbie Diaz, Jan 13, 2021, 22:32 GMT

Hi there,

Thank you for patiently waiting.

I can see that you have successfully activated the software on January 10, 2020. Could you please confirm if you are now able to use the software? Please see the screenshot below.

 ![](https://paddle.zendesk.com/attachments/token/BByk6D2pKCzyUN8jt9biCfrJo/?name=inline-1498346768.png)​

Looking forward to your response.

Kind regards,
Renz

Paddle Support | London, UK | Paddle.net

----------------------------------------------

Michelle Berdon, Jan 12, 2021, 22:42 GMT

Hi tehre,

I am currently coordinating this with our relevant team and I'll send you a reply as soon as we get an update from our team.

I appreciate your understanding and patience in this matter.

So sorry for the inconvenience and we hope you have a lovely day despite what you experienced.

Kind regards,
Michelle

Paddle Support | London, UK | Paddle.net

----------------------------------------------

jaachild@comcast.net, Jan 10, 2021, 23:20 GMT

No dialog presented for me to paste my license key into the software when I opened it. Did it just automatically fill in the correct information?  Here is the license key I received in email.

Thank you.

> On 01/10/2021 6:03 PM Paddle <help@paddle.com> wrote:
>
>
>
>
>
> ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
> Your Paddle Order
>
> ![](https://paddle.s3.amazonaws.com/user/11223/kqdd5XWUR3y3vPZ1cSjN_icon_with_shadow.png)
> iShowU Instant
>
> shinywhitebox ltd
> DOWNLOAD
>
>
>
> License Key
>
> 6A306EED-BEFD809F-FAF6D6C4-0ED10EA9-70678694
>
>
>
> Instructions & Information
>
> Activating your app is easy, just follow the simple steps below...
>
> 1. If you haven't already, download the app by clicking the "Download" button.
> 2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
> 3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
> 4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
> Any problems? Just reply to this email.
>
>
>
>
>
>
>
>
> ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg90B62oFmqc3yBz8pmkH3cwvnw8w4uLKBe6rkiJ6NBbt6cKiA2NGTbPp0KNSxhMvwG8vEUFQGLhMZPMbzQzu3UV2S4s2E7MCBrYvkWpGvwJaUGTHv-0kUj7sKZts-frtiJztHrg9J5ObYQPvbI8_q8gI00OqLh-15Q7ZUwtF8J4he7sPGg-oI1r2-yIxmOOm_f0Bq0ZfgqnXYa_gan9rgdjnlYHPzwbhtZzNeXfQvQFKnOZceE24ToLwNYoDPy3QzMbJ3nz6QWsYwm5SQW1MbDZxXgfJIiq0wjrHRAYwkqQzKz3sE1suIkd6lh73DmBb-Bb5rnLfGhRjp3E8wy-KvI0uVaURpiUsX7wfsakPmKjus)

--------------------------------
This email is a service from Paddle.









[220QX9-VZ3W]
```

---

### Ticket 65974 (line 2491, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

pbraun28@msn.com, Jan 22, 2021, 16:50 GMT

Your <?php echo e($vendor_name); ?> Purchases

Hello, Has there been difficulty with this program with MACs new OS Big Sur?  Each time I go to edit, the program quits.





Peter Braun



**From:** Paddle <help@paddle.com>
**Date:** Sunday, November 8, 2020 at 9:03 PM
**To:** PETER BRAUN <pbraun28@msn.com>
**Subject:** Your shinywhitebox ltd Purchases



**![https://cdn.paddle.com/email/logo.png](https://cdn.paddle.com/email/logo.png)**

Please find your shinywhitebox ltd transaction history, license and download information below.

# Transactions & Receipts

**Order #16771663**

**US$15.77** on**Saturday 8th August 2020**

![](cid:image002.png@01D6F0A3.B7272620)**View Receipt**

# Licenses

![iShowU Instant Advanced Features](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)



**iShowU Instant Advanced Features**
(iShowU Instant)

**LICENSE CODE**

    69E86913-6C8AF0AF-52A4CA77-70B54B36-FD4B8F63

## Instructions

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.

![iShowU Instant Advanced Features](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)



**iShowU Instant Advanced Features**
(iShowU Instant)

**LICENSE CODE**

    936E8CE3-9D27EBEF-B60D8086-C6C37C3D-A617F812

## Instructions

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.

Thanks,
shinywhitebox ltd

© 2020 Paddle. All rights reserved.

![https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3G2phZXvSYAruZgYr1KNbdaU1BCbm30IuBRKoEHsoOUAd0m13H_W0YkbNUeGK7ytcfGyK-yz4TPf22nAEuZnmSVw3B5fhImCqhtMrXnp9RBSaB2lO9scXdBq5GJasJLxy0RCZlZ88_eojafz2vqtLzbCoSsfK4RyB8LgIWQeubZn9LmD2x3ueKzODqP8XT6ydaakC8JqWiRiqaJwFsRoYfFEz2gysLRZF1pce1xxUDYMKG0hpu40387mMRRRhqI1ksowWQILTBEAS_qRl0ieYkrRU-3NxSD20URI--97xLKRU8T2Bij97jOwvfd9f-tHfXzinOsnEXBxGY2VLa4aQNUwKsmpW362pjjr7dLZ8lSBAasIprY-HWsaeeM3-PZtQ](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3G2phZXvSYAruZgYr1KNbdaU1BCbm30IuBRKoEHsoOUAd0m13H_W0YkbNUeGK7ytcfGyK-yz4TPf22nAEuZnmSVw3B5fhImCqhtMrXnp9RBSaB2lO9scXdBq5GJasJLxy0RCZlZ88_eojafz2vqtLzbCoSsfK4RyB8LgIWQeubZn9LmD2x3ueKzODqP8XT6ydaakC8JqWiRiqaJwFsRoYfFEz2gysLRZF1pce1xxUDYMKG0hpu40387mMRRRhqI1ksowWQILTBEAS_qRl0ieYkrRU-3NxSD20URI--97xLKRU8T2Bij97jOwvfd9f-tHfXzinOsnEXBxGY2VLa4aQNUwKsmpW362pjjr7dLZ8lSBAasIprY-HWsaeeM3-PZtQ)

--------------------------------
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

Tomas Gesim, Jan 24, 2021, 10:49 GMT

Hi Peter,

Thank you for getting in touch, sorry to know about the trouble this has caused you.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Peter with the issue described below.

- Customer Email: pbraun28@msn.com
- Order Number: 16771663

* * *
_**Original Email:**_

**pbraun28@msn.com**Friday 16:50
Your <?php echo e($vendor_name); ?> Purchases
Hello, Has there been difficulty with this program with MACs new OS Big Sur?  Each time I go to edit, the program quits.
Peter Braun


* * *

Regards,
Tom

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

pbraun28@msn.com, Jan 22, 2021, 16:50 GMT

Your <?php echo e($vendor_name); ?> Purchases

Hello, Has there been difficulty with this program with MACs new OS Big Sur?  Each time I go to edit, the program quits.





Peter Braun



**From:** Paddle <help@paddle.com>
**Date:** Sunday, November 8, 2020 at 9:03 PM
**To:** PETER BRAUN <pbraun28@msn.com>
**Subject:** Your shinywhitebox ltd Purchases



**![https://cdn.paddle.com/email/logo.png](https://cdn.paddle.com/email/logo.png)**

Please find your shinywhitebox ltd transaction history, license and download information below.

# Transactions & Receipts

**Order #16771663**

**US$15.77** on**Saturday 8th August 2020**

![](cid:image002.png@01D6F0A3.B7272620)**View Receipt**

# Licenses

![iShowU Instant Advanced Features](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)



**iShowU Instant Advanced Features**
(iShowU Instant)

**LICENSE CODE**

    69E86913-6C8AF0AF-52A4CA77-70B54B36-FD4B8F63

## Instructions

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.

![iShowU Instant Advanced Features](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)



**iShowU Instant Advanced Features**
(iShowU Instant)

**LICENSE CODE**

    936E8CE3-9D27EBEF-B60D8086-C6C37C3D-A617F812

## Instructions

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.

Thanks,
shinywhitebox ltd

© 2020 Paddle. All rights reserved.

![https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3G2phZXvSYAruZgYr1KNbdaU1BCbm30IuBRKoEHsoOUAd0m13H_W0YkbNUeGK7ytcfGyK-yz4TPf22nAEuZnmSVw3B5fhImCqhtMrXnp9RBSaB2lO9scXdBq5GJasJLxy0RCZlZ88_eojafz2vqtLzbCoSsfK4RyB8LgIWQeubZn9LmD2x3ueKzODqP8XT6ydaakC8JqWiRiqaJwFsRoYfFEz2gysLRZF1pce1xxUDYMKG0hpu40387mMRRRhqI1ksowWQILTBEAS_qRl0ieYkrRU-3NxSD20URI--97xLKRU8T2Bij97jOwvfd9f-tHfXzinOsnEXBxGY2VLa4aQNUwKsmpW362pjjr7dLZ8lSBAasIprY-HWsaeeM3-PZtQ](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3G2phZXvSYAruZgYr1KNbdaU1BCbm30IuBRKoEHsoOUAd0m13H_W0YkbNUeGK7ytcfGyK-yz4TPf22nAEuZnmSVw3B5fhImCqhtMrXnp9RBSaB2lO9scXdBq5GJasJLxy0RCZlZ88_eojafz2vqtLzbCoSsfK4RyB8LgIWQeubZn9LmD2x3ueKzODqP8XT6ydaakC8JqWiRiqaJwFsRoYfFEz2gysLRZF1pce1xxUDYMKG0hpu40387mMRRRhqI1ksowWQILTBEAS_qRl0ieYkrRU-3NxSD20URI--97xLKRU8T2Bij97jOwvfd9f-tHfXzinOsnEXBxGY2VLa4aQNUwKsmpW362pjjr7dLZ8lSBAasIprY-HWsaeeM3-PZtQ)

--------------------------------
This email is a service from Paddle.









[XZVW2O-YZ0Q]
```

---

### Ticket 66637 (line 2513, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

cld113@icloud.com, Jan 30, 2021, 12:17 GMT

Charlene,


I am still getting the application error.  It is a very lengthy report.  However, under the application specific information, it says the following:



*** Terminating app due to uncaught exception ’NSInvalidArgument Exception’, reason ‘InstantAssetResolver waveformPersistentFolderForAsset:bucket:track:error;]; unrecognized selector sent to instance 0x6000030acba0’ terminating with uncaught exception of NSException
Abort() called.



Am I the only person who has reported it?  If not, any suggestions?



Clnt Doud

cld113@icloud.com
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Shella Santos, Feb 1, 2021, 6:29 GMT

Hi Clint,

Thank you for your email.

I am sorry to hear that you are having some issues using the product.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Clint with the issue described below.

- Customer Email: cld113@icloud.com
- Order Number: 22446836


* * *
_**Original Email:**_

**cld113@icloud.com**Saturday 12:17
Charlene,
I am still getting the application error.  It is a very lengthy report.  However, under the application specific information, it says the following:
*** Terminating app due to uncaught exception ’NSInvalidArgument Exception’, reason ‘InstantAssetResolver waveformPersistentFolderForAsset:bucket:track:error;]; unrecognized selector sent to instance 0x6000030acba0’ terminating with uncaught exception of NSException
Abort() called.
Am I the only person who has reported it?  If not, any suggestions?

Clnt Doud

* * *

I hope you have a lovely day.

Kind regards,
Shella

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

cld113@icloud.com, Jan 30, 2021, 12:17 GMT

Charlene,


I am still getting the application error.  It is a very lengthy report.  However, under the application specific information, it says the following:



*** Terminating app due to uncaught exception ’NSInvalidArgument Exception’, reason ‘InstantAssetResolver waveformPersistentFolderForAsset:bucket:track:error;]; unrecognized selector sent to instance 0x6000030acba0’ terminating with uncaught exception of NSException
Abort() called.



Am I the only person who has reported it?  If not, any suggestions?



Clnt Doud

cld113@icloud.com
```

---

### Ticket 66718 (line 2517, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

mntmedia@gmail.com, Feb 1, 2021, 22:43 GMT

Yeah, seemed pretty dodgy to me too.



Thanks for your help.



Bill

----------------------------------------------

Katrina Boticario, Feb 1, 2021, 22:36 GMT

Hi William,

Thank you for getting back.

As this seems to be an unauthorized charge, I have this escalated to our verification team for further investigation and for better assistance.

I'll get back to you as soon as I receive feedback.

We highly appreciate your patience on this.

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net

----------------------------------------------

mntmedia@gmail.com, Jan 31, 2021, 3:19 GMT

I purchased the Instant + Advanced Features on the 10th. I did not purchase the Instant on the 24th after my first purchase. There is no reason for me to purchase a less advanced version 2 weeks after. No one in my household uses the program. I don't know how it happened but I expect a refund on the second debit to my account.



Thank you.



William Snyder

----------------------------------------------

June Jay Malaras, Jan 28, 2021, 2:34 GMT

Hi William,

Thank you for getting in touch.

Please note Paddle is a software reseller and we help software companies around the world to sell their products.

Upon checking, it appears you have 2 subscriptions linked to your email address: mntmedia@gmail.com. Please see below:

Subscription Name: Instant + Advanced Features
The payment was taken on 10th Nov 2020
Order Number/ Invoice: 19729240

Subscription Name: iShowU Instant
The payment was taken on 24th Nov 2020
Order Number/ Invoice: 20359110

Can you please confirm if you recognize the transaction?

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

mntmedia@gmail.com, Jan 26, 2021, 3:28 GMT

Hi,



I periodically check over my paypal debits and found my original purchase for Instant and advanced features for $29 on Nov. 9th which is cool. But then a second debit on Nov. 24 for $24 for just Instant which is not cool.



I DID NOT order twice for me or for anyone else.



See attached paypal screen grabs for transaction numbers, etc.



I expect to hear from you in a week. If I don't I'll work paypal from my end.



Thanks for looking into this quickly.



William Snyder

--------------------------------
```

**Pre**:
```
Subject: A Double Invoice for you to FIX

Katrina Boticario, Feb 2, 2021, 21:15 GMT

Hi William,

Thank you for your patience.

Our verification team reviewed this and see no strong evidence of fraudulent activity.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: mntmedia@gmail.com
- Order Number: 20359110


* * *
**Customer's message:**

**mntmedia@gmail.com**
Sunday 03:19

I purchased the Instant + Advanced Features on the 10th. I did not purchase the Instant on the 24th after my first purchase. There is no reason for me to purchase a less advanced version 2 weeks after. No one in my household uses the program. I don't know how it happened but I expect a refund on the second debit to my account.

* * *
Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

mntmedia@gmail.com, Feb 1, 2021, 22:43 GMT

Yeah, seemed pretty dodgy to me too.



Thanks for your help.



Bill

----------------------------------------------

Katrina Boticario, Feb 1, 2021, 22:36 GMT

Hi William,

Thank you for getting back.

As this seems to be an unauthorized charge, I have this escalated to our verification team for further investigation and for better assistance.

I'll get back to you as soon as I receive feedback.

We highly appreciate your patience on this.

Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net

----------------------------------------------

mntmedia@gmail.com, Jan 31, 2021, 3:19 GMT

I purchased the Instant + Advanced Features on the 10th. I did not purchase the Instant on the 24th after my first purchase. There is no reason for me to purchase a less advanced version 2 weeks after. No one in my household uses the program. I don't know how it happened but I expect a refund on the second debit to my account.



Thank you.



William Snyder

----------------------------------------------

June Jay Malaras, Jan 28, 2021, 2:34 GMT

Hi William,

Thank you for getting in touch.

Please note Paddle is a software reseller and we help software companies around the world to sell their products.

Upon checking, it appears you have 2 subscriptions linked to your email address: mntmedia@gmail.com. Please see below:

Subscription Name: Instant + Advanced Features
The payment was taken on 10th Nov 2020
Order Number/ Invoice: 19729240

Subscription Name: iShowU Instant
The payment was taken on 24th Nov 2020
Order Number/ Invoice: 20359110

Can you please confirm if you recognize the transaction?

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

mntmedia@gmail.com, Jan 26, 2021, 3:28 GMT

Hi,



I periodically check over my paypal debits and found my original purchase for Instant and advanced features for $29 on Nov. 9th which is cool. But then a second debit on Nov. 24 for $24 for just Instant which is not cool.



I DID NOT order twice for me or for anyone else.



See attached paypal screen grabs for transaction numbers, etc.



I expect to hear from you in a week. If I don't I'll work paypal from my end.



Thanks for looking into this quickly.



William Snyder

--------------------------------
This email is a service from Paddle.









[220Y6K-O8DW]
```

---

### Ticket 67148 (line 2543, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

normanwaldie@gmail.com, Feb 9, 2021, 10:06 GMT

Unable to register with provided license code.   Please advise

 Norman Waldie
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Donald Jabines, Feb 11, 2021, 7:49 GMT

Hi Norman,

Thanks for getting in touch.

I am sorry to hear you are having issues with activation.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Norman with the issue described below.

- Customer Email: normanwaldie@gmail.com
- Order Number: 22885995

* * *
_**Original Email:**_
**normanwaldie@gmail.com**Tuesday 10:06
Unable to register with provided license code.   Please advise
Norman Waldie

* * *

Kind Regards,

Stanley

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

normanwaldie@gmail.com, Feb 9, 2021, 10:06 GMT

Unable to register with provided license code.   Please advise

 Norman Waldie
```

---

### Ticket 67282 (line 2594, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

staffan@kraftord.se, Mar 1, 2021, 12:33 GMT

Hi, Im having problems capturing audio when I record video clips from Internet.
Tried to follow the instructions below but failed.No such Enter license window appears.

Help!

Cheers,

Staffan



Vänliga hälsningar

Staffan Sjöberg
journalist/mediekonsult
Kraftord AB
0708797332
www.kraftord.se
staffan@kraftord.se
Skånegatan 51 3 tr116 37 Stockholm

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features Paddle.com Order

Jomarie Mae Reyes, Mar 2, 2021, 14:36 GMT

Hi Staffan,

Thank you for your email.

Please be advised that 
```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Staffan with the issue described below.

- Customer Email: staffan@kraftord.se
- Order Number: 23435460


* * *
_**Original Email:**_
**staffan@kraftord.se**Yesterday 12:33
Hi, Im having problems capturing audio when I record video clips from Internet.
Tried to follow the instructions below but failed.No such Enter license window appears.
Help!
Cheers,
Staffan

* * *
Kind regards,
Jomarie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

staffan@kraftord.se, Mar 1, 2021, 12:33 GMT

Hi, Im having problems capturing audio when I record video clips from Internet.
Tried to follow the instructions below but failed.No such Enter license window appears.

Help!

Cheers,

Staffan



Vänliga hälsningar

Staffan Sjöberg
journalist/mediekonsult
Kraftord AB
0708797332
www.kraftord.se
staffan@kraftord.se
Skånegatan 51 3 tr116 37 Stockholm

--------------------------------
This email is a service from Paddle.









[7OWMXK-KQ0M]
```

---

### Ticket 67282 (line 2594, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
> ----------------------------------------------
> 
> staffan@kraftord.se 
, Mar 1, 2021, 12:33 GMT
> 
> Hi, Im having problems capturing audio when I record video clips from Internet.
> Tried to follow the instructions below but failed.No such Enter license window appears.
> 
> Help!
> 
> Cheers,
> 
> Staffan
> 
> > 1 mars 2021 kl. 13:13 skrev Paddle 
>:
> >
> >
> > iShowU Instant Advanced Features
> >
> > ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png 
)
> > Your Paddle Order
> >
> > ![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png 
)
> > iShowU Instant Advanced Features
> >
> > shinywhitebox ltd
> >
> >
> >
> > License Key
> >
> > FD2A6AA6-C3A07178-5FF032B6-17137C49-CF867836
> >
> >
> >
> > Instructions & Information
> >
> > Activating your app is easy, just follow the simple steps below...
> >
> > 1. If you haven't already, download the app by clicking the "Download" button.
> > 2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
> > 3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
> > 4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
> > Any problems? Just reply to this email.
> >
> >
> >
> >
> >
> >
> > ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg92JArFWSmRwNAWq0WkGEmHg0LlO50-0JVle8i2ArzfYBXc3H2mZs3Rfcb0HMval9sffhalEFgzcRmVm3y7Tmlr8fRLaUd-yfaooOsZCIQM-USGmDSWxBvDTdCjcHYSUZsKrQrO4RBnGQp0jzVFs4H2TeZxrNpZuuD29s1bqbThwtoCKdnDFW_ruyo54UnJ439xcsWH4ihqwLG54sR-CLZZ8TlnelBj0ouafDWWmec-qVAU32ZoTYz2AXQV1YhRCAbgMDtxByFqKdVIKsbNNvco9g98VmvFCj2D8YIyegHIxYkMe64AqHCQps7lBOIeZ3uVBdw2cIn6GTjPIEAaM2dRgzgmd5Zm3eir_RmRbOC0DV2Kkv7f0lzL7-Xk6v9_7X5 
)
> 
> Vänliga hälsningar
> 
> Staffan Sjöberg
> journalist/mediekonsult
> Kraftord AB
> 0708797332
> www.kraftord.se 

> staffan@kraftord.se 

> Skånegatan 51 3 tr116 37 Stockholm
> 
> --------------------------------
> This email is a service from Paddle.
> 
> [7OWMXK-KQ0M]
> 
> This email is a service from shinywhitebox. Delivered by Zendesk 
[Z3L9M6-W06D]

Vänliga hälsningar

Staffan Sjöberg
journalist/mediekonsult
Kraftord AB
0708797332
www.kraftord.se
staffan@kraftord.se
Skånegatan 51 3 tr
116 37 Stockholm
```

**Pre**:
```
> 
> You are registered as a CC on this request (1247576). Reply to this email to add a comment to the request.
> 
> ----------------------------------------------
> 
> Jomarie Mae Reyes, Mar 2, 2021, 14:36 GMT
> 
> Hi Staffan,
> 
> Thank you for your email.
> 
> Please be advised that 
```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.
> 
> Just a quick note for the developer - Please assist Staffan with the issue described below.
> 
> - Customer Email: staffan@kraftord.se 

> - Order Number: 23435460
> 
> * * *
> _**Original Email:**_
> **staffan@kraftord.se 
**Yesterday 12:33
> Hi, Im having problems capturing audio when I record video clips from Internet.
> Tried to follow the instructions below but failed.No such Enter license window appears.
> Help!
> Cheers,
> Staffan
> 
> * * *
> Kind regards,
> Jomarie
> 
> Paddle Support | London, UK | Paddle.net
```

**Post**:
```
 

> ----------------------------------------------
> 
> staffan@kraftord.se 
, Mar 1, 2021, 12:33 GMT
> 
> Hi, Im having problems capturing audio when I record video clips from Internet.
> Tried to follow the instructions below but failed.No such Enter license window appears.
> 
> Help!
> 
> Cheers,
> 
> Staffan
> 
> > 1 mars 2021 kl. 13:13 skrev Paddle 
>:
> >
> >
> > iShowU Instant Advanced Features
> >
> > ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png 
)
> > Your Paddle Order
> >
> > ![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png 
)
> > iShowU Instant Advanced Features
> >
> > shinywhitebox ltd
> >
> >
> >
> > License Key
> >
> > FD2A6AA6-C3A07178-5FF032B6-17137C49-CF867836
> >
> >
> >
> > Instructions & Information
> >
> > Activating your app is easy, just follow the simple steps below...
> >
> > 1. If you haven't already, download the app by clicking the "Download" button.
> > 2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
> > 3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
> > 4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
> > Any problems? Just reply to this email.
> >
> >
> >
> >
> >
> >
> > ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg92JArFWSmRwNAWq0WkGEmHg0LlO50-0JVle8i2ArzfYBXc3H2mZs3Rfcb0HMval9sffhalEFgzcRmVm3y7Tmlr8fRLaUd-yfaooOsZCIQM-USGmDSWxBvDTdCjcHYSUZsKrQrO4RBnGQp0jzVFs4H2TeZxrNpZuuD29s1bqbThwtoCKdnDFW_ruyo54UnJ439xcsWH4ihqwLG54sR-CLZZ8TlnelBj0ouafDWWmec-qVAU32ZoTYz2AXQV1YhRCAbgMDtxByFqKdVIKsbNNvco9g98VmvFCj2D8YIyegHIxYkMe64AqHCQps7lBOIeZ3uVBdw2cIn6GTjPIEAaM2dRgzgmd5Zm3eir_RmRbOC0DV2Kkv7f0lzL7-Xk6v9_7X5 
)
> 
> Vänliga hälsningar
> 
> Staffan Sjöberg
> journalist/mediekonsult
> Kraftord AB
> 0708797332
> www.kraftord.se 

> staffan@kraftord.se 

> Skånegatan 51 3 tr116 37 Stockholm
> 
> --------------------------------
> This email is a service from Paddle.
> 
> [7OWMXK-KQ0M]
> 
> This email is a service from shinywhitebox. Delivered by Zendesk 
[Z3L9M6-W06D]

Vänliga hälsningar

Staffan Sjöberg
journalist/mediekonsult
Kraftord AB
0708797332
www.kraftord.se
staffan@kraftord.se
Skånegatan 51 3 tr
116 37 Stockholm
```

---

### Ticket 67333 (line 2624, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Marcella Langhout, Mar 11, 2021, 12:00 GMT

This is a follow-up to your previous request #942941 "Re: Your shinywhitebox ltd ..."


Dear Paddle contact/Michelle,



I had to install my IShowU application on another MacBook again, while my former MacBook broke down and on my former one I could fix the sound problem, eventhough that already was different than before.

Now I really cannot record 'just' the sound of the broadcast I want to record.

When I switch off 'Monitor application adio', see screenshot, the sound won't be recorded.

If I switch on 'Monitor application adio', both monitor and application are recorded, but that results in an echo.



I see in settings of my MacBook, that the sound settings switch to 'SWB Capture', but when play and record the broadcast I want to record, both times sound will not be recorded and I also don't hear it.

If I switch to 'MacBook Pro luidsprekers' (speakers), I hear sound again, but when i record after that, IshowU doesnot record it.

Do you know how I can change this?



Thanks in advance and kind regards,

Marcella



* * *

--------------------------------
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

Emella Del Valle, Mar 12, 2021, 16:25 GMT

Hi Marcella,

Thank you for reaching out.

I'm sorry that you're having trouble using the product.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Marcella with the issue described below.

- Customer Email: mlanghout@hotmail.com
- Order Number: 600616

* * *
_**Original Email:**_
_**Marcella Langhout**Yesterday 12:00_
_This is a follow-up to your previous request #942941 "Re: Your shinywhitebox ltd ..."


Dear Paddle contact/Michelle,_



_I had to install my IShowU application on another MacBook again, while my former MacBook broke down and on my former one I could fix the sound problem, eventhough that already was different than before._
_Now I really cannot record 'just' the sound of the broadcast I want to record._
_When I switch off 'Monitor application adio', see screenshot, the sound won't be recorded._
_If I switch on 'Monitor application adio', both monitor and application are recorded, but that results in an echo._

_I see in settings of my MacBook, that the sound settings switch to 'SWB Capture', but when play and record the broadcast I want to record, both times sound will not be recorded and I also don't hear it._
_If I switch to 'MacBook Pro luidsprekers' (speakers), I hear sound again, but when i record after that, IshowU doesnot record it. _
_Do you know how I can change this? _

_Thanks in advance and kind regards,_
_Marcella_

* * *

Kind regards,
Emella

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Marcella Langhout, Mar 11, 2021, 12:00 GMT

This is a follow-up to your previous request #942941 "Re: Your shinywhitebox ltd ..."


Dear Paddle contact/Michelle,



I had to install my IShowU application on another MacBook again, while my former MacBook broke down and on my former one I could fix the sound problem, eventhough that already was different than before.

Now I really cannot record 'just' the sound of the broadcast I want to record.

When I switch off 'Monitor application adio', see screenshot, the sound won't be recorded.

If I switch on 'Monitor application adio', both monitor and application are recorded, but that results in an echo.



I see in settings of my MacBook, that the sound settings switch to 'SWB Capture', but when play and record the broadcast I want to record, both times sound will not be recorded and I also don't hear it.

If I switch to 'MacBook Pro luidsprekers' (speakers), I hear sound again, but when i record after that, IshowU doesnot record it.

Do you know how I can change this?



Thanks in advance and kind regards,

Marcella



* * *

--------------------------------
This email is a service from Paddle.









[8DW2XD-XMEM]
```

---

### Ticket 67338 (line 2627, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

gregstonham@gmail.com, Mar 14, 2021, 13:16 GMT

Hi,


How can I monitor audio when system audio is going to SWB capture? Is there a way I can hear it too?



Greg
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Philip Poreno, Mar 15, 2021, 7:49 GMT

Hi Greg,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Greg with the issue described below.

- Customer Email: gregstonham@gmail.com
- Order Number: 23800055

* * *
_**Original Email:**_

**gregstonham@gmail.com**Yesterday 13:16
Hi,
How can I monitor audio when system audio is going to SWB capture? Is there a way I can hear it too?
Greg

* * *
Kind Regards,
Philip

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

gregstonham@gmail.com, Mar 14, 2021, 13:16 GMT

Hi,


How can I monitor audio when system audio is going to SWB capture? Is there a way I can hear it too?



Greg
```

---

### Ticket 67361 (line 2641, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 24055420

Hi Marcus,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Marcus with the issue
described below.


- Customer Email: mjamesw1987@gmail.com
- Order Number: 24055420
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: i need a refund please for ishowu

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: mjamesw1987@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 28.80

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
March 23rd 2021 for $28.80.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: yes

Paddle Bot: Ok, one moment while I process your request
[Button]

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use mjamesw1987@gmail.com?
[Button]

Buyer: yes
```

---

### Ticket 67377 (line 2649, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 24104980

Hi Karriem,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Karriem with the issue
described below.


- Customer Email: cashrules20@icloud.com
- Order Number: 24104980
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: how do I receive a refund for purchase?

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cashrules20@icloud.com

Paddle Bot: I need the purchase amount, please.

Buyer: $39.00

Paddle Bot: It looks like you purchased Instant + Advanced Features from
shinywhitebox ltd on March 25th 2021 for $39.00.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: yes

Paddle Bot: Ok, one moment while I process your request
[Button]

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use cashrules20@icloud.com?
[Button]

Buyer: yes
```

---

### Ticket 67422 (line 2670, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Info, Mar 30, 2021, 14:32 GMT 1

Hallo,

i use  iSHowU Studio 2 on my iMac Big Sure.

License Key from 21-12-2016

I use the programme iShowU for videotutorials. I can not activate the clicking of the cursor. In the preference -> privacy -> Accessibility is iShowU Studio 2 active to "control the apps below to control your computer".

In the program defaults setting is under tabpage "Mouse" the mouseanimation style "MouseHalo" active.

What is missing i my system so i can see in the recording the mouseclicks?



best regards,

rein

--------------------------------
```

**Pre**:
```
Subject: ishowU

Donald J, Apr 1, 2021, 10:10 GMT 1

Dear Rein,

Thanks for getting in touch.

I'm sorry to learn about the issue you are having.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Rein with the issue described below.

- Customer Email: info@rein.be
- Order Number: 1066352

* * *
_**Original Email:**_
**Info**Tuesday 14:32
Hallo,
i use  iSHowU Studio 2 on my iMac Big Sure.
License Key from 21-12-2016
I use the programme iShowU for videotutorials. I can not activate the clicking of the cursor. In the preference -> privacy -> Accessibility is iShowU Studio 2 active to "control the apps below to control your computer".
In the program defaults setting is under tabpage "Mouse" the mouseanimation style "MouseHalo" active.
What is missing i my system so i can see in the recording the mouseclicks?
best regards,
rein

* * *

Kind Regards,
Donald

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Info, Mar 30, 2021, 14:32 GMT 1

Hallo,

i use  iSHowU Studio 2 on my iMac Big Sure.

License Key from 21-12-2016

I use the programme iShowU for videotutorials. I can not activate the clicking of the cursor. In the preference -> privacy -> Accessibility is iShowU Studio 2 active to "control the apps below to control your computer".

In the program defaults setting is under tabpage "Mouse" the mouseanimation style "MouseHalo" active.

What is missing i my system so i can see in the recording the mouseclicks?



best regards,

rein

--------------------------------
This email is a service from Paddle.









[KZV4QV-6XR6]
```

---

### Ticket 67484 (line 2714, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

youngh986@naver.com, Apr 7, 2021, 15:45 GMT 1



 I am a MacBook Air M1 user. I usually record the screen with iShowU Instant for mac and Quick Time Player. But when I turn on the recorded video, I hear the sound of "SWB Audio Capture not registered" every two minutes. I bought this app on April 7th, but I don't know why the sound keeps coming out. I also registered my license. Give them a hand. please..........



License Key

A7F3B4C5-CE18739C-1A508F0F-B7B8A93A-A123F886


 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg93F2MJKhSVYE-5pz3WYwK0IJE9sQsETdgZwOnDyVV58LHVctJLx4p6E12VHYCH41TaPgh1ylC9mBDddVbRBQBcjPFHgA2TSsFliSkcJOLRXnIRxMi7hAL4m3qPPWdp_KBGoFPTHnGi3UZ_EKoJII-2EYWHoED23Ue0xvETqAMKvNLcqkd4zxFu2sGXSGuoo1zyGKAKDCEcKt1bfqBLWdZOUJ0TwnbW-gUkkQQrfQEACvmwGl68nC4P-t_BXq5awXdjJK-u8bkkJKblzjj4gcXu6NGvkheoAE7f29A72T15QtgOv3-wa1a6wdHsobgDbaY4Jd2hmfIB3WIVA7qc9KwLPSNhbrehe9FHf3ZYKJKsiA)

 ![](https://mail.naver.com/readReceipt/notify/?img=1lecprl9WXvdKomsFo2lKxUdK6iSFo34aA2lFxu%2FFxulKqtwpxb9Mqt9a63gMX%2B0MogmKLl5WLl5pNiC740ThoRcp6wmtHICpz3npLloWrd%3D.gif)

--------------------------------
```

**Pre**:
```
Subject: When I record the screen through the app, it makes a sound.

Richmond C., Apr 9, 2021, 10:25 GMT 1

Dear Customer,

I appreciate your time in getting in touch with us.

Please accept my sincerest apology for the inconvenience.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: youngh986@naver.com
- Order Number: 24471400

* * *
_**Original Email:**_

**youngh986@naver.com**Wednesday 15:45
 I am a MacBook Air M1 user. I usually record the screen with iShowU Instant for mac and Quick Time Player. But when I turn on the recorded video, I hear the sound of "SWB Audio Capture not registered" every two minutes. I bought this app on April 7th, but I don't know why the sound keeps coming out. I also registered my license. Give them a hand. please..........
License Key
A7F3B4C5-CE18739C-1A508F0F-B7B8A93A-A123F886

* * *


Kind regards,
Richmond

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

youngh986@naver.com, Apr 7, 2021, 15:45 GMT 1



 I am a MacBook Air M1 user. I usually record the screen with iShowU Instant for mac and Quick Time Player. But when I turn on the recorded video, I hear the sound of "SWB Audio Capture not registered" every two minutes. I bought this app on April 7th, but I don't know why the sound keeps coming out. I also registered my license. Give them a hand. please..........



License Key

A7F3B4C5-CE18739C-1A508F0F-B7B8A93A-A123F886


 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg93F2MJKhSVYE-5pz3WYwK0IJE9sQsETdgZwOnDyVV58LHVctJLx4p6E12VHYCH41TaPgh1ylC9mBDddVbRBQBcjPFHgA2TSsFliSkcJOLRXnIRxMi7hAL4m3qPPWdp_KBGoFPTHnGi3UZ_EKoJII-2EYWHoED23Ue0xvETqAMKvNLcqkd4zxFu2sGXSGuoo1zyGKAKDCEcKt1bfqBLWdZOUJ0TwnbW-gUkkQQrfQEACvmwGl68nC4P-t_BXq5awXdjJK-u8bkkJKblzjj4gcXu6NGvkheoAE7f29A72T15QtgOv3-wa1a6wdHsobgDbaY4Jd2hmfIB3WIVA7qc9KwLPSNhbrehe9FHf3ZYKJKsiA)

 ![](https://mail.naver.com/readReceipt/notify/?img=1lecprl9WXvdKomsFo2lKxUdK6iSFo34aA2lFxu%2FFxulKqtwpxb9Mqt9a63gMX%2B0MogmKLl5WLl5pNiC740ThoRcp6wmtHICpz3npLloWrd%3D.gif)

--------------------------------
This email is a service from Paddle.









[XZVR5Z-W358]
```

---

### Ticket 67540 (line 2752, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

aaronscottmorse@gmail.com, Apr 17, 2021, 1:17 GMT 1

So I uninstalled the app and reinstalled just wanna make sure I still have all the features I am noticing SWB audio capture not working and I have upgraded the driver but nothing seems to be working or capturing any audio from my iOS device nothing at all actually
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jomarie R, Apr 18, 2021, 12:32 GMT 1

Hi there,

Thank you for your email.

Please be advised that 
```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: aaronscottmorse@gmail.com
- Order Number: 22532126


* * *
_**Original Email:**_
**aaronscottmorse@gmail.com**Yesterday 01:17
So I uninstalled the app and reinstalled just wanna make sure I still have all the features I am noticing SWB audio capture not working and I have upgraded the driver but nothing seems to be working or capturing any audio from my iOS device nothing at all actually

* * *
Jomarie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

aaronscottmorse@gmail.com, Apr 17, 2021, 1:17 GMT 1

So I uninstalled the app and reinstalled just wanna make sure I still have all the features I am noticing SWB audio capture not working and I have upgraded the driver but nothing seems to be working or capturing any audio from my iOS device nothing at all actually
```

---

### Ticket 67612 (line 2810, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

octoberdustin@gmail.com, Apr 25, 2021, 17:23 GMT 1

Hey Jay.



I appreciate the reply.



Is it possible to just get a refund?

The software just crashes on opening and I’ve tried installing it twice.



I’m the meantime I found another audio solution for my streaming, so I’ve trashed the files and installer. I won’t be using it.



If I can’t get a refund, that’s fine too. But I won’t be using the software.



Thanks

Dustin



--

----------------------------------------------

June Jay M., Apr 22, 2021, 2:05 GMT 1

Hi Dustin,

Thank you for getting in touch and I'm sorry to hear that you have experienced this issue.

Please note that Paddle is a software reseller and we help software companies around the world to sell their products. This is the reason you may see Paddle in your bank statement.

In order to assist you further, may we know if you encountered any errors while using the subscription? Could you please share a screenshot with us, so we can check this on our end?

We are looking forward to your kind response.

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

octoberdustin@gmail.com, Apr 20, 2021, 16:06 GMT 1

Hi, I just purchased this ishowu software, but it won't open on my mac.


can you help?



**Dustin Burnett**


octoberdustin@gmail.com

zaydewolf.com

iwantthatsound.com

dustinburnett.com





*CONFIDENTIALITY NOTICE : The information in this e-mail is confidential and privileged; it is intended for use solely by the individual or entity named as the recipient hereof. Disclosure, copying, distribution, or use of the contents of this e-mail by persons other than the intended recipient is strictly prohibited.*
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Katrina B, Apr 26, 2021, 23:35 GMT 1

Hi Dustin,

Thank you for getting back.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: octoberdustin@gmail.com
- Order Number: 24817807


* * *
**Customer's message:**

**octoberdustin@gmail.com**
Yesterday 17:23

Hey Jay.

I appreciate the reply.

Is it possible to just get a refund?
The software just crashes on opening and I’ve tried installing it twice.

I’m the meantime I found another audio solution for my streaming, so I’ve trashed the files and installer. I won’t be using it.

If I can’t get a refund, that’s fine too. But I won’t be using the software.

* * *


Kind Regards,
Katrina

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

octoberdustin@gmail.com, Apr 25, 2021, 17:23 GMT 1

Hey Jay.



I appreciate the reply.



Is it possible to just get a refund?

The software just crashes on opening and I’ve tried installing it twice.



I’m the meantime I found another audio solution for my streaming, so I’ve trashed the files and installer. I won’t be using it.



If I can’t get a refund, that’s fine too. But I won’t be using the software.



Thanks

Dustin



--

----------------------------------------------

June Jay M., Apr 22, 2021, 2:05 GMT 1

Hi Dustin,

Thank you for getting in touch and I'm sorry to hear that you have experienced this issue.

Please note that Paddle is a software reseller and we help software companies around the world to sell their products. This is the reason you may see Paddle in your bank statement.

In order to assist you further, may we know if you encountered any errors while using the subscription? Could you please share a screenshot with us, so we can check this on our end?

We are looking forward to your kind response.

Regards,
June Jay

Paddle Support | London, UK | Paddle.net

----------------------------------------------

octoberdustin@gmail.com, Apr 20, 2021, 16:06 GMT 1

Hi, I just purchased this ishowu software, but it won't open on my mac.


can you help?



**Dustin Burnett**


octoberdustin@gmail.com

zaydewolf.com

iwantthatsound.com

dustinburnett.com





*CONFIDENTIALITY NOTICE : The information in this e-mail is confidential and privileged; it is intended for use solely by the individual or entity named as the recipient hereof. Disclosure, copying, distribution, or use of the contents of this e-mail by persons other than the intended recipient is strictly prohibited.*
```

---

### Ticket 67647 (line 2836, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

branydg@gmail.com, May 2, 2021, 15:45 GMT 1

I was unable to record audio from my M1 Mac applications so I uninstalled the software and then reinstalled it.
Now it will not allow me to turn on advanced features .

Im not sure if I turned off the lincese before uninstalling then reinstalling iShowU.

Please help

 ![](cid:83FCD324-899F-4927-B39B-786C67499365)
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Joren A., May 3, 2021, 4:27 GMT 1

Hi Brany,

Thank you for your email and apologies for the inconvenience.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Brany with the issue described below.

- Customer Email: branydg@gmail.com
- Order Number: 24955159

* * *
_**Original Email:**_

**branydg@gmail.com**Yesterday 15:45
I was unable to record audio from my M1 Mac applications so I uninstalled the software and then reinstalled it.
Now it will not allow me to turn on advanced features .
Im not sure if I turned off the lincese before uninstalling then reinstalling iShowU.
Please help

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

branydg@gmail.com, May 2, 2021, 15:45 GMT 1

I was unable to record audio from my M1 Mac applications so I uninstalled the software and then reinstalled it.
Now it will not allow me to turn on advanced features .

Im not sure if I turned off the lincese before uninstalling then reinstalling iShowU.

Please help

 ![](cid:83FCD324-899F-4927-B39B-786C67499365)
```

---

### Ticket 67663 (line 2849, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Chris.Flood@powersouth.com, May 4, 2021, 0:51 GMT 1

Hello help@paddle!

First let me say I’ve enjoyed using iShowU HD for many years! It’s really helped out here and there!



Today I went to buy the iShowU Instant (+Advanced Features) and iShowU Studio 2 Bundle using my credit card directly. While the transaction was processing I got a**“404 Page Not Found”** message…, so I attempted my purchase again…, and again…, and so on… Then tried some other routes and got the same message. Eventually I went the PayPal route and had success! Early on I checked my email for a receipt, but didn’t see one and so thought none of my attempted purchases were going through. I was wrong. I had no idea I was making multiple purchases of the same software. I only need 1 copy of iShowU Instant Advanced Features & iShowU Studio 2. Listed below are what I believe are my purchases and the License Keys that go with them:



** **

**(1) Order confirmation #25170783 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 1024C5E5-78B1BDA5-B78B06B2-489012B9-D3769512**

**iShowU Instant Advanced Features License Key: 3E99B9DF-E3D9F77D-CE58528A-7EB3349C-75F2B88A**

**iShowU Studio 2 License Key: 9BBAB625-6BE18BAF-EAADA0C5-DBEC7978-38E800D8**

** **

**(2) Order confirmation #25170830 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: FA968C27-F09E8725-7AEE255C-C3A62837-AE369CF7**

**iShowU Instant Advanced Features License Key: DECBCCFC-2DBC186E-892077B3-0A07FF92-C8EB9A79**

**iShowU Studio 2 License Key: 3AB8E166-ABC270A3-9E7FA2D8-E7415D09-9B539C91**

** **

**(3) Order confirmation #25170927 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 66C47ACD-A95B1534-71558F10-CB414EEF-D36E08DA**

**iShowU Instant Advanced Features License Key: 8307F129-60DA94AE-606D8D3C-53F3EA84-F36F85FE**

**iShowU Studio 2 License Key: 933B88C8-E4DBFFC4-97346528-230F6DBD-68257FDF**

** **

**(4) Order confirmation #25171021 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 2EFA0A10-BEDD32D5-BC82E591-511C3585-7E085EE9**

**iShowU Instant Advanced Features License Key: 640D716F-B778CDF8-1E61EBA0-36B6421F-93A31E23**

**iShowU Studio 2 License Key: 8CCA8C0D-2BE1B020-6D864F9C-DFFA11A8-A2A0141B**

** **

**(5) Order confirmation #25171175 (Used PayPal & Everything Worked As Normal –  iShowU Studio 2 Installed)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: No License Key Received**

**iShowU Instant Advanced Features License Key: No License Key Received**

**iShowU Studio 2 License Key: 87C4F278-5EDA5C09-B69A5ED3-65317463-417C5A07**This is what I have Installed on my computer****

** **

**As mentioned earlier, we don’t need multiple copies of the software right now, just one copy of the bundle: iShowU Instant Advanced Features/iShowU Studio 2. It’d be great if we could cancel the 4 transactions that had the error message; let us keep the copy of iShowU Studio 2 with the License Key we have installed and are using now; and either issue us another key for iShowU Instant Advanced Features or let us know which of the above License Keys we could use.**

** **

**If you have any questions, I can be reached at this email addresschris.flood@powersouth.com or by phone at: 334-427-3488 (Desk) or 334-343-1413 (Mobile). Whatever we need to do, please don’t cancel the License Key I’m using right now – I need it to record a meeting early in the morning tomorrow!**

** **

**Thanks for your help,**

**Chris**

** **

** **



This e-mail message and all attachments transmitted with it may contain legally privileged and confidential information intended solely for the use of the addressee. If the reader of this message is not the intended recipient, you are hereby notified that any reading, dissemination, distribution, copying, or other use of this message or its attachments is strictly prohibited. If you have received this message in error or no longer wish to receive e-mail from this sender, please forward a copy of this message to abuse@powersouth.com to notify the sender or to be removed from the sender's distribution list.

--------------------------------
```

**Pre**:
```
Subject: PowerSouth Energy Cooperative-Accidently Made Multiple Purchases

Stanley J, May 5, 2021, 10:34 GMT 1

Dear Chris,

Thanks for getting in touch.

I am sorry to hear you've experienced a duplicate charge.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: chris.flood@powersouth.com
- Order Number: 25170783, 25170927, 25171175, 25171021 and 25170830.

* * *
**Customer's message:**
Chris.Flood@powersouth.comYesterday 00:51
Hello help@paddle!
First let me say I’ve enjoyed using iShowU HD for many years! It’s really helped out here and there!
Today I went to buy the iShowU Instant (+Advanced Features) and iShowU Studio 2 Bundle using my credit card directly. While the transaction was processing I got a “404 Page Not Found” message…, so I attempted my purchase again…, and again…, and so on… Then tried some other routes and got the same message. Eventually I went the PayPal route and had success! Early on I checked my email for a receipt, but didn’t see one and so thought none of my attempted purchases were going through. I was wrong. I had no idea I was making multiple purchases of the same software. I only need 1 copy of iShowU Instant Advanced Features & iShowU Studio 2. Listed below are what I believe are my purchases and the License Keys that go with them:

(1) Order confirmation #25170783 (Transaction done through iShowU website|404 Error/Message)
Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle
iShowU Instant License Key: 1024C5E5-78B1BDA5-B78B06B2-489012B9-D3769512
iShowU Instant Advanced Features License Key: 3E99B9DF-E3D9F77D-CE58528A-7EB3349C-75F2B88A
iShowU Studio 2 License Key: 9BBAB625-6BE18BAF-EAADA0C5-DBEC7978-38E800D8

(2) Order confirmation #25170830 (Transaction done through iShowU website|404 Error/Message)
Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle
iShowU Instant License Key: FA968C27-F09E8725-7AEE255C-C3A62837-AE369CF7
iShowU Instant Advanced Features License Key: DECBCCFC-2DBC186E-892077B3-0A07FF92-C8EB9A79
iShowU Studio 2 License Key: 3AB8E166-ABC270A3-9E7FA2D8-E7415D09-9B539C91

(3) Order confirmation #25170927 (Transaction done through iShowU website|404 Error/Message)
Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle
iShowU Instant License Key: 66C47ACD-A95B1534-71558F10-CB414EEF-D36E08DA
iShowU Instant Advanced Features License Key: 8307F129-60DA94AE-606D8D3C-53F3EA84-F36F85FE
iShowU Studio 2 License Key: 933B88C8-E4DBFFC4-97346528-230F6DBD-68257FDF

(4) Order confirmation #25171021 (Transaction done through iShowU website|404 Error/Message)
Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle
iShowU Instant License Key: 2EFA0A10-BEDD32D5-BC82E591-511C3585-7E085EE9
iShowU Instant Advanced Features License Key: 640D716F-B778CDF8-1E61EBA0-36B6421F-93A31E23
iShowU Studio 2 License Key: 8CCA8C0D-2BE1B020-6D864F9C-DFFA11A8-A2A0141B

(5) Order confirmation #25171175 (Used PayPal & Everything Worked As Normal –  iShowU Studio 2 Installed)
Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle
iShowU Instant License Key: No License Key Received
iShowU Instant Advanced Features License Key: No License Key Received
iShowU Studio 2 License Key: 87C4F278-5EDA5C09-B69A5ED3-65317463-417C5A07 **This is what I have Installed on my computer**

As mentioned earlier, we don’t need multiple copies of the software right now, just one copy of the bundle: iShowU Instant Advanced Features/iShowU Studio 2. It’d be great if we could cancel the 4 transactions that had the error message; let us keep the copy of iShowU Studio 2 with the License Key we have installed and are using now; and either issue us another key for iShowU Instant Advanced Features or let us know which of the above License Keys we could use.

If you have any questions, I can be reached at this email address chris.flood@powersouth.com or by phone at: 334-427-3488 (Desk) or 334-343-1413 (Mobile). Whatever we need to do, please don’t cancel the License Key I’m using right now – I need it to record a meeting early in the morning tomorrow!

Thanks for your help,
Chris

* * *

Kind Regards,
Stanley

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Chris.Flood@powersouth.com, May 4, 2021, 0:51 GMT 1

Hello help@paddle!

First let me say I’ve enjoyed using iShowU HD for many years! It’s really helped out here and there!



Today I went to buy the iShowU Instant (+Advanced Features) and iShowU Studio 2 Bundle using my credit card directly. While the transaction was processing I got a**“404 Page Not Found”** message…, so I attempted my purchase again…, and again…, and so on… Then tried some other routes and got the same message. Eventually I went the PayPal route and had success! Early on I checked my email for a receipt, but didn’t see one and so thought none of my attempted purchases were going through. I was wrong. I had no idea I was making multiple purchases of the same software. I only need 1 copy of iShowU Instant Advanced Features & iShowU Studio 2. Listed below are what I believe are my purchases and the License Keys that go with them:



** **

**(1) Order confirmation #25170783 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 1024C5E5-78B1BDA5-B78B06B2-489012B9-D3769512**

**iShowU Instant Advanced Features License Key: 3E99B9DF-E3D9F77D-CE58528A-7EB3349C-75F2B88A**

**iShowU Studio 2 License Key: 9BBAB625-6BE18BAF-EAADA0C5-DBEC7978-38E800D8**

** **

**(2) Order confirmation #25170830 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: FA968C27-F09E8725-7AEE255C-C3A62837-AE369CF7**

**iShowU Instant Advanced Features License Key: DECBCCFC-2DBC186E-892077B3-0A07FF92-C8EB9A79**

**iShowU Studio 2 License Key: 3AB8E166-ABC270A3-9E7FA2D8-E7415D09-9B539C91**

** **

**(3) Order confirmation #25170927 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 66C47ACD-A95B1534-71558F10-CB414EEF-D36E08DA**

**iShowU Instant Advanced Features License Key: 8307F129-60DA94AE-606D8D3C-53F3EA84-F36F85FE**

**iShowU Studio 2 License Key: 933B88C8-E4DBFFC4-97346528-230F6DBD-68257FDF**

** **

**(4) Order confirmation #25171021 (Transaction done through iShowU website|404 Error/Message)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: 2EFA0A10-BEDD32D5-BC82E591-511C3585-7E085EE9**

**iShowU Instant Advanced Features License Key: 640D716F-B778CDF8-1E61EBA0-36B6421F-93A31E23**

**iShowU Studio 2 License Key: 8CCA8C0D-2BE1B020-6D864F9C-DFFA11A8-A2A0141B**

** **

**(5) Order confirmation #25171175 (Used PayPal & Everything Worked As Normal –  iShowU Studio 2 Installed)**

**Purchase: iShowU Instant (+ Advanced Features) and iShowU Studio 2 Bundle**

**iShowU Instant License Key: No License Key Received**

**iShowU Instant Advanced Features License Key: No License Key Received**

**iShowU Studio 2 License Key: 87C4F278-5EDA5C09-B69A5ED3-65317463-417C5A07**This is what I have Installed on my computer****

** **

**As mentioned earlier, we don’t need multiple copies of the software right now, just one copy of the bundle: iShowU Instant Advanced Features/iShowU Studio 2. It’d be great if we could cancel the 4 transactions that had the error message; let us keep the copy of iShowU Studio 2 with the License Key we have installed and are using now; and either issue us another key for iShowU Instant Advanced Features or let us know which of the above License Keys we could use.**

** **

**If you have any questions, I can be reached at this email addresschris.flood@powersouth.com or by phone at: 334-427-3488 (Desk) or 334-343-1413 (Mobile). Whatever we need to do, please don’t cancel the License Key I’m using right now – I need it to record a meeting early in the morning tomorrow!**

** **

**Thanks for your help,**

**Chris**

** **

** **



This e-mail message and all attachments transmitted with it may contain legally privileged and confidential information intended solely for the use of the addressee. If the reader of this message is not the intended recipient, you are hereby notified that any reading, dissemination, distribution, copying, or other use of this message or its attachments is strictly prohibited. If you have received this message in error or no longer wish to receive e-mail from this sender, please forward a copy of this message to abuse@powersouth.com to notify the sender or to be removed from the sender's distribution list.

--------------------------------
This email is a service from Paddle.









[WV6KD3-4Q6X]
```

---

### Ticket 67757 (line 2910, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 25566250

Hi Anders,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Anders with the issue
described below.


- Customer Email: anders@thinque.com.au
- Order Number: 25566250
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Can you provide a refund

Paddle Bot: Can you confirm which of these you mean?
[Button]I have a question about VAT. | I'd like to request a refund. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: anders@thinque.com.au

Paddle Bot: I need the purchase amount, please.

Buyer: 26.40

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
May 18th 2021 for $26.40.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: Yes pls

Paddle Bot: Ok, one moment while I process your request
[Button]

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: Sure thanks

Paddle Bot: You're welcome!

Paddle Bot: Would you like me to email them for you?

Buyer: Yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use anders@thinque.com.au?
[Button]

Buyer: yes
```

---

### Ticket 67764 (line 2915, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

anders@thinque.com.au, May 18, 2021, 6:17 GMT 1

Thanks


Kino is emailing you ![Screen Shot 2021-05-18 at 3.16.05 pm.png](https://help.paddle.com/attachments/token/GE3jbBml1eZjVxTk6T548iQWO/?name=Screen Shot 2021-05-18 at 3.16.05 pm.png)




Anders Sörman-Nilsson
_Managing Director_
Thinque
p: +61 8091 0846
m: +61 415181714
w:http://anderssorman-nilsson.com   e: anders@thinque.com
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Emella Del Valle, May 19, 2021, 12:41 GMT 1

Dear Anders,

I'll be happy to help you today.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: anders@thinque.com.au
- Order Number: 25566250

* * *
_**Customer's message:**_

_
* * *

Kind regards,
Emella

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

anders@thinque.com.au, May 18, 2021, 6:17 GMT 1

Thanks


Kino is emailing you ![Screen Shot 2021-05-18 at 3.16.05 pm.png](https://help.paddle.com/attachments/token/GE3jbBml1eZjVxTk6T548iQWO/?name=Screen Shot 2021-05-18 at 3.16.05 pm.png)




Anders Sörman-Nilsson
_Managing Director_
Thinque
p: +61 8091 0846
m: +61 415181714
w:http://anderssorman-nilsson.com   e: anders@thinque.com
```

---

### Ticket 67786 (line 2931, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

david.barnesdj@gmail.com, May 21, 2021, 17:15 GMT 1

I just ordered the advanced features but the download screen won't come up. Can you send me a direct link
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Charleen G, May 23, 2021, 3:34 GMT 1

Hi David,

I'm sorry that you're having trouble downloading **Advanced Features.**


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist David with the issue described below.

- Customer Email: david.barnesdj@gmail.com
- Order Number: 25663514

* * *
_**Original Email:**_

I just ordered the advanced features but the download screen won't come up. Can you send me a direct link

* * *

Charleen

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

david.barnesdj@gmail.com, May 21, 2021, 17:15 GMT 1

I just ordered the advanced features but the download screen won't come up. Can you send me a direct link
```

---

### Ticket 67794 (line 2936, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jastly C, May 24, 2021, 22:32 GMT 1

Hi there,

Thank you for getting in touch and I am sorry to hear about the issue.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: acousticmind@gmail.com
- Order Number: 25719911


* * *
_**Original Email:**_
**acousticmind@gmail.com**Yesterday 18:58
 ![](https://tr.cloudmagic.com/h/v6/emailtag/tag/2.0/1621835524/fdbd56fd6944f3dc4aed563c6c2e7f3a/5/ae733f9406862d270d9b41060cba80d4/3b1e67f5afc1445c11ae8296f037ff66/3f9deaddcd90263ddd67a6327455c51b/newton.gif)Hi,
I purchased the license, received the key by email and entered it, but I only see the following error message. Please let me use all the features quickly.

We were unable to complete the license activation of the requested product.

/
--------------------------------
This email is a service from Paddle.









[XZ3MM6-D34O]
```

---

### Ticket 67797 (line 2939, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 25765668

Hi Benjamin,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Benjamin with the issue
described below.


- Customer Email: cecchiniba80@gmail.com
- Order Number: 25765668
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Hey Kino! I need a full refund for my purchase of IShowU Instant

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: cecchiniba80@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: $24.00

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
May 25th 2021 for $24.00.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: Yes please. Thank you!

Paddle Bot: Ok, one moment while I process your request
[Button]

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: Yes please.

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use cecchiniba80@gmail.com?
[Button]

Buyer: yes.
```

---

### Ticket 67810 (line 2948, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 25823711

Hi Bell,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bell with the issue
described below.


- Customer Email: kswack@gmail.com
- Order Number: 25823711
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I would like a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: kswack@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 79.00

Paddle Bot: It looks like you purchased iShowU Instant (+ Advanced Features) and
iShowU Studio 2 from shinywhitebox ltd on May 27th 2021 for $79.00.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: yes please

Paddle Bot: Ok, one moment while I process your request
[Button]

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes please

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use kswack@gmail.com?
[Button]

Buyer: yes
```

---

### Ticket 67908 (line 3013, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a service from Paddle.









[Q5OED3-737X]
```

---

### Ticket 67926 (line 3025, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant (+ Advanced Features) and iShowU Studio 2 Paddle.com Order

yaoguang.tang@gmail.com, Jun 14, 2021, 19:25 GMT 1



My questions is that

‘my license could both use in windows10 and Mac OSX in the same time ’？



Zendesk Admin (Paddle) <assist@paddle.com>於 2021年6月11日 週五，01:59寫道：

----------------------------------------------

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a service from Paddle.









[Q5OED3-737X]
```

---

### Ticket 67926 (line 3025, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
```

**Pre**:
```
Daryl N, Jun 16, 2021, 3:27 GMT 1

Hi Yaoguang,

Thank you for getting back to us. I understand how important it is to have this issue resolved as soon as possible.

Just to set a proper expectation for you, the vendor (support@shinywhitebox.com) usually responds within 3-5 business days from the time of escalation. I appreciate your patience, as we give them time to respond to your concern. In case there is no response after this timeframe, please let me know so I can make the appropriate follow-up.

Alternatively, please submit a ticket through their weblink at https://support.shinywhitebox.com/hc/en-us/requests/new.

Thank you again for your patience and understanding.

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net

----------------------------------------------

yaoguang.tang@gmail.com, Jun 14, 2021, 19:25 GMT 1



My questions is that

‘my license could both use in windows10 and Mac OSX in the same time ’？



Zendesk Admin (Paddle) <assist@paddle.com>於 2021年6月11日 週五，01:59寫道：

----------------------------------------------

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a service from Paddle.









[Q5OED3-737X]
```

---

### Ticket 67926 (line 3025, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
```

**Pre**:
```
yaoguang.tang@gmail.com, Jun 18, 2021, 19:59 GMT 1

I already installed iShowU in my desktop iMAC successfully.
But I could install iShowU in my notebook Macbook.



Is It been limited to installed on only one computer ?



Daryl N (Paddle) <assist@paddle.com> 於 2021年6月16日 週三 上午10:27寫道：

----------------------------------------------

Daryl N, Jun 16, 2021, 3:27 GMT 1

Hi Yaoguang,

Thank you for getting back to us. I understand how important it is to have this issue resolved as soon as possible.

Just to set a proper expectation for you, the vendor (support@shinywhitebox.com) usually responds within 3-5 business days from the time of escalation. I appreciate your patience, as we give them time to respond to your concern. In case there is no response after this timeframe, please let me know so I can make the appropriate follow-up.

Alternatively, please submit a ticket through their weblink at https://support.shinywhitebox.com/hc/en-us/requests/new.

Thank you again for your patience and understanding.

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net

----------------------------------------------

yaoguang.tang@gmail.com, Jun 14, 2021, 19:25 GMT 1



My questions is that

‘my license could both use in windows10 and Mac OSX in the same time ’？



Zendesk Admin (Paddle) <assist@paddle.com>於 2021年6月11日 週五，01:59寫道：

----------------------------------------------

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a service from Paddle.









[Q5OED3-737X]
```

---

### Ticket 67926 (line 3025, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
```

**Pre**:
```
Emella Del Valle, Jun 19, 2021, 16:23 GMT 1

Dear customer,

Thank you for reaching out.

I'm sorry to hear that you have yet to receive a response to your concern.

To our Partner, please see the buyer's follow-up email.

* * *
**yaoguang.tang@gmail.com**Yesterday 19:59
I already installed iShowU in my desktop iMAC successfully.
But I could install iShowU in my notebook Macbook.

Is It been limited to installed on only one computer ?

* * *

Kind regards,
Emella

Paddle Support | London, UK | Paddle.net

----------------------------------------------

yaoguang.tang@gmail.com, Jun 18, 2021, 19:59 GMT 1

I already installed iShowU in my desktop iMAC successfully.
But I could install iShowU in my notebook Macbook.



Is It been limited to installed on only one computer ?



Daryl N (Paddle) <assist@paddle.com> 於 2021年6月16日 週三 上午10:27寫道：

----------------------------------------------

Daryl N, Jun 16, 2021, 3:27 GMT 1

Hi Yaoguang,

Thank you for getting back to us. I understand how important it is to have this issue resolved as soon as possible.

Just to set a proper expectation for you, the vendor (support@shinywhitebox.com) usually responds within 3-5 business days from the time of escalation. I appreciate your patience, as we give them time to respond to your concern. In case there is no response after this timeframe, please let me know so I can make the appropriate follow-up.

Alternatively, please submit a ticket through their weblink at https://support.shinywhitebox.com/hc/en-us/requests/new.

Thank you again for your patience and understanding.

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net

----------------------------------------------

yaoguang.tang@gmail.com, Jun 14, 2021, 19:25 GMT 1



My questions is that

‘my license could both use in windows10 and Mac OSX in the same time ’？



Zendesk Admin (Paddle) <assist@paddle.com>於 2021年6月11日 週五，01:59寫道：

----------------------------------------------

Daryl N, Jun 11, 2021, 10:49 GMT 1

Hi Yaoguang,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team (support@shinywhitebox.com) who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Yaoguang with the issue described below.

- Customer Email: yaoguang.tang@gmail.com
- Order Number: 26129150

* * *
_**Original Email:**_
**yaoguang.tang@gmail.com**Yesterday 18:59
I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?

* * *

Kind regards,
Daryl

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

yaoguang.tang@gmail.com, Jun 10, 2021, 18:59 GMT 1

I have 1 PC and 1 Mac & 1 Macbook,
If I need to record the PC's application ,  could I re-install in PC Windows?



Regards



Paddle <help@paddle.com> 202168 11:51

--------------------------------
This email is a service from Paddle.









[Q5OED3-737X]
```

---

### Ticket 67941 (line 3033, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

bobbykidd@hotmail.com, Jun 16, 2021, 5:18 GMT 1

Hey guys,



I just purchased  ishowU Instant Advanced features but never got a download button. I had another email with just IshowU Instant and it had a separate license key that is different to this one and when iwent to download it with this key it was unable to do so.

Can you please send me a download link to what i paid for with the Advanced Features. Many thanks



Regards,

Bobby kidd



* * *

**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, 16 June 2021 1:55 PM
**To:** bobbykidd@hotmail.com <bobbykidd@hotmail.com>
**Subject:** Your Instant + Advanced Features Paddle.com Order


 ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
Your Paddle Order

 ![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)
iShowU Instant Advanced Features

shinywhitebox ltd



License Key

C533C441-B32535CD-1378AE02-12F59106-1435ED16



Instructions & Information

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fieldswithin the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
Any problems? Just reply to this email.






 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9_JVEgn2IFH4Qqe9LBFrMp-K2xNUktILi5eJzR3FUlWi-P5_dL1OUtAS0OBcmRO3ChMygHZ65W_zjPLKuYAybKAHzkiha2w_3IXiHRBFx4RorsZKcJEbcOMsvlJoJnfm7q3h1yVQQuaKqFy0kY4YDzrpNuiScSaKCZa89x2ywt5uole1qZxpYk-GjW-1Jh4Is0Q0xuW9vlMVEXuoNUTaIkr33Qj14V6DYoDEmPh_qhO0uKl2Wtz_ZGp0K8jaDPFhXGBTMOfmugQIPJuzW3BHGcylLMRm5kcPktf18GeaVUH6Fs2Xz2eNLDTc83otJqhAGiBjFFWgZW2FzXQWea_mtiFIQZvKDj7hxcEkzkyuHNVOKeRPIfQVeY3eGT0fjYrGo)

--------------------------------
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Joren A., Jun 16, 2021, 5:41 GMT 1

Hi Bobby,

Thank you for your email regarding the download link.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Bobby with the issue described below.

- Customer Email: bobbykidd@hotmail.com
- Order Number: 26325058

* * *
_**Original Email:**_

**bobbykidd@hotmail.com **21 minutes ago

Hey guys,

I just purchased ishowU Instant Advanced features but never got a download button. I had another email with just IshowU Instant and it had a separate license key that is different to this one and when iwent to download it with this key it was unable to do so.
Can you please send me a download link to what i paid for with the Advanced Features. Many thanks

Regards,
Bobby Kidd

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

bobbykidd@hotmail.com, Jun 16, 2021, 5:18 GMT 1

Hey guys,



I just purchased  ishowU Instant Advanced features but never got a download button. I had another email with just IshowU Instant and it had a separate license key that is different to this one and when iwent to download it with this key it was unable to do so.

Can you please send me a download link to what i paid for with the Advanced Features. Many thanks



Regards,

Bobby kidd



* * *

**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, 16 June 2021 1:55 PM
**To:** bobbykidd@hotmail.com <bobbykidd@hotmail.com>
**Subject:** Your Instant + Advanced Features Paddle.com Order


 ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
Your Paddle Order

 ![](https://paddle.s3.amazonaws.com/user/11223/mYjFZAh7Qa2WnKa0vxVT_icon_with_shadow.png)
iShowU Instant Advanced Features

shinywhitebox ltd



License Key

C533C441-B32535CD-1378AE02-12F59106-1435ED16



Instructions & Information

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fieldswithin the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
Any problems? Just reply to this email.






 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9_JVEgn2IFH4Qqe9LBFrMp-K2xNUktILi5eJzR3FUlWi-P5_dL1OUtAS0OBcmRO3ChMygHZ65W_zjPLKuYAybKAHzkiha2w_3IXiHRBFx4RorsZKcJEbcOMsvlJoJnfm7q3h1yVQQuaKqFy0kY4YDzrpNuiScSaKCZa89x2ywt5uole1qZxpYk-GjW-1Jh4Is0Q0xuW9vlMVEXuoNUTaIkr33Qj14V6DYoDEmPh_qhO0uKl2Wtz_ZGp0K8jaDPFhXGBTMOfmugQIPJuzW3BHGcylLMRm5kcPktf18GeaVUH6Fs2Xz2eNLDTc83otJqhAGiBjFFWgZW2FzXQWea_mtiFIQZvKDj7hxcEkzkyuHNVOKeRPIfQVeY3eGT0fjYrGo)

--------------------------------
This email is a service from Paddle.









[7O2OEL-3V6G]
```

---

### Ticket 67957 (line 3046, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 26406609

Hi Bernard,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Bernard with the issue
described below.


- Customer Email: bpollardjr31@gmail.com
- Order Number: 26406609
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I need to the purchase I just made canceled

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: bpollardjr31@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 42.80

Paddle Bot: It looks like you purchased Instant + Advanced Features from
shinywhitebox ltd on June 18th 2021 for $42.80.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: Yes

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: Yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use bpollardjr31@gmail.com?

Buyer: Yes
```

---

### Ticket 67972 (line 3051, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

Zendesk Admin, Jun 16, 2021, 11:55 GMT 1

Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Bot: Have a different question? Just ask.

User: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software.

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: bobbykidd@hotmail.com

Bot: I've forwarded your message. You'll hear back soon.

User: however that's not very helpful as I already raised it and I'm still waiting

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: typical response....im talking to a machine

Bot: Sorry, I didn't quite get that.
[Button]

Bot: What email should we use to contact you?

Paddle Support | London, UK | Paddle.net

----------------------------------------------

bobbykidd@hotmail.com, Jun 16, 2021, 10:49 GMT 1

Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Bot: Have a different question? Just ask.

User: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software.

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: bobbykidd@hotmail.com

--------------------------------
```

**Pre**:
```
Subject: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iSh...

Camille J., Jun 21, 2021, 0:57 GMT 1

Hi there,

Thank you for getting in touch. We are hoping that you're doing fine despite the global situation.

Sorry to hear that there is no download link for the advanced feature.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the buyer with the issue described below.

- Customer Email: bobbykidd@hotmail.com
- Order Number: 26325058

* * *
_**Original Email:**_

_**bobbykidd@hotmail.com **Wednesday 10:49_


_I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software._

* * *
Have a marvelous day and stay safe!

Sincerely,
Camille

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

Zendesk Admin, Jun 16, 2021, 11:55 GMT 1

Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Bot: Have a different question? Just ask.

User: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software.

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: bobbykidd@hotmail.com

Bot: I've forwarded your message. You'll hear back soon.

User: however that's not very helpful as I already raised it and I'm still waiting

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: typical response....im talking to a machine

Bot: Sorry, I didn't quite get that.
[Button]

Bot: What email should we use to contact you?

Paddle Support | London, UK | Paddle.net

----------------------------------------------

bobbykidd@hotmail.com, Jun 16, 2021, 10:49 GMT 1

Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Bot: Have a different question? Just ask.

User: I purchased iShowU Instant Advanced Features but only got the license key but no download link. then I received a license and download link for iShowU Instant... but I didn't purchase the standard product. could you please re resend the download link to the correct software.

Bot: Sorry, I'm not able to help you with licenses.

Bot: To help you with this request, I'll need to pass it along to a member of our team. We'll reply by email as soon as possible.
[Button]

Bot: What email should we use to contact you?

User: bobbykidd@hotmail.com

--------------------------------
This email is a service from Paddle.









[XZ3ZX2-QZ0K]
```

---

### Ticket 68227 (line 3191, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

ineumeyer@gmail.com, Jul 21, 2021, 18:59 GMT 1

Thanks.


========================
Ian Neumeyer

ineumeyer@gmail.com

========================



_CONFIDENTIALITY NOTICE -- This email is intended only for the person(s) named in the message header. Unless otherwise indicated, it contains information that is confidential, privileged and/or exempt from disclosure under applicable law. If you have received this message in error, please notify the sender of the error and delete the message. Thank you._
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Renz D, Aug 4, 2021, 17:52 GMT 1

Hi Ian,

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Ian with the issue described below. Please also note that we have tried testing the license and we've received the same error.

- Customer Email: ineumeyer@gmail.com
- Order Number: **24777679**


* * *
_**Original Email:**_

**ineumeyer@gmail.com **Jul 20 06:16

Yes, here you go:

 ![](https://help.paddle.com/attachments/token/rdmnkOug0BW44EoKvhl7seQJs/?name=Image 2021-07-17 at 18.59.jpg)

========================
Ian Neumeyer
ineumeyer@gmail.com


* * *
Kind regards,
Renz

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

ineumeyer@gmail.com, Jul 21, 2021, 18:59 GMT 1

Thanks.


========================
Ian Neumeyer

ineumeyer@gmail.com

========================



_CONFIDENTIALITY NOTICE -- This email is intended only for the person(s) named in the message header. Unless otherwise indicated, it contains information that is confidential, privileged and/or exempt from disclosure under applicable law. If you have received this message in error, please notify the sender of the error and delete the message. Thank you._
```

---

### Ticket 68290 (line 3225, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

calvinm1222@gmail.com, Aug 16, 2021, 15:19 GMT 1

I purchased iShowU instant Nov 2019 - Transaction code 50N51559GA9366905 through PayPal. I recent deleted all software on my computer and in the progress in adding them back to the new computer. Please help. I can seen you a screenshot of the PayPal receipt if you need it.
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

Joren A., Aug 17, 2021, 3:02 GMT 1

Hi Calvin,

Thank you for your email regarding your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Calvin with the issue described below.

- Customer Email: calvinm1222@gmail.com
- Order Number: 10431001

* * *
_**Original Email:**_

**calvinm1222@gmail.com **Yesterday 15:19
I purchased iShowU instant Nov 2019 - Transaction code 50N51559GA9366905 through PayPal. I recent deleted all software on my computer and in the progress in adding them back to the new computer. Please help. I can seen you a screenshot of the PayPal receipt if you need it.

* * *

Joren

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

calvinm1222@gmail.com, Aug 16, 2021, 15:19 GMT 1

I purchased iShowU instant Nov 2019 - Transaction code 50N51559GA9366905 through PayPal. I recent deleted all software on my computer and in the progress in adding them back to the new computer. Please help. I can seen you a screenshot of the PayPal receipt if you need it.
```

---

### Ticket 68369 (line 3263, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

kentandcooper@gmail.com, Aug 22, 2021, 22:34 GMT 1

Dear Paddle,



iShowU Instant has been working great, but recently the sound has been going out of sync on recordings after about five minutes. I have reinstalled the software but the gremlin remains.



The computer is working otherwise fine and we have not loaded any new software.



The details of my computer I attach below.



 ![](cid:7B84C02E-3AE1-42D6-A78F-166A4CD17462@home)



I look forward to hearing your suggestions on fixing the problem.



Kind regards





Alexander





Kentandcooper@gmail.com
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Sarah Jane Alcoseba, Aug 24, 2021, 13:54 GMT 1

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: kentandcooper@gmail.com
- Order Number: 23735073

* * *
_**Original Email:**_

**kentandcooper@gmail.com**Sunday 22:34
Dear Paddle,

iShowU Instant has been working great, but recently the sound has been going out of sync on recordings after about five minutes. I have reinstalled the software but the gremlin remains.

The computer is working otherwise fine and we have not loaded any new software.

The details of my computer I attach below.

I look forward to hearing your suggestions on fixing the problem.

Kind regards

Alexander

* * *

Kind regards,
Sarah

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

kentandcooper@gmail.com, Aug 22, 2021, 22:34 GMT 1

Dear Paddle,



iShowU Instant has been working great, but recently the sound has been going out of sync on recordings after about five minutes. I have reinstalled the software but the gremlin remains.



The computer is working otherwise fine and we have not loaded any new software.



The details of my computer I attach below.



 ![](cid:7B84C02E-3AE1-42D6-A78F-166A4CD17462@home)



I look forward to hearing your suggestions on fixing the problem.



Kind regards





Alexander





Kentandcooper@gmail.com
```

---

### Ticket 68370 (line 3264, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

studio@lydiavilppu.com, Aug 23, 2021, 1:36 GMT 1

I purchased a license for Advanced features. I have just switched from an iMac to an M1 MacBook Air which has a screen resolution of 1440x900.
When I try to capture full screen and output to 1080p, Apple Pro Res I get a black border around a 1440x900 image. How can I capture full screen and have it render out at 1920x1080 without the black border?





--------------------------------
```

**Pre**:
```
Subject: Fwd: Your shinywhitebox ltd Purchases

Beverly P., Aug 24, 2021, 19:21 GMT 1

Hi there,

Thank you for reaching out. I hope this email finds you well.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: studio@lydiavilppu.com
- Order Number: 28103506

* * *
_**Original Email:**_
**studio@lydiavilppu.com **Yesterday 01:36
I purchased a license for Advanced features. I have just switched from an iMac to an M1 MacBook Air which has a screen resolution of 1440x900.
When I try to capture full screen and output to 1080p, Apple Pro Res I get a black border around a 1440x900 image. How can I capture full screen and have it render out at 1920x1080 without the black border?

* * *

Sincerely,
Beverly

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

studio@lydiavilppu.com, Aug 23, 2021, 1:36 GMT 1

I purchased a license for Advanced features. I have just switched from an iMac to an M1 MacBook Air which has a screen resolution of 1440x900.
When I try to capture full screen and output to 1080p, Apple Pro Res I get a black border around a 1440x900 image. How can I capture full screen and have it render out at 1920x1080 without the black border?





--------------------------------
This email is a service from Paddle.









[3QV4VV-8E6V]
```

---

### Ticket 68379 (line 3268, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

benjamin@opwm.com.au, Aug 24, 2021, 3:03 GMT 1

iShowU Instant Advanced Features

Hello,

I purchased this software and received two licence keys.

I used the IShow licence key.

Can you please help me add the below licence key so I can activate the advanced features.

Thank you.



**From:** Paddle <help@paddle.com>
**Date:** Tuesday, 24 August 2021 at 11:16 am
**To:** Benjamin Jessop <benjamin@opwm.com.au>
**Subject:** Your Instant + Advanced Features Paddle.com Order



![Image removed by sender.](cid:~WRD0004.jpg)

**Your Paddle Order**

![Image removed by sender.](cid:~WRD0004.jpg)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

5996185E-DE238A50-2661CC80-5053FE25-C5290202



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![Image removed by sender.](cid:~WRD0004.jpg)

* * *

Message protected by MailGuard: e-mail anti-virus, anti-spam and content filtering.
http://www.mailguard.com.au

Report this message as spam




* * *
Message protected by MailGuard: e-mail anti-virus, anti-spam and content filtering.
http://www.mailguard.com.au

--------------------------------
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Aika M, Aug 25, 2021, 22:22 GMT 1

Hi Benjamin,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Benjamin with the issue described below.

- Customer Email: benjamin@opwm.com.au
- Order Number: 28137055


* * *
_**Original Email:**_

**benjamin@opwm.com.au**Yesterday 03:03
iShowU Instant Advanced Features
Hello,
I purchased this software and received two licence keys.
I used the IShow licence key.
Can you please help me add the below licence key so I can activate the advanced features.
Thank you.
**From:** Paddle <help@paddle.com>
**Date:** Tuesday, 24 August 2021 at 11:16 am
**To:** Benjamin Jessop <benjamin@opwm.com.au>
**Subject:** Your Instant + Advanced Features Paddle.com Order

**Your Paddle Order**

**iShowU Instant Advanced Features**

**shinywhitebox ltd**

**License Key**

5996185E-DE238A50-2661CC80-5053FE25-C5290202

**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



Kind regards,
Aika

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

benjamin@opwm.com.au, Aug 24, 2021, 3:03 GMT 1

iShowU Instant Advanced Features

Hello,

I purchased this software and received two licence keys.

I used the IShow licence key.

Can you please help me add the below licence key so I can activate the advanced features.

Thank you.



**From:** Paddle <help@paddle.com>
**Date:** Tuesday, 24 August 2021 at 11:16 am
**To:** Benjamin Jessop <benjamin@opwm.com.au>
**Subject:** Your Instant + Advanced Features Paddle.com Order



![Image removed by sender.](cid:~WRD0004.jpg)

**Your Paddle Order**

![Image removed by sender.](cid:~WRD0004.jpg)

**iShowU Instant Advanced Features**

**shinywhitebox ltd**



**License Key**

5996185E-DE238A50-2661CC80-5053FE25-C5290202



**Instructions & Information**

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!

Any problems? Just reply to this email.



![Image removed by sender.](cid:~WRD0004.jpg)

* * *

Message protected by MailGuard: e-mail anti-virus, anti-spam and content filtering.
http://www.mailguard.com.au

Report this message as spam




* * *
Message protected by MailGuard: e-mail anti-virus, anti-spam and content filtering.
http://www.mailguard.com.au

--------------------------------
This email is a service from Paddle.









[KYMVDL-7P4Q]
```

---

### Ticket 68396 (line 3275, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

frank@fmhansen.com, Aug 25, 2021, 21:41 GMT 1

Hello,
The license key in the previous email does not unlock the Advanced features of iShow U Instant on my Mac.

My Mac recently crashed and I had to restore it from an older backup.  Maybe this is part of the problem.  Can someone please look into it and let me know.  I am running the Big Sur 11.5.2 on an 2018 MacMini 3.2GHz 6-Core i7




Frank M Hansen

Editorial Cartoonist
Phone - 310-804-6098
frank@fmhansen.com
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Garri L., Aug 27, 2021, 19:05 GMT 1

Hi Frank,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: frank@fmhansen.com
- Order Number: 5887609


* * *
_**Original Email:**_

Hello,
The license key in the previous email does not unlock the Advanced features of iShow U Instant on my Mac.
My Mac recently crashed and I had to restore it from an older backup.  Maybe this is part of the problem.  Can someone please look into it and let me know.  I am running the Big Sur 11.5.2 on an 2018 MacMini 3.2GHz 6-Core i7

 ![](https://docs.google.com/uc?export=download&id=0B9c9WNvM7gbPVXJiYlFHaHp0eDg&revid=0B9c9WNvM7gbPekNRM1lPY2NxNFV0MTRtVmZpalRxSXdnTUJnPQ)Frank M Hansen
Editorial Cartoonist
Phone - 310-804-6098
frank@fmhansen.com
http://www.fmhansen.com


* * *

Kind Regards,
Garri L.

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

frank@fmhansen.com, Aug 25, 2021, 21:41 GMT 1

Hello,
The license key in the previous email does not unlock the Advanced features of iShow U Instant on my Mac.

My Mac recently crashed and I had to restore it from an older backup.  Maybe this is part of the problem.  Can someone please look into it and let me know.  I am running the Big Sur 11.5.2 on an 2018 MacMini 3.2GHz 6-Core i7




Frank M Hansen

Editorial Cartoonist
Phone - 310-804-6098
frank@fmhansen.com
```

---

### Ticket 68460 (line 3311, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 28575453

Hi KIM,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist KIM with the issue described
below.


- Customer Email: jjdj0414@naver.com
- Order Number: 28575453
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to get a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: jjdj0414@naver.com, and i don't have Account this site

Paddle Bot: No problem. Let's try another way.

Paddle Bot: What's the last 4 digits of the card used for the order?

Buyer: thank you very much. 9308

Paddle Bot: You're welcome!

Paddle Bot: What's the last 4 digits of the card used for the order?

Buyer: 9308

Paddle Bot: And the transaction date (Month-Day-Year)?

Buyer: 09-08-2021

Paddle Bot: I need the purchase amount, please.

Buyer: USD 26.4

Paddle Bot: Please verify your email address for this transaction, hint:
j***@n***.com?

Buyer: yes

Paddle Bot: To verify this transaction is yours, please provide the email
address that matches this hint: j***@n***.com

Buyer: jjdj0414@naver.com

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
September 8th 2021 for $26.40.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: Yes, I was mistaken for another program.

Paddle Bot: Sorry, I'm not sure how to handle that. Can you try asking another
way? (remember I'm a bot, I understand simple responses better)

Buyer: Please give me a refund.

Paddle Bot: Can you confirm which of these you mean?
[Button]I'd like to request a refund. | I have a question about VAT. | none of
those

Buyer: I'd like to request a refund.

Paddle Bot: Got it.

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use jjdj0414@naver.com?

Buyer: yes
```

---

### Ticket 68484 (line 3326, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

rogiernaber@gmail.com, Sep 9, 2021, 18:53 GMT 1

Hello,
I cant activate my app with this code.

What to do?

Regards, Rogier



--

 ![](https://docs.google.com/uc?export=download&id=0B4hG0YysFcq6bExVUlFydXpLNmc&revid=0B4hG0YysFcq6cGwwVEVxTmhUbm0xOVF4WWZRTGlZMnk2YU1jPQ)

**T: 06-14548634**

--------------------------------
```

**Pre**:
```
Subject: Re: Your shinywhitebox ltd Purchases

Mandy D, Sep 11, 2021, 20:12 GMT 1

Hi Rogier,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Rogier with the issue described below.

- Customer Email: rogiernaber@gmail.com
- Order Number: 26194004


* * *
_**Original Email:**_

**rogiernaber@gmail.com**Thursday 18:53
Hello,
I cant activate my app with this code.
What to do?

Regards, Rogier

* * *

All the best,
Mandy

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

rogiernaber@gmail.com, Sep 9, 2021, 18:53 GMT 1

Hello,
I cant activate my app with this code.

What to do?

Regards, Rogier



--

 ![](https://docs.google.com/uc?export=download&id=0B4hG0YysFcq6bExVUlFydXpLNmc&revid=0B4hG0YysFcq6cGwwVEVxTmhUbm0xOVF4WWZRTGlZMnk2YU1jPQ)

**T: 06-14548634**

--------------------------------
This email is a service from Paddle.









[Q5OOXQ-ED9Q]
```

---

### Ticket 68521 (line 3346, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Michelle B, Sep 17, 2021, 9:18 GMT 1

Hi Arik,

Thank you for your email.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Arik with the issue described below.

- Customer Email: arikcruz@outlook.com
- Order Number: 28773766

* * *
_**Original Email:**_

**arikcruz@outlook.com**Wednesday 11:22
Howdy,

Just purchased IShowU Instant and my key isnt working. Email is arikcruz@outlook.com
```

---

### Ticket 68586 (line 3382, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

matthewjbraun@icloud.com, Sep 24, 2021, 5:44 GMT 1

Hello,
My dad and I bought this software by mistake, we were looking for the paid version of the SWB audio app, the replacement for the old iShowU Audio Capture (SWB audio capture) software. We would like to get a refund on the iShowU Instant Advanced Features, and get a paid license of the SWB audio app.




- Matt
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Beverly P., Sep 27, 2021, 20:22 GMT 1

Hi Matt,

Thank you for reaching out. I hope this email finds you well.

Please note Paddle is a software reseller and we help thousands of software companies around the world sell their products. This is the reason you may see Paddle on your bank statement.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: matthewjbraun@icloud.com
- Order Number: 29012781

* * *
**Customer's message:**
**matthewjbraun@icloud.com **Friday 05:44
Hello,
My dad and I bought this software by mistake, we were looking for the paid version of the SWB audio app, the replacement for the old iShowU Audio Capture (SWB audio capture) software. We would like to get a refund on the iShowU Instant Advanced Features, and get a paid license of the SWB audio app.

Thank you,
- Matt

* * *

Sincerely,
Beverly

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

matthewjbraun@icloud.com, Sep 24, 2021, 5:44 GMT 1

Hello,
My dad and I bought this software by mistake, we were looking for the paid version of the SWB audio app, the replacement for the old iShowU Audio Capture (SWB audio capture) software. We would like to get a refund on the iShowU Instant Advanced Features, and get a paid license of the SWB audio app.




- Matt
```

---

### Ticket 68613 (line 3400, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

adamblockton@hotmail.com, Sep 30, 2021, 17:16 GMT 1

Hi, I've just updated to Mac OS Big Sur version 11.6 and now my ishowU Instant is saying I need to give it permission to record the screen in my system preferences but when I go to my system preferences it doesn't let me check the box. I've included a pic. Any assistance would be appreciated. My licese key is below.  thanks







* * *

**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, May 12, 2021 9:26 AM
**To:** adamblockton@hotmail.com <adamblockton@hotmail.com>
**Subject:** Your iShowU Instant Paddle.com Order


 ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
Your Paddle Order

 ![](https://paddle.s3.amazonaws.com/user/11223/kqdd5XWUR3y3vPZ1cSjN_icon_with_shadow.png)
iShowU Instant

shinywhitebox ltd
DOWNLOAD



License Key

8D02163A-834FD1E9-55550AE8-3B6A17DE-EA5C2515



Instructions & Information

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
Any problems? Just reply to this email.






 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9oBedFxed9dRRhMISZBKYHGoL7qjNOp6PrLGY0QfaIbrXssRd07IexeIKfZMbsXmT5iE_OiHE4z4CVVEWHeRUScTjVz15v5i4pppea2aTtckhJv_yVtBF651XtuYVwI71D8ohE8tSpL_sdBdTrXURtIsvgzLrRxD8ie-0qdmSwdXiM4bkAjScK_s3HhAnHQD9J3-D9MAswfF11ZPhO4-cC5HBHYrsN9B4JBIDd1M171-9bY7_-9C8S6yRbKHs5X8HO4p5-s0sSL6dZtql1iJFDNYjwpnGkXqPJpOyQICzSkRpcd4bpWXnFpIO9xE2ZK39QEA1znXz1v3bVwe_cpN6lRKoxdgkTovICAp6evy95RE)

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Jastly C, Oct 4, 2021, 1:07 GMT 1

Hi there,

Thank you for getting in touch.

We have been experiencing an unusually high number of requests. I am sorry that it has taken longer than usual to respond to your concern.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: adamblockton@hotmail.com
- Order Number: 25418040


* * *
_**Original Email:**_

**adamblockton@hotmail.com**Thursday 05:16
Hi, I've just updated to Mac OS Big Sur version 11.6 and now my ishowU Instant is saying I need to give it permission to record the screen in my system preferences but when I go to my system preferences it doesn't let me check the box. I've included a pic. Any assistance would be appreciated. My licese key is below.  thanks



* * *
**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, May 12, 2021 9:26 AM
**To:** adamblockton@hotmail.com <adamblockton@hotmail.com>
**Subject:** Your iShowU Instant Paddle.com Order

 ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png) Your Paddle Order

 ![](https://paddle.s3.amazonaws.com/user/11223/kqdd5XWUR3y3vPZ1cSjN_icon_with_shadow.png) iShowU Instant
shinywhitebox ltd DOWNLOAD



License Key

8D02163A-834FD1E9-55550AE8-3B6A17DE-EA5C2515



Instructions & Information

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
Any problems? Just reply to this email.

* * *

Regards,
Jastly

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

adamblockton@hotmail.com, Sep 30, 2021, 17:16 GMT 1

Hi, I've just updated to Mac OS Big Sur version 11.6 and now my ishowU Instant is saying I need to give it permission to record the screen in my system preferences but when I go to my system preferences it doesn't let me check the box. I've included a pic. Any assistance would be appreciated. My licese key is below.  thanks







* * *

**From:** Paddle <help@paddle.com>
**Sent:** Wednesday, May 12, 2021 9:26 AM
**To:** adamblockton@hotmail.com <adamblockton@hotmail.com>
**Subject:** Your iShowU Instant Paddle.com Order


 ![](https://paddle.s3.amazonaws.com/assets/images/logo-dark.png)
Your Paddle Order

 ![](https://paddle.s3.amazonaws.com/user/11223/kqdd5XWUR3y3vPZ1cSjN_icon_with_shadow.png)
iShowU Instant

shinywhitebox ltd
DOWNLOAD



License Key

8D02163A-834FD1E9-55550AE8-3B6A17DE-EA5C2515



Instructions & Information

Activating your app is easy, just follow the simple steps below...

1. If you haven't already, download the app by clicking the "Download" button.
2. When the app opens, you'll be prompted with a window, click the "Enter License" button to the left of this window.
3. On the screen that opens enter your Email Address, and the License Code from the 'Activation Information' box below into the appropriate fields within the app.
4. When you've completed the above, just click the "Activate License" button. Within a few seconds your product should be activated for full use!
Any problems? Just reply to this email.






 ![](https://ea.pstmrk.it/open/v3_zRRtyHel3MWq3ebZ3gg1QDQbuuXZBns1L1v4n-xrrP3pEtjQCOgjytW_eDOulYg9oBedFxed9dRRhMISZBKYHGoL7qjNOp6PrLGY0QfaIbrXssRd07IexeIKfZMbsXmT5iE_OiHE4z4CVVEWHeRUScTjVz15v5i4pppea2aTtckhJv_yVtBF651XtuYVwI71D8ohE8tSpL_sdBdTrXURtIsvgzLrRxD8ie-0qdmSwdXiM4bkAjScK_s3HhAnHQD9J3-D9MAswfF11ZPhO4-cC5HBHYrsN9B4JBIDd1M171-9bY7_-9C8S6yRbKHs5X8HO4p5-s0sSL6dZtql1iJFDNYjwpnGkXqPJpOyQICzSkRpcd4bpWXnFpIO9xE2ZK39QEA1znXz1v3bVwe_cpN6lRKoxdgkTovICAp6evy95RE)

--------------------------------
This email is a service from Paddle.









[WY7GZ4-M86Y]
```

---

### Ticket 68662 (line 3423, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 29628011

Hi Cho,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for the developer - Please assist Cho with the issue described
below.


- Customer Email: 0209ysc@gmail.com
- Order Number: 29628011
- Request:The buyer would like a refund for the charge.
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: After using the free service for 14 days, I thought the payment would be
automatic, but it was paid immediately. None of the services have been used yet.
I would like to get a refund for this.

Paddle Bot: One sec while I pull that up
[Button]

Paddle Bot: What email address did you use for the order?
[Button]

Buyer: 0209ysc@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: yes I will wait. please come back

Paddle Bot: Ok, I'll be here when you're ready

Paddle Bot: How much was the purchase amount?

Buyer: $26.40

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
October 13th 2021 for $26.40. This is a one time purchase, and you will not be
charged again.

Paddle Bot: Would you like a refund issued for this?
[Button]

Buyer: Yes

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: ok

Paddle Bot: :)

Paddle Bot: Would you like me to email them for you?

Buyer: yes please send me to 0209ysc@gmail.com

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use 0209ysc@gmail.com?

Buyer: yes
```

---

### Ticket 68668 (line 3425, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

ilnot1@icloud.com, Oct 12, 2021, 12:46 GMT 1

Hi there,


I got this so i could stream FIFA from my PS5 while streaming music from my MacBook pro. OBS doesnt capture desktop audio and I cant use your software to stream my MacBook screen either. Can you help me or refund if you cant help?






Wael
```

**Pre**:
```
Subject: Re: Your Instant + Advanced Features Paddle.com Order

Joren A., Oct 14, 2021, 5:50 GMT 1

Hi Wael,

Thank you for your email and apologies for the inconvenience.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Wael with the issue described below.

- Customer Email: ilnot1@icloud.com
- Order Number: 29589668

* * *
_**Original Email:**_

**ilnot1@icloud.com **Tuesday 12:46
Hi there,

I got this so i could stream FIFA from my PS5 while streaming music from my MacBook pro. OBS doesnt capture desktop audio and I cant use your software to stream my MacBook screen either. Can you help me or refund if you cant help?

Thanks,

Wael

* * *

Kind Regards,
Joren

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

ilnot1@icloud.com, Oct 12, 2021, 12:46 GMT 1

Hi there,


I got this so i could stream FIFA from my PS5 while streaming music from my MacBook pro. OBS doesnt capture desktop audio and I cant use your software to stream my MacBook screen either. Can you help me or refund if you cant help?






Wael
```

---

### Ticket 68693 (line 3442, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

sandyl.udemy@gmail.com, Oct 19, 2021, 11:58 GMT 1

 ![](https://mailtrack.io/trace/mail/6b9a80693a547aecf5738daa1d58a1df75f169f3.png?u=6283925)Hello,


I am not too fond of the product features.

This does not allow me to make the proper edits for screencast videos. I moved back to iMovie



Can I get a refund please? I made the purchase this morning



Thanks in advance
```

**Pre**:
```
Subject: Fwd: Reçu pour votre paiement à Paddle.com Market Limited

Sarah Jane Alcoseba, Oct 19, 2021, 12:30 GMT 1

Hi there,

Thank you for your email.


```

**Match**:
```
Paddle.com abides by the refund policies of its vendors. For this product, I am Bcc’ing the vendor who will be in touch.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

- Customer Email: sandyl.udemy@gmail.com
- Order Number:  29789643

* * *
**Customer's message:**
**sandyl.udemy@gmail.com**31 minutes ago
 ![](https://mailtrack.io/trace/mail/6b9a80693a547aecf5738daa1d58a1df75f169f3.png?u=6283925)Hello,

I am not too fond of the product features.
This does not allow me to make the proper edits for screencast videos. I moved back to iMovie

Can I get a refund please? I made the purchase this morning

Thanks in advance

* * *

Kind regards,
Sarah

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

sandyl.udemy@gmail.com, Oct 19, 2021, 11:58 GMT 1

 ![](https://mailtrack.io/trace/mail/6b9a80693a547aecf5738daa1d58a1df75f169f3.png?u=6283925)Hello,


I am not too fond of the product features.

This does not allow me to make the proper edits for screencast videos. I moved back to iMovie



Can I get a refund please? I made the purchase this morning



Thanks in advance
```

---

### Ticket 68712 (line 3454, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

jmmusic12@gmail.com, Oct 19, 2021, 15:44 GMT 1

I keep getting this message: We were unable to complete the license activation of the requested product.
```

**Pre**:
```
Subject: Re: Your iShowU Instant Paddle.com Order

Aika M, Oct 21, 2021, 0:12 GMT 1

Hi Jose,

Thank you for your email. I'm sorry for the inconvenience that this has caused you.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Jose with the issue described below.

- Customer Email: jmmusic12@gmail.com
- Order Number: 29799393


* * *
_**Original Email:**_

**jmmusic12@gmail.com**Tuesday 15:44
I keep getting this message: We were unable to complete the license activation of the requested product.

* * *

Aika

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

jmmusic12@gmail.com, Oct 19, 2021, 15:44 GMT 1

I keep getting this message: We were unable to complete the license activation of the requested product.
```

---

### Ticket 68857 (line 3544, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

jennyseastone@gmail.com, Nov 14, 2021, 22:11 GMT

Hello,

I just downloaded your app, but I have a mac 10.11.6 and it won't work. Do you have an older version I can download?



Thank you,

Jennifer



Jennifer Seastone

she/her/hers



www.jenniferseastone.com

www.minortheater.org
```

**Pre**:
```
Subject: Re: Your iShowU Instant order

Stanley J, Nov 16, 2021, 9:55 GMT

Hi Jennifer,

Thanks for getting in touch.

I'm sorry to learn about the issue you are having.


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Jennifer with the issue described below.

- Customer Email: jennyseastone@gmail.com
- Order Number: 30599364

* * *
_**Original Email:**_
**jennyseastone@gmail.com**Sunday 22:11
Hello,
I just downloaded your app, but I have a mac 10.11.6 and it won't work. Do you have an older version I can download?

Thank you,
Jennifer

Jennifer Seastone
she/her/hers

www.jenniferseastone.com
www.minortheater.org

* * *

Kind Regards,
Stanley

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

jennyseastone@gmail.com, Nov 14, 2021, 22:11 GMT

Hello,

I just downloaded your app, but I have a mac 10.11.6 and it won't work. Do you have an older version I can download?



Thank you,

Jennifer



Jennifer Seastone

she/her/hers



www.jenniferseastone.com

www.minortheater.org
```

---

### Ticket 76576 (line 3574, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

radio_chris@yahoo.com, Nov 24, 2021, 21:57 GMT

Im trying to get the details audio driver.  It wants a password.  I cant even sign in to get one.  I already payed money with a credit card


Sent from Yahoo Mail for iPhone

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant order

Jomarie R., Nov 26, 2021, 13:47 GMT

Hi there,

Thank you for your email.

Please be advised that 
```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist the customer with the issue described below.

- Customer Email: radio_chris@yahoo.com
- Order Number: 30923243


* * *
_**Original Email:**_
**radio_chris@yahoo.com**Wednesday 21:57
Im trying to get the details audio driver.  It wants a password.  I cant even sign in to get one.  I already payed money with a credit card
Sent from Yahoo Mail for iPhone

* * *
Kind regards,
Jomarie

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

radio_chris@yahoo.com, Nov 24, 2021, 21:57 GMT

Im trying to get the details audio driver.  It wants a password.  I cant even sign in to get one.  I already payed money with a credit card


Sent from Yahoo Mail for iPhone

--------------------------------
This email is a service from Paddle.









[KZQGZP-Z046]
```

---

### Ticket 76670 (line 3604, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features order

Alrafi C., Dec 5, 2021, 14:01 GMT

Hi Derrell,

Thank you for your email.

Paddle is a software reseller and we help software companies around the world to sell their products.
This is the reason why you are seeing Paddle in your bank statement.

I understand that need assistance with your software as you claim that it is not working.

To assist you, 
```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Derrell with the issue described below.

- Customer Email: parksiderellbeatz@gmail.com
- Order Number: 31303129

* * *
_**Original Email:**_
ITS NOT Working
```

---

### Ticket 76767 (line 3621, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

lcrocker@anaid.com, Dec 9, 2021, 17:47 GMT

Hi Ruselle,


Here is the screenshot of the error message I have received. At this point I'd like to seek a refund. I purchased this software to record two interviews but they have now passed and I needed to pivot to another software to record as this one didn't work.



thank you

Lynne

Attachment(s):
Screen Shot 2021-12-09 at 9.45.16 AM.png - https://help.paddle.com/attachments/token/TvlBZFuV0DjtXlmlVukrPEabS/?name=Screen Shot 2021-12-09 at 9.45.16 AM.png

----------------------------------------------

Ruselle J, Dec 9, 2021, 10:05 GMT

Dear Sophie,

Good day! Thank you for reaching out. I'm sorry to hear you are having an issue with the license key.

Paddle is a software reseller and we help software companies around the world to sell their products. This is the reason why you are seeing Paddle in your bank statement.

Can you please provide us with the screenshot of the error you receive when entering the code.

I look forward to hearing from you.

Kind Regards,
Ruselle

Paddle Support | London, UK | Paddle.net

----------------------------------------------

lcrocker@anaid.com, Dec 7, 2021, 17:47 GMT

Hi there,


I purchased the advanced license yesterday but my code was rejected and it appears the application is operating on the free trial version right now. Can you please advise?




Lynne
```

**Pre**:
```
Subject: Re: Your iShowU Instant Advanced Features order

Lou B., Dec 11, 2021, 9:48 GMT

Hi Lynne,

Thank you for your email.

I am very sorry to hear you are having trouble with this product.

I understand that you have decided to get a refund because the product did not work.


```

**Match**:
```
Paddle acts as a reseller of this product and we have limited technical knowledge about how this product works so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Lynne with the issue described below.

- Customer Email: lcrocker@anaid.com
- Order Number: 31402046

* * *
_**Original Email:**_
_**lcrocker@anaid.com**Tuesday 17:47_
_Hi there, _


_I purchased the advanced license yesterday but my code was rejected and it appears the application is operating on the free trial version right now. Can you please advise? _

_thanks_
_Lynne_
_-------------------------------_
_**lcrocker@anaid.com**Thursday 17:47_
_Hi Ruselle, _


_Here is the screenshot of the error message I have received. At this point I'd like to seek a refund. I purchased this software to record two interviews but they have now passed and I needed to pivot to another software to record as this one didn't work. _

_thank you_
_Lynne_

 _![](https://paddle.zendesk.com/attachments/token/qOerGWQF809CrkW0CFt4S6gXb/?name=Screen_Shot_2021-12-09_at_9.45.16_AM_thumb.png)
Screen Shot 2021-12-09 at 9.45.16 AM
PNG_

* * *

Kind regards,
Lou

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

lcrocker@anaid.com, Dec 9, 2021, 17:47 GMT

Hi Ruselle,


Here is the screenshot of the error message I have received. At this point I'd like to seek a refund. I purchased this software to record two interviews but they have now passed and I needed to pivot to another software to record as this one didn't work.



thank you

Lynne

Attachment(s):
Screen Shot 2021-12-09 at 9.45.16 AM.png - https://help.paddle.com/attachments/token/TvlBZFuV0DjtXlmlVukrPEabS/?name=Screen Shot 2021-12-09 at 9.45.16 AM.png

----------------------------------------------

Ruselle J, Dec 9, 2021, 10:05 GMT

Dear Sophie,

Good day! Thank you for reaching out. I'm sorry to hear you are having an issue with the license key.

Paddle is a software reseller and we help software companies around the world to sell their products. This is the reason why you are seeing Paddle in your bank statement.

Can you please provide us with the screenshot of the error you receive when entering the code.

I look forward to hearing from you.

Kind Regards,
Ruselle

Paddle Support | London, UK | Paddle.net

----------------------------------------------

lcrocker@anaid.com, Dec 7, 2021, 17:47 GMT

Hi there,


I purchased the advanced license yesterday but my code was rejected and it appears the application is operating on the free trial version right now. Can you please advise?




Lynne
```

---

### Ticket 76800 (line 3633, user)

**Useful in**: user_question | **Pattern feasible**: improved | **Action**: EXTRACT_QUESTION

**Extracted User Question**:
```
----------------------------------------------

deepa.mahalingam@okta.com, Dec 13, 2021, 17:04 GMT

Hey


I just purchased the license. I am still not able to remove the water mark from the video. Are you telling me I have to spend more.



Deepa

--------------------------------
```

**Pre**:
```
Subject: Re: Your iShowU Instant order

Beverly P., Dec 15, 2021, 0:40 GMT

Hi Deepa,

Thank you for reaching out. I hope this email finds you well.

As checked, you have two (2) transactions from shinywhitebox.com linked to your email address deepa.mahalingam@okta.com.

1. iShowU Instant #31629811: One-time payment product
Purchased on 13th Dec 2021 for $24
2. iShowU Instant Advanced Features #31632314: One-time payment product
Purchased on 13th Dec 2021 for $15


```

**Match**:
```
Paddle acts as a reseller of this product so for this question, please allow me to refer you directly to the developer who is bcc'd here. I have forwarded your e-mail to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for the developer - Please assist Deepa with the issue described below.

- Customer Email: deepa.mahalingam@okta.com
- Order Number: 31629811 and 31632314

* * *
_**Original Email:**_
**deepa.mahalingam@okta.com **Monday 17:04
Hey

I just purchased the license. I am still not able to remove the water mark from the video. Are you telling me I have to spend more.

Deepa

* * *

Sincerely,
Beverly

Paddle Support | London, UK | Paddle.net
```

**Post**:
```


----------------------------------------------

deepa.mahalingam@okta.com, Dec 13, 2021, 17:04 GMT

Hey


I just purchased the license. I am still not able to remove the water mark from the video. Are you telling me I have to spend more.



Deepa

--------------------------------
This email is a service from Paddle.









[WVDQXL-VG9D]
```

---

### Ticket 100774 (line 53, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 52799754

Hi there,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.


- Customer Email: vladimir.g.co@ya.ru
- Order/Subscription Number: 52799754
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I want to make refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: vladimir.g.co@ya.ru

Paddle Bot: I need the purchase amount, please.

Buyer: 18

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

Paddle Bot: Your one-time passcode has been sent via email to
vladimir.g.co@ya.ru, Please check your emails to retrieve your passcode.

Paddle Bot: When you are ready, please type your passcode here

Buyer: 67580

Paddle Bot: Thank you, your email address has now been verified.

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
September 1st 2023 for $18.00.

Paddle Bot: Would you like a refund issued for this?

Buyer: yes

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use vladimir.g.co@ya.ru?
[Button]Yes | No

Buyer: Yes
```

---

### Ticket 105068 (line 74, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Fwd: Your order: Instant + Advanced Features

Hi Colin,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are
forwarding your request to the vendor, shinywhitebox ltd, who will handle this
request.

Please keep us in the loop regarding this request. If no response is received
from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat
with Kino
[https://paddle.net/contact?rulai-state=popin&rulai-ssrt=59ef9f2d261ef7415dd0e6451bc049fd7af5c778d44a51092515708e3fa0286a7112175ba17275a4c8519e49eddab0c02cbab5189a79fceeba5d71d969fc10bb].
Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 105166 (line 83, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU Instant Advanced Features order

Hi Rory,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are
forwarding your request to the vendor, shinywhitebox ltd, who will handle this
request.

Please keep us in the loop regarding this request. If no response is received
from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat
with Kino
[https://paddle.net/contact?rulai-state=popin&rulai-ssrt=818c8020746642da15fc0f57408e0c2444ad7e768ac0b8fdc6c1d378a59a74c42ac1d8d05fd7d3550f23eb0caae5494216b167c22822069fa46145eb328412f5].
Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 105574 (line 126, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 53437918

Hi Falyn,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist Falyn with the issue
described below.


- Customer Email: butterflyfromvenus@gmail.com
- Order/Subscription Number: 53437918
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with
transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: I'd like to request a refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: butterflyfromvenus@gmail.com

Paddle Bot: I need the purchase amount, please.

Buyer: 24

Paddle Bot:
[Custom]payload=
PAYMENT SEARCH RESULT


Paddle Bot: In order to help you with your transaction, I need to verify your
email first by emailing you a one-time passcode.

Paddle Bot: Your one-time passcode has been sent via email to
butterflyfromvenus@gmail.com, Please check your emails to retrieve your
passcode.

Paddle Bot: When you are ready, please type your passcode here

Buyer: 33970

Paddle Bot: Thank you, your email address has now been verified.

Paddle Bot: It looks like you purchased iShowU Instant from shinywhitebox ltd on
September 23rd 2023 for $24.00.

Paddle Bot: Would you like a refund issued for this?

Buyer: yes

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you
with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use butterflyfromvenus@gmail.com?
[Button]Yes | No

Buyer: Yes
```

---

### Ticket 106639 (line 235, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU Instant Advanced Features Paddle.com Order

Hi Rick,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are
forwarding your request to the vendor, shinywhitebox ltd, who will handle this
request.

Please keep us in the loop regarding this request. If no response is received
from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat
with Kino
[https://paddle.net/contact?rulai-state=popin&rulai-ssrt=47bd0bde41f8ceb091a17c7ed2f216fb75a2405a6d132dc0f9b3a2acd9535f7001bb8dc8e12a22a9eb5caae45f83d5710cd7a9bfd99c0d58e94f49870f156e2d].
Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 106664 (line 240, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases

Hi Ian,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are
forwarding your request to the vendor, shinywhitebox ltd, who will handle this
request.

Please keep us in the loop regarding this request. If no response is received
from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat
with Kino
[https://paddle.net/contact?rulai-state=popin&rulai-ssrt=d522a1680237a34b2962da38c6110ae2c0dba5db6fc12f36aceb52aa1dcb863bd9f9ed37870633176a041dfdebb0cff1e04333962afb1b28b28141a1986792d1].
Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 106664 (line 240, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Hey guys...I've waited but really neè your help on my licence key below not working..  could you please resolve it asap. 

I've made a video that a bunch of people are hounding me for..I'm just needing the key resolved so I can remove the trial screen etc.

Thanks,

Ian

+61 408 52 88 00 
Australia

Subject: Fwd: Re: Your shinywhitebox ltd Purchases


Hi Ian,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino (https://paddle.net/contact?rulai-state=popin&rulai-ssrt=d522a1680237a34b2962da38c6110ae2c0dba5db6fc12f36aceb52aa1dcb863bd9f9ed37870633176a041dfdebb0cff1e04333962afb1b28b28141a1986792d1) . Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 106680 (line 247, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding order 56330652

Hi there,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me
to refer you directly to them who is bcc'd here. I have forwarded your request
to their support team who will be better able to address this concern. They will
follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described
below.


- Customer Email: paulchristophermollitt@gmail.com
- Order/Subscription Number: 56330652
==============
Hi there, I was told this would record copyright content and it doesnt. Can I
please get a refund? Thank you Paul
```

---

### Ticket 107102 (line 295, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases

Hi Joel,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 107513 (line 316, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: iShowU instant - failure to activate - Transaction ID: 35140038

Hi Sean,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 107716 (line 338, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 882889

Hi Gary,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 107809 (line 394, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 812851

Hi Rick,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 107862 (line 422, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Votre commande de iShowU Instant - Transaction ID: 61236167

Hi Ac.louis54,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 107870 (line 427, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Request regarding transaction ID: 61195266-105973582

Hi there,

Thank you for your inquiry.


```

**Match**:
```
Paddle acts as a reseller
```

**Post**:
```
 of this product so for this question, please allow me to refer you directly to them who is bcc'd here. I have forwarded your request to their support team who will be better able to address this concern. They will follow up shortly.

Just a quick note for shinywhitebox ltd - Please assist with the issue described below.


- Customer Email: rlawlgusgkdl@naver.com
- Order/Subscription Number: 61195266
==============
Paddle Bot: Hi, I'm Kino, your virtual assistant, I can help you with transaction details and simple issues.

Paddle Bot:
[Button]Why do I have a charge from Paddle? | Find my transaction details

Paddle Bot: Have a different question? Just ask.

Buyer: Refund

Paddle Bot: Let me take a look at that.

Paddle Bot: What email address did you use for the order?

Buyer: I want cancel.

Paddle Bot: One sec while I pull that up

Paddle Bot: What email address did you use for the order?

Buyer: rlawlgusgkdl@naver.com

Paddle Bot: I need the purchase amount, please.

Buyer: 18,967원

Paddle Bot: Sorry, I'm not sure how to handle that. Can you rephrase please? (remember I'm a bot, I understand simple responses better)

Paddle Bot: How much was the purchase amount?

Buyer: 13.2 USD

Paddle Bot:
[Custom]payload=
**PAYMENT SEARCH RESULT**


Paddle Bot: In order to help you with your transaction, I need to verify your email first by emailing you a one-time passcode.

Paddle Bot: Your one-time passcode has been sent via email to rlawlgusgkdl@naver.com, Please check your emails to retrieve your passcode.

Paddle Bot: When you are ready, please type your passcode here

Buyer: 50906

Paddle Bot: Thank you, your email address has now been verified.

Paddle Bot: It looks like you purchased SWB Audio App from shinywhitebox ltd. The last payment was made on May 7th 2024 for $13.20, and is set to renew every year.

Paddle Bot: Would you like to cancel this subscription?

Buyer: yes

Paddle Bot: Ok, one moment while I process your request.

Paddle Bot: You can cancel your subscription yourself by clicking on this cancellation link.

Paddle Bot: Is there anything else that I can help you with?

Buyer: Refund

Paddle Bot: Ok, one moment while I process your request

Paddle Bot: I'll need to forward your request to shinywhitebox ltd to help you with this, per their policy.

Paddle Bot: Would you like me to email them for you?

Buyer: yes

Paddle Bot: Ok, I'll send you a copy as well.

Paddle Bot: Should we use rlawlgusgkdl@naver.com?
[Button]Yes | No

Buyer: Yes
```

---

### Ticket 108039 (line 532, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 13865074

Hi Ken,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108144 (line 586, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 24187116

Hi Everything,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108202 (line 614, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 1299228

Hi Milton,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108262 (line 649, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Help with new iShowU V6 - Transaction ID: 65269513

Hi David,

Thanks for getting in touch, and sorry you're having issues with this.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.




Just a quick note for shinywhitebox ltd - Please assist David with the issue described below.


==============
```

---

### Ticket 108424 (line 764, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU Instant Paddle.com Order - Transaction ID: 3322777

Hi Jochen-Carl,

Thanks for getting in touch, and sorry you're having issues with this.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.




Just a quick note for shinywhitebox ltd - Please assist Jochen-Carl with the issue described below.


==============
```

---

### Ticket 108426 (line 765, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 5832087

Hi Honolululab,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108524 (line 829, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU Instant Advanced Features Paddle.com Order - Transaction ID: 15460325

Hi Brian,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108644 (line 892, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 2769137

Hi Barry,

Thanks for getting in touch, and sorry you're having issues with this.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.




Just a quick note for shinywhitebox ltd - Please assist Barry with the issue described below.


==============
```

---

### Ticket 108648 (line 895, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Disk Drill for macOS - Transaction ID: 1817583

Hi Brian,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108761 (line 949, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Ваш iShowU V6 заказ - Transaction ID: 69533021

Hi Ваня,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108862 (line 1007, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your shinywhitebox ltd Purchases - Transaction ID: 47962733

Hi On,

Thanks for getting in touch, and sorry you're having issues with this.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.




Just a quick note for shinywhitebox ltd - Please assist On with the issue described below.


==============
```

---

### Ticket 108898 (line 1023, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU V6 order - Transaction ID: 65002881

Hi Kevin,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 108901 (line 1026, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU V6 order - Transaction ID: 71389241

Hi Antonio,

Thanks for getting in touch, and sorry you're having issues with this.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.




Just a quick note for shinywhitebox ltd - Please assist Antonio with the issue described below.


==============
```

---

### Ticket 109028 (line 1093, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Su pedido de iShowU V6 - Transaction ID: 72819072

Hi Pablo,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---

### Ticket 109047 (line 1104, user)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Subject: Fwd: Re: Your iShowU V6 order - Transaction ID: 73024379

Hi JSO,

Thanks for getting in touch.


```

**Match**:
```
Paddle.com abides by
```

**Post**:
```
 the policies of its vendors. For this product, we are forwarding your request to the vendor, shinywhitebox ltd, who will handle this request.

Please keep us in the loop regarding this request. If no response is received from the vendor we will follow up with them again.

If you need assistance with another matter, you can follow this link to chat with Kino. Our virtual assistant is available 24/7 to help you.
```

---


## paddle_order_fwd

### Ticket 61432 (line 1842, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 61447 (line 1853, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 61463 (line 1861, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 61815 (line 2064, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 64579 (line 2362, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 65750 (line 2476, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 67282 (line 2594, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 67315 (line 2615, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 67340 (line 2629, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 67941 (line 3033, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 68379 (line 3268, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---

### Ticket 68613 (line 3400, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Paddle order forwarding - receipt template noise

---


## stripe_notif

### Ticket 67659 (line 2846, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 67943 (line 3035, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68226 (line 3190, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68226 (line 3190, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68234 (line 3193, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68508 (line 3340, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68596 (line 3390, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 68596 (line 3390, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 100239 (line 26, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 100525 (line 35, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 100621 (line 43, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 104906 (line 63, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 106638 (line 234, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 106665 (line 241, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 106665 (line 241, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 107728 (line 346, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 107728 (line 346, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 107798 (line 388, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 108003 (line 508, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 108069 (line 546, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 108220 (line 626, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---

### Ticket 108637 (line 888, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: Stripe payment notification - billing noise

---


## swb_alert

### Ticket 60648 (line 1389, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60713 (line 1424, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60735 (line 1438, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60803 (line 1482, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60804 (line 1483, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60859 (line 1512, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60931 (line 1552, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60936 (line 1556, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 60953 (line 1561, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 61006 (line 1593, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 61087 (line 1634, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 61328 (line 1775, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 61336 (line 1782, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 62076 (line 2196, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 62741 (line 2226, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 63396 (line 2271, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 65498 (line 2455, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 65553 (line 2459, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 65565 (line 2468, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 66002 (line 2493, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 67276 (line 2589, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 68768 (line 3490, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 100735 (line 50, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 105737 (line 146, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 108020 (line 519, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 108431 (line 768, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 108669 (line 908, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 109554 (line 1313, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---

### Ticket 109570 (line 1324, user)

**Action**: DROP - This ticket will be excluded from training data

**Reason**: System diagnostic dump - irrelevant system info

---


## zendesk_merge

### Ticket 60657 (line 1397, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
This is a follow-up to your previous request #60341 "Question about iShowU Instant"

From customer paulespositoa@gmail.com

You asked in the last support email how I got confused about the product features. This page here said iOS recording, so I bought it straight away. Sorry for the hassle
```

**Pre**:
```
Request #60658 "The page that mentions iOS recor..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #60658:
```

**Post**:
```


This is a follow-up to your previous request #60341 "Question about iShowU Instant"

From customer paulespositoa@gmail.com

You asked in the last support email how I got confused about the product features. This page here said iOS recording, so I bought it straight away. Sorry for the hassle
```

---

### Ticket 60856 (line 1510, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi Uma,

We tried this account which you shared credentials in the application end and got the below error.. but we were able to access this account credentials in shinywhitebox website login portal..

 



Hi Support Team,

Pls refer the enclosed error and help us to fix it..



 

JANARTHANAN MAHALINGAM
Technical Support Analyst
IT Operations,
Floor 7, Prestige Polygon, 471 Anna Sala, Chennai, 600 035 India
o (1) 800.324.7317  x 6635
e janarthanan.mahalingam@rrd.com
w rrd.com (https://www.rrdonnelley.com/)
```

**Pre**:
```
Request #60857 "ST200031626 : Unable to Activate..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #60857:
```

**Post**:
```


Hi Uma,

We tried this account which you shared credentials in the application end and got the below error.. but we were able to access this account credentials in shinywhitebox website login portal..

 



Hi Support Team,

Pls refer the enclosed error and help us to fix it..



 

JANARTHANAN MAHALINGAM
Technical Support Analyst
IT Operations,
Floor 7, Prestige Polygon, 471 Anna Sala, Chennai, 600 035 India
o (1) 800.324.7317  x 6635
e janarthanan.mahalingam@rrd.com
w rrd.com (https://www.rrdonnelley.com/)
```

---

### Ticket 61031 (line 1606, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hello! The subject line contains my ishowu hd pro software license which I used to obtain an upgrade to ishowu instant. However, I did not get the key to the latter yet!

Please assist. I need the key to ishowu instant soon to start my online work.

Prof. Dr. Ozan Yarman
www.ozanyarman.com

ozanyarman@gmail.com
ozanyarman@ozanyarman.com
```

**Pre**:
```
Request #61034 "SWB-A1D4-C638-5583-6123-38F7-C23..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61034:
```

**Post**:
```


Hello! The subject line contains my ishowu hd pro software license which I used to obtain an upgrade to ishowu instant. However, I did not get the key to the latter yet!

Please assist. I need the key to ishowu instant soon to start my online work.

Prof. Dr. Ozan Yarman
www.ozanyarman.com

ozanyarman@gmail.com
ozanyarman@ozanyarman.com
```

---

### Ticket 61080 (line 1631, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I see this is a repeat of the other conversation, I'll merge this into the other one.
```

**Pre**:
```
Request #61081 "I have a problem using IShowU in..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61081:
```

**Post**:
```


I see this is a repeat of the other conversation, I'll merge this into the other one.
```

---

### Ticket 61092 (line 1637, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Well, to complement my previous message, I have found out that SWB Audio Capture was also related to iSHowU Studio 2. Therefore, I tried to use it. When setting both input and output to SWB Audio Capture, the meter on the System Preferences pane would move. However, the Toggle Control Panel kept telling me that there was no audio. I tried to capture some 15 seconds of the movie, anyway. Lo and behold, there was no audio. Thanks for your patience and cooperation with this. I have exhausted all my resources here. I will wait for your answer. Thank you.
```

**Pre**:
```
Request #61093 "Audio Capture on iShowU Studio 2" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61093:
```

**Post**:
```


Well, to complement my previous message, I have found out that SWB Audio Capture was also related to iSHowU Studio 2. Therefore, I tried to use it. When setting both input and output to SWB Audio Capture, the meter on the System Preferences pane would move. However, the Toggle Control Panel kept telling me that there was no audio. I tried to capture some 15 seconds of the movie, anyway. Lo and behold, there was no audio. Thanks for your patience and cooperation with this. I have exhausted all my resources here. I will wait for your answer. Thank you.
```

---

### Ticket 61246 (line 1727, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I love and depend on iShowU Instant and I’m suddenly recording sessions where no audio is captured. I’ll do a test recording and everything is fine and then the ultimate recording will have no audio.

I’m running 10.14.6 and suspect that the culprit might be the fact that I now have iShowU Audio Capture, MM Audio Device, and  SWB Audio Capture all installed on my Mac. Which should be doing the job? Should I kill others?
```

**Pre**:
```
Request #61244 "I love and depend on iShowU Inst..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61244:
```

**Post**:
```


I love and depend on iShowU Instant and I’m suddenly recording sessions where no audio is captured. I’ll do a test recording and everything is fine and then the ultimate recording will have no audio.

I’m running 10.14.6 and suspect that the culprit might be the fact that I now have iShowU Audio Capture, MM Audio Device, and  SWB Audio Capture all installed on my Mac. Which should be doing the job? Should I kill others?
```

---

### Ticket 61561 (line 1915, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi Damian, just replied on the previous ticket.
```

**Pre**:
```
Request #61562 "HELP!" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61562:
```

**Post**:
```


Hi Damian, just replied on the previous ticket.
```

---

### Ticket 61704 (line 2000, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I wrote earlier and got a nice reply about how you are not using SoundFlower any more, which was not my question.  The problem is this: SWB Audio Capture does not show up in my choices on iShowU Instant.  I do see it when I go to Sound in Preferences on my Mac, but it does not show up on iShowU Instant.  You have some help articles on iShowU Audio Capture, but I am not sure they are applicable to SWB Audio Capture, as I understand it.  I attach a picture.  Peter Gingiss
```

**Pre**:
```
Request #61743 "SWB Audio Capture Does Not Show Up" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61743:
```

**Post**:
```


I wrote earlier and got a nice reply about how you are not using SoundFlower any more, which was not my question.  The problem is this: SWB Audio Capture does not show up in my choices on iShowU Instant.  I do see it when I go to Sound in Preferences on my Mac, but it does not show up on iShowU Instant.  You have some help articles on iShowU Audio Capture, but I am not sure they are applicable to SWB Audio Capture, as I understand it.  I attach a picture.  Peter Gingiss
```

---

### Ticket 61936 (line 2116, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi there!

Just wanted to follow up with my email below

Thank you for your help!

Ced

Begin forwarded message:
```

**Pre**:
```
Request #61942 "Fwd: Wrong purchase" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #61942:
```

**Post**:
```


Hi there!

Just wanted to follow up with my email below

Thank you for your help!

Ced

Begin forwarded message:
```

---

### Ticket 62230 (line 2216, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I'm trying to help here.  I'm just asking to see exactly what you see, to verify my understanding.  Email is notoriously difficult to "debug" through.

I've had many people typing wrong codes into wrong apps; and many variations on that theme.
Sure; that might not be the problem here ... but you can at least send me a pic so I can strike that off my checklist?

Well; I can take a stab and say it might be permissions (that's been a thing).
Could also be an wrong code (there are 2 for Instant, depending on the feature set you buy).

Hard to know. Without seeing it.
```

**Pre**:
```
Request #62224 "Bot: Hi there! You've previously..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #62224:
```

**Post**:
```


I'm trying to help here.  I'm just asking to see exactly what you see, to verify my understanding.  Email is notoriously difficult to "debug" through.

I've had many people typing wrong codes into wrong apps; and many variations on that theme.
Sure; that might not be the problem here ... but you can at least send me a pic so I can strike that off my checklist?

Well; I can take a stab and say it might be permissions (that's been a thing).
Could also be an wrong code (there are 2 for Instant, depending on the feature set you buy).

Hard to know. Without seeing it.
```

---

### Ticket 63539 (line 2281, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
other info
```

**Pre**:
```
Request #63541 "canot valid key I bought this da..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #63541:
```

**Post**:
```


other info
```

---

### Ticket 66001 (line 2492, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi
Why have you resent the answer, and not answered my original questions?
I really need IShowU Studio Pro to record my keystrokes, I don’t want to uses a beta called Video Switcher thank you.
I just want the software to work how it used to
Rebecca
```

**Pre**:
```
Request #66457 "Two problems I need solving with..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #66457:
```

**Post**:
```


Hi
Why have you resent the answer, and not answered my original questions?
I really need IShowU Studio Pro to record my keystrokes, I don’t want to uses a beta called Video Switcher thank you.
I just want the software to work how it used to
Rebecca
```

---

### Ticket 66011 (line 2498, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I'm able to record and I can see it metering but I can't manage to get 
it to play. I watch the video.
I'm willing to pay for any help you'll give me.
```

**Pre**:
```
Request #66012 "Please Help!!!" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #66012:
```

**Post**:
```


I'm able to record and I can see it metering but I can't manage to get 
it to play. I watch the video.
I'm willing to pay for any help you'll give me.
```

---

### Ticket 68379 (line 3268, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi,

Could I please get assistance with this:



I purchased this software and received two licence keys.

I used the IShow licence key.

Can you please help me add the below licence key so I can activate the advanced features.



I don’t have the advance features and can’t seem to locate how to add the new (2nd) licence key.



Thank you.
```

**Pre**:
```
Request #68388 "can not use activation key" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #68388:
```

**Post**:
```


Hi,

Could I please get assistance with this:



I purchased this software and received two licence keys.

I used the IShow licence key.

Can you please help me add the below licence key so I can activate the advanced features.



I don’t have the advance features and can’t seem to locate how to add the new (2nd) licence key.



Thank you.
```

---

### Ticket 68709 (line 3452, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I urgently need help with setting up swb, I made it work first, but it stopped working, so I can't live stream now
```

**Pre**:
```
Request #68710 "need help with making swb work a..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #68710:
```

**Post**:
```


I urgently need help with setting up swb, I made it work first, but it stopped working, so I can't live stream now
```

---

### Ticket 105865 (line 168, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I’vedeactivated the license code from several of my Macs, but when I try
toactivate a license I get the error:


“License code has already been utilized”.


It should only be on 2 computers, now leaving me 2 more activations.


Help!


David
```

**Pre**:
```
Request #105883 "Fwd: Re: Your shinywhitebox ltd ..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #105883:
```

**Post**:
```


I’vedeactivated the license code from several of my Macs, but when I try
toactivate a license I get the error:


“License code has already been utilized”.


It should only be on 2 computers, now leaving me 2 more activations.


Help!


David
```

---

### Ticket 107691 (line 330, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
It is now 23.45 Israel Time 6 March 2024 and I have been waiting on Zoom since 23.00 expecting to speak to you.


I have now left the zoom meeting and I am going to bed.



Very disappointed



WhatsApp +972585228485
```

**Pre**:
```
Request #107717 "Zoom meeting 23.00 IL 6 March 2024" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #107717:
```

**Post**:
```


It is now 23.45 Israel Time 6 March 2024 and I have been waiting on Zoom since 23.00 expecting to speak to you.


I have now left the zoom meeting and I am going to bed.



Very disappointed



WhatsApp +972585228485
```

---

### Ticket 107862 (line 422, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi, I bought IshowU yesterday but I can't enter my licence number. It says "We were unable to complete the license activation of the request product.
My paypal account has been debited by .... What's going on?

My email address is correct: ac.louis54@proton.me

My invoice says

Your order

Order Number / Receipt: #61236167
Billing date: 01 May 2024 please keep me informed



 Envoyé avec la messagerie sécurisée Proton Mail.
```

**Pre**:
```
Request #107865 "unable to completre the license ..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #107865:
```

**Post**:
```


Hi, I bought IshowU yesterday but I can't enter my licence number. It says "We were unable to complete the license activation of the request product.
My paypal account has been debited by .... What's going on?

My email address is correct: ac.louis54@proton.me

My invoice says

Your order

Order Number / Receipt: #61236167
Billing date: 01 May 2024 please keep me informed



 Envoyé avec la messagerie sécurisée Proton Mail.
```

---

### Ticket 107885 (line 437, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I see, because the original license key was from several years ago and a different email address, although I have signed up with SWB using the new email and bought the software Instant, you have no record for the new address. Lost cash then?
John
```

**Pre**:
```
Request #107886 "Question about iShowU Instant" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #107886:
```

**Post**:
```


I see, because the original license key was from several years ago and a different email address, although I have signed up with SWB using the new email and bought the software Instant, you have no record for the new address. Lost cash then?
John
```

---

### Ticket 107955 (line 478, assistant)

**Useful in**: post | **Pattern feasible**: medium | **Action**: FALLBACK

**Pre**:
```
Request #107961 "Re: Your shinywhitebox ltd receipt" 
```

**Match**:
```
was closed and merged into this request
```

**Post**:
```
. Last comment in request #107961:
```

---

### Ticket 107986 (line 499, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
This is a follow to my recent reply; here is my receipt. Please refund and I will pay at the end of the trial period.
```

**Pre**:
```
Request #107990 "Re: Thanks for trying out SWB Au..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #107990:
```

**Post**:
```


This is a follow to my recent reply; here is my receipt. Please refund and I will pay at the end of the trial period.
```

---

### Ticket 108176 (line 601, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi. Going to merge this into your recent request so we have a single ticket going on re the probs activating v6.
```

**Pre**:
```
Request #108177 "Request regarding transaction ID..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #108177:
```

**Post**:
```


Hi. Going to merge this into your recent request so we have a single ticket going on re the probs activating v6.
```

---

### Ticket 108250 (line 641, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
This is a follow-up to your previous request #107836 "Re: Neil Clayton has update..."

Hello Neil



I’ve just updated my software,  I have entered the password from the email sent to me 8th August) – invoice number Receipt # 63887043



But, the updated version of V6 won’t accept my password.



Grateful for your help.



Thanks



Richard



Richard Broom

1 Byron Court

Banff

AB45 1FB

United Kingdom

info@rids.co.uk


+44 (0) 7 939 317 783
```

**Pre**:
```
Request #108249 "Re: Neil Clayton has updated "Re..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #108249:
```

**Post**:
```


This is a follow-up to your previous request #107836 "Re: Neil Clayton has update..."

Hello Neil



I’ve just updated my software,  I have entered the password from the email sent to me 8th August) – invoice number Receipt # 63887043



But, the updated version of V6 won’t accept my password.



Grateful for your help.



Thanks



Richard



Richard Broom

1 Byron Court

Banff

AB45 1FB

United Kingdom

info@rids.co.uk


+44 (0) 7 939 317 783
```

---

### Ticket 108369 (line 734, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hello,
I downloaded the app for a free 7 day trial and was somehow charged through my PayPal despite not having made an account until after I was notified of the charge. The account I now have under this email does not show my subscription or trial. I want to cancel my subscription.
```

**Pre**:
```
Request #108368 "SWB Audio App Cancellation" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #108368:
```

**Post**:
```


Hello,
I downloaded the app for a free 7 day trial and was somehow charged through my PayPal despite not having made an account until after I was notified of the charge. The account I now have under this email does not show my subscription or trial. I want to cancel my subscription.
```

---

### Ticket 108653 (line 898, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi,

I’ve already bought the Licence in 2011 for iShowU, and I've used it on my (old) Macbook for many years.
— Does my key (below) work if I want to install and to use iShowU6 on my new Mac Studio ?

Thanks for your answer.

Stéphan Hyronde
```

**Pre**:
```
Request #108662 "License" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #108662:
```

**Post**:
```


Hi,

I’ve already bought the Licence in 2011 for iShowU, and I've used it on my (old) Macbook for many years.
— Does my key (below) work if I want to install and to use iShowU6 on my new Mac Studio ?

Thanks for your answer.

Stéphan Hyronde
```

---

### Ticket 108727 (line 931, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi Neil,



I have explained everything to you in video format that i have uploaded - download the zipped

Video files here - link below;



https://drive.proton.me/urls/WYYPGGPW8M#FzzrYGHsHaAE



I hope you will find them helpful



Paul from Gosford NSW
```

**Pre**:
```
Request #108728 "Download Videos for explanation" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #108728:
```

**Post**:
```




Hi Neil,



I have explained everything to you in video format that i have uploaded - download the zipped

Video files here - link below;



https://drive.proton.me/urls/WYYPGGPW8M#FzzrYGHsHaAE



I hope you will find them helpful



Paul from Gosford NSW
```

---

### Ticket 109049 (line 1105, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi Mr. Clayton:  I hope all is well. I put in a help ticket last week because my wife was having intermittent problems with the video of her recordings not showing up for many minutes when she reviewed them in quicktime.
This doesn’t happen all the time, but she is finding it very problematic when she is recording zoom meetings.  Please let me know if you need any information to help us resolve this.  This is a new problem, she is running an iMac with the latest OS.



All the best,

William MIlberg

(the license is under Nancy Hebben nhebben@rcn.com
```

**Pre**:
```
Request #109044 "Support Need Second Request" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109044:
```

**Post**:
```


Hi Mr. Clayton:  I hope all is well. I put in a help ticket last week because my wife was having intermittent problems with the video of her recordings not showing up for many minutes when she reviewed them in quicktime.
This doesn’t happen all the time, but she is finding it very problematic when she is recording zoom meetings.  Please let me know if you need any information to help us resolve this.  This is a new problem, she is running an iMac with the latest OS.



All the best,

William MIlberg

(the license is under Nancy Hebben nhebben@rcn.com
```

---

### Ticket 109049 (line 1105, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Second request for help.
```

**Pre**:
```
Request #109024 "Weird IShowU Behavior" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109024:
```

**Post**:
```


Second request for help.
```

---

### Ticket 109063 (line 1113, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Do. I can’t get it to work.   Took the license number from an email sent to me today from shinywhitebox.


HELP!






James Koppel

caughtshort@yahoo.com
```

**Pre**:
```
Request #109062 "Upgrade path" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109062:
```

**Post**:
```


Do. I can’t get it to work.   Took the license number from an email sent to me today from shinywhitebox.


HELP!






James Koppel

caughtshort@yahoo.com
```

---

### Ticket 109265 (line 1229, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
**Subject:** **Re: iPad app**

**Date:** 28 October 2025 at 5:32:16 AM GMT 13

**To:** Neil Clayton <neil@shinywhitebox.com>



Hi Neil hope all is going well… curious that when I try to save to “Pro Res 422 HQ” it’s telling me that I have to purchase?  I had been using it before without any issues….



**Licence key**

8AC46BDF-88B9A5FD-B6F3C960-A8C302E5-4ABA98BE



Here’s the notification I am getting when trying to render with 422 HQ:



 ![image001.jpg](https://support.shinywhitebox.com/attachments/token/gOD3BrUryLdDaz4fd1wSXhgo9/?name=image001.jpg)



Let me know how to resolve this so I can use iShowU for Mac



 ![image002.gif](https://support.shinywhitebox.com/attachments/token/bJPrBfkEg5E1mm0zafqRlQ1qY/?name=image002.gif)
**Stephen Cataldo**

President at Kelsey Media Productions

**Phone**: 781-365-4800

**Email**: stephen@kelseypro.com

**www.kelseymediaproductions.com**



 ![image003.png](https://support.shinywhitebox.com/attachments/token/Kkoir4YicTbdMb7URhBC0XqnF/?name=image003.png)
 ![image004.png](https://support.shinywhitebox.com/attachments/token/JqIk8zN1Q1ry0G6IVdT1Qsson/?name=image004.png)
 ![image005.png](https://support.shinywhitebox.com/attachments/token/eAKGKYXhmRZR7vECdSAa6Mni7/?name=image005.png)
 ![image006.png](https://support.shinywhitebox.com/attachments/token/B0bOaUgRquOgh4kinA9W20dFl/?name=image006.png)











**Date: **Thursday, September 14, 2023 at 4:08 PM
**To: **Stephen Cataldo | Kelsey Media Productions <stephen@kelseypro.com>
**Subject: **Re: iPad app

I see you - replied in discord
```

**Pre**:
```
Request #109264 "iPad app" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109264:
```

**Post**:
```


**Subject:** **Re: iPad app**

**Date:** 28 October 2025 at 5:32:16 AM GMT 13

**To:** Neil Clayton <neil@shinywhitebox.com>



Hi Neil hope all is going well… curious that when I try to save to “Pro Res 422 HQ” it’s telling me that I have to purchase?  I had been using it before without any issues….



**Licence key**

8AC46BDF-88B9A5FD-B6F3C960-A8C302E5-4ABA98BE



Here’s the notification I am getting when trying to render with 422 HQ:



 ![image001.jpg](https://support.shinywhitebox.com/attachments/token/gOD3BrUryLdDaz4fd1wSXhgo9/?name=image001.jpg)



Let me know how to resolve this so I can use iShowU for Mac



 ![image002.gif](https://support.shinywhitebox.com/attachments/token/bJPrBfkEg5E1mm0zafqRlQ1qY/?name=image002.gif)
**Stephen Cataldo**

President at Kelsey Media Productions

**Phone**: 781-365-4800

**Email**: stephen@kelseypro.com

**www.kelseymediaproductions.com**



 ![image003.png](https://support.shinywhitebox.com/attachments/token/Kkoir4YicTbdMb7URhBC0XqnF/?name=image003.png)
 ![image004.png](https://support.shinywhitebox.com/attachments/token/JqIk8zN1Q1ry0G6IVdT1Qsson/?name=image004.png)
 ![image005.png](https://support.shinywhitebox.com/attachments/token/eAKGKYXhmRZR7vECdSAa6Mni7/?name=image005.png)
 ![image006.png](https://support.shinywhitebox.com/attachments/token/B0bOaUgRquOgh4kinA9W20dFl/?name=image006.png)











**Date: **Thursday, September 14, 2023 at 4:08 PM
**To: **Stephen Cataldo | Kelsey Media Productions <stephen@kelseypro.com>
**Subject: **Re: iPad app

I see you - replied in discord
```

---

### Ticket 109311 (line 1257, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
Hi Team, SWB is coming up with new payment plan that was already paid for the year.. I can’t access my app due to server is down on  your website..
```

**Pre**:
```
Request #109309 "Unable to access SWB" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109309:
```

**Post**:
```


Hi Team, SWB is coming up with new payment plan that was already paid for the year.. I can’t access my app due to server is down on  your website..
```

---

### Ticket 109465 (line 1281, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I can't login when I get to this link. I can login to my account. It looks like this link is for internal users. I also can not get to the screen you are showing in the email. When I try and open

the APP it shows"sharing" and then does a screen share on my screen.
```

**Pre**:
```
Request #109477 "ticket: http://support.shinywhit..." 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109477:
```

**Post**:
```



I can't login when I get to this link. I can login to my account. It looks like this link is for internal users. I also can not get to the screen you are showing in the email. When I try and open

the APP it shows"sharing" and then does a screen share on my screen.
```

---

### Ticket 109654 (line 1333, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
**Casey Wyatt
_pronouns: she/her_**
+19199719715

Subject: Re: Your SWB Audio App order




Hello? I need help with this!





**Casey Wyatt
_pronouns: she/her_**
+19199719715
```

**Pre**:
```
Request #109653 "Fwd: Your SWB Audio App order" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109653:
```

**Post**:
```




**Casey Wyatt
_pronouns: she/her_**
+19199719715

Subject: Re: Your SWB Audio App order




Hello? I need help with this!





**Casey Wyatt
_pronouns: she/her_**
+19199719715
```

---

### Ticket 109707 (line 1342, assistant)

**Useful in**: merged_content | **Pattern feasible**: improved | **Action**: EXTRACT_MERGED

**Extracted Merged Content**:
```
I'm talking about audio recorded from a video playing on my computer.
```

**Pre**:
```
Request #109663 "Question re iShowU Studio 2" 
```

**Match**:
```
was closed and merged into this request. Last comment in request #109663:
```

**Post**:
```


I'm talking about audio recorded from a video playing on my computer.
```

---

