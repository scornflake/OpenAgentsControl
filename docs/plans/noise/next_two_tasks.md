# Next Two Critical Tasks from ingest_follow_up2

Based on analysis of `docs/plans/ingest_follow_up2.md`, these are the two most important tasks to address noisy multi-turn SFT content.

## Task 1: Create Measurement Script (PRIORITY 1)

**Location**: `server/training/data/analyze_sft_noise.py`

**Purpose**: Establish baseline metrics before making any changes. This script will help us:
- Identify which noise sources are most problematic
- Quantify the impact of any fixes we implement
- Prioritize work based on actual data, not assumptions

### Requirements:
1. **Token analysis**: Calculate tiktoken count for concatenated messages content
2. **Quoted content detection**: Identify fraction of lines matching `^\s*>`
3. **Pattern matching**: Detect noise indicators in user turns:
   - System report patterns: "Machine Info", "System Software Overview", "Bluetooth:", "Graphics/Displays:"
   - Reseller patterns: "Paddle"
   - Diagnostic patterns: existing SWB banner matches
4. **Duplicate detection**: Estimate near-duplicate agent replies (especially long EOL templates)
5. **Aggregate reporting**: Provide summary statistics across entire dataset
6. **Per-row details**: Option to output detailed analysis for specific rows

### Implementation Plan:
1. Create new file: `server/training/data/analyze_sft_noise.py`
2. Add CLI interface compatible with existing patterns (use argparse)
3. Support both chatml.jsonl and sft/*.jsonl inputs
4. Use tiktoken for accurate token counting
5. Output JSON/CSV reports for further analysis
6. Add tests in `server/training/tests/test_analyze_sft_noise.py`

### Expected Output:
```json
{
  "total_rows": 12345,
  "token_stats": {
    "mean": 872.5,
    "median": 642,
    "p95": 1500,
    "max": 54321
  },
  "quoted_content": {
    "rows_with_quotes": 1234,
    "quote_ratio_mean": 0.15,
    "high_quote_rows": ["ticket_id_1", "ticket_id_2"]
  },
  "pattern_hits": {
    "machine_info": 45,
    "system_software": 32,
    "paddle": 89,
    "swb_diagnostics": 12
  },
  "duplicate_agent_replies": {
    "potential_duplicates": 234,
    "top_templates": [
      {"hash": "abc123", "count": 45, "length": 800},
      {"hash": "def456", "count": 32, "length": 950}
    ]
  }
}
```

---

## Task 2: Extend Diagnostic Stripping (PRIORITY 2)

**Location**: `server/training/zendesk/strip_diagnostics.py`

**Purpose**: Fix the root cause of noise by improving ingestion-time stripping. Focus on system report dumps that aren't caught by current SWB detectors.

### Requirements:
1. **New diagnostic patterns** for non-SWB system reports:
   - "Machine Info" + "System Software Overview" combinations
   - iShowU Studio alert layouts
   - Apple-style section headers (Bluetooth, Graphics/Displays)
2. **Enhanced detection logic**:
   - Treat blocks as removable when multiple strong signals appear together
   - Apply length thresholds to avoid false positives
   - Cut from first anchor to EOF (same strategy as existing SWB cuts)
3. **Optional Paddle reseller stripping** (if precision is high):
   - Conservative regexes for common Paddle handoff templates
   - High-precision gating to avoid deleting legitimate user content
4. **Tests**: Comprehensive test coverage with real redacted samples from NDJSON
5. **Backward compatibility**: Don't break existing SWB detection

### Implementation Plan:
1. Extend `strip_diagnostics.py` with new patterns
2. Add configuration options in `server/config/zendesk_body_strip.yaml`
3. Create tests using real samples (redacted) from openai-4o dataset
4. Update `to_ndjson.py` to use enhanced diagnostics
5. Verify no regression in existing diagnostic stripping
6. Document new patterns and their rationale

### Pattern Examples:
```python
# Apple System Report style blocks
APPLE_SYSTEM_REPORT_PATTERNS = [
    r"Machine Info.*?System Software Overview",  # Combined pattern
    r"(Bluetooth:|Graphics/Displays:).*?(?:\n\n|$)",  # Section patterns with lookahead
    r"iShowU Studio.*?Error\s+[0-9]+"  # App-specific alert layouts
]

# Paddle reseller boilerplate (conservative)
PADDLE_HANDOFF_PATTERNS = [
    r"Forwarded to the seller via Paddle",  # High precision phrase
    r"Paddle payment confirmation.*?order_id"
]
```

### Validation:
- Run measurement script before and after changes
- Compare token statistics, quoted content ratios
- Manual spot-checks on flagged tickets
- Ensure no legitimate user content is removed

---

## Dependencies and Order

1. **Task 1 must come first** - We need baseline metrics to:
   - Prove the problem exists
   - Prioritize which noise sources matter most
   - Measure the impact of Task 2

2. **Task 2 depends on Task 1 results** - The measurement data will tell us:
   - Which patterns to prioritize in diagnostic stripping
   - What length thresholds to use
   - Whether Paddle stripping is worth implementing

## Success Criteria

### For Task 1 (Measurement Script):
- [ ] Script created and working on sample datasets
- [ ] Accurate token counting with tiktoken
- [ ] Pattern detection working correctly
- [ ] Tests passing (80%+ coverage)
- [ ] Can run on openai-4o dataset without errors

### For Task 2 (Diagnostic Stripping):
- [ ] New patterns implemented in `strip_diagnostics.py`
- [ ] Tests covering real-world samples (redacted)
- [ ] No regression in existing functionality
- [ ] Measurement shows improvement in noise metrics
- [ ] Documentation updated with new patterns

---

## Related Files

- `docs/plans/ingest_follow_up2.md` - Original plan document
- `server/training/zendesk/strip_diagnostics.py` - Current diagnostic stripping implementation
- `server/training/tests/test_strip_diagnostics.py` - Existing tests
- `server/training/data/export_sft.py` - SFT export (mentioned in context)
- `server/config/zendesk_body_strip.yaml` - Configuration for body stripping
