# SFT Noise Analysis

Analyzes ChatML/SFT datasets for training noise — things that hurt model quality.

## What It Measures

Unlike simple keyword presence, this analyzes **magnitude** — distinguishing brief mentions from massive dumps.

| Metric | What It Measures | Bad | Good |
|--------|------------------|-----|------|
| **Token stats** | Conversation length | Very high max — truncation, oversized examples | p95 < 2048 |
| **Quoted content** | Email quote noise in user turns | High ratio + many rows | Low rows, low ratio |
| **machine_info_dump** | Apple "Machine Info" **dumps** (>500 chars) | 17 rows, avg 6,982 chars each | Zero or minimal |
| **system_software_dump** | Apple "System Software Overview" dumps | Massive system info blocks | Zero |
| **bluetooth_dump** | Apple Bluetooth section dumps | System info sections | Zero |
| **graphics_displays_dump** | Apple Graphics/Displays dumps | System info sections | Zero |
| **paddle_reseller_dump** | Paddle reseller handoff **dumps** (>150 chars) | 90 rows, avg 1,407 chars - forwarded emails with license keys | Zero |
| **swb_diagnostics_dump** | SWB license banners | License/system banners | Zero |
| **Duplicate agent replies** | Repeated EOL templates | Many high-count templates | Unique responses |

## Why Magnitude Matters

**Brief mention** (not noise):
> "Can you help me with Machine Info on my Mac?"

**Massive dump** (noise):
```
Machine Info
===================================
Software:
  System Software Overview:
    System Version: macOS 13.5.2 (22G91)
    Kernel Version: Darwin 22.6.0
    Boot Volume: Macintosh HD
    ...
```

**Same keyword, very different signal.**

## Interpreting Results

### Sample output from openai-4o baseline:
```
Noise Dumps (chars indicate magnitude):
  paddle_reseller_dump:
    rows: 90, total_chars: 126615, avg_chars: 1407
  machine_info_dump:
    rows: 17, total_chars: 118691, avg_chars: 6982
  bluetooth_dump:
    rows: 17, total_chars: 59012, avg_chars: 3471
  graphics_displays_dump:
    rows: 28, total_chars: 39840, avg_chars: 1423

Duplicate Agent Replies (potential): 19
  hash=0eeffe93f0ce5235 count=22 length=1608
```

### Key findings:
- **Paddle** is the most common noise source by row count (90 rows)
- **Apple system dumps** are rarer but massive when they hit (avg 7K chars for machine_info)
- **19 duplicate templates** with up to 22 copies each

## Running

```bash
cd server

# Console output (shows everything)
./.venv/bin/python -m training.data analyze-sft-noise \
  --input data/datasets/openai-4o/chatml.jsonl

# JSON output to file (for programmatic analysis)
./.venv/bin/python -m training.data analyze-sft-noise \
  --input data/datasets/openai-4o/chatml.jsonl \
  --output /tmp/noise_report.json

# Or use the wrapper script
./noise_analysis.zsh data/datasets/openai-4o
```

## Output Format

```json
{
  "total_rows": 3635,
  "token_stats": {
    "mean": 318.5,
    "median": 201,
    "p95": 914,
    "max": 12517
  },
  "quoted_content": {
    "rows_with_quotes": 70,
    "quote_ratio_mean": 0.257,
    "high_quote_rows": [104948, 106554, ...],
    "high_quote_count": 24
  },
  "noise_dumps": {
    "paddle_reseller_dump": {
      "rows_affected": 90,
      "total_noise_chars": 126615,
      "avg_noise_chars_per_row": 1407,
      "sample_ticket_ids": [...]
    },
    "machine_info_dump": {
      "rows_affected": 17,
      "total_noise_chars": 118691,
      "avg_noise_chars_per_row": 6982,
      "sample_ticket_ids": [...]
    }
  },
  "duplicate_agent_replies": {
    "potential_duplicates": 19,
    "top_templates": [
      {"hash": "abc123", "count": 22, "length": 1608}
    ]
  }
}
```

## Next Steps

Use baseline metrics to prioritize work. After implementing diagnostic stripping (Task 2), re-run to measure improvement:

```bash
# Before
./noise_analysis.zsh data/datasets/openai-4o > before.txt

# After Task 2 changes...
# After
./noise_analysis.zsh data/datasets/openai-4o > after.txt

# Compare
diff before.txt after.txt
```
