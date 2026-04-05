# Task Analysis Summary

## Document Analyzed
`docs/plans/ingest_follow_up2.md` - Ingest follow-up for noisy multi-turn SFT content in openai-4o dataset

## Key Findings

The document identifies several types of noise in the training data:
1. **System report dumps** (macOS/app system reports) not caught by current diagnostic strippers
2. **Long quoted emails/nested threads** surviving reply-header stripping  
3. **Reseller boilerplate** (Paddle handoff templates)
4. **Repeated stock agent blocks** (Catalina/32-bit EOL messages)
5. **Typos** in user content

## Recommended Approach (from document)

The document suggests a layered approach:
- **A. Measure first** - Establish baseline metrics before making changes
- **B. Ingest-time fixes** - Extend diagnostic and boilerplate stripping
- **C. Coarse data gates** - Tighten size filters if needed
- **D. Template deduplication** - Handle repeated EOL agent blocks
- **E. Structural bugs** - Separate issue with back-to-back assistant turns

## Next Two Critical Tasks

### Task 1: Create Measurement Script (PRIORITY HIGH)

**Rationale**: The document explicitly states "Measure first" as step A in the recommended approach. Without baseline metrics, we cannot:
- Prove the problem exists quantitatively
- Prioritize which noise sources are most problematic
- Measure the impact of any fixes we implement
- Make data-driven decisions about where to focus effort

**Location**: `server/training/data/analyze_sft_noise.py`

**What it should measure**:
- Total tiktoken count per row (for training cost estimation)
- Quoted-line ratio (fraction of lines matching `^\s*>`)
- Pattern hits for noise indicators in user turns:
  - System report patterns: "Machine Info", "System Software Overview"
  - Reseller patterns: "Paddle"
  - Diagnostic patterns: existing SWB banner matches
- Gold assistant length percentiles
- Near-duplicate agent reply detection (for EOL templates)

**Expected deliverable**: A script that outputs both aggregate statistics and per-row details, allowing us to identify the most problematic noise sources.

---

### Task 2: Extend Diagnostic Stripping (PRIORITY HIGH)

**Rationale**: The largest bucket of noise is likely non-SWB system report dumps. These are causing multi-turn user content that shouldn't be in the training data. This is a production fix at the ingestion level that will prevent noisy data from entering the pipeline.

**Location**: `server/training/zendesk/strip_diagnostics.py`

**What needs to be enhanced**:
1. **New diagnostic anchors** for Apple System Report-style blocks:
   - "Machine Info" + "System Software Overview" combinations
   - iShowU Studio alert layouts
   - Apple-style section headers (Bluetooth, Graphics/Displays)
   
2. **Improved detection logic**:
   - Treat blocks as removable when multiple strong signals appear together
   - Apply length thresholds to avoid false positives
   - Cut from first anchor to EOF (same strategy as existing SWB cuts)
   
3. **Optional Paddle reseller stripping** (if precision is high):
   - Conservative regexes for common Paddle handoff templates
   - High-precision gating to avoid deleting legitimate user content

4. **Comprehensive tests**: Using real redacted samples from NDJSON

---

## Why This Order?

1. **Task 1 must come first** because:
   - We need baseline metrics to prove the problem exists
   - The measurement data will tell us which patterns to prioritize
   - We can't evaluate Task 2's success without before/after metrics
   
2. **Task 2 depends on Task 1 results** because:
   - The measurement script will show us which noise sources are most problematic
   - We'll know what length thresholds to use based on actual data
   - We can make informed decisions about Paddle stripping precision requirements

---

## Additional Context

The document mentions that `export_sft.py` explicitly does NOT run body strip (Phase 4 spec). This means:
- All filtering must happen before chatml.jsonl is created
- The diagnostic stripping enhancements will directly improve the quality of chatml.jsonl
- Any fixes at the export stage would be too late (the noise is already in the data)

## Next Steps

1. **Implement Task 1** - Create measurement script and run it on openai-4o dataset
2. **Analyze results** - Identify which noise sources are most problematic
3. **Implement Task 2** - Extend diagnostic stripping based on measurement findings
4. **Re-run measurements** - Verify improvement in noise metrics
5. **Consider Tasks C and D** - Data gates and template deduplication if still needed after A+B

---

## Files to Review Before Starting

- `server/training/zendesk/strip_diagnostics.py` - Current diagnostic stripping implementation
- `server/training/tests/test_strip_diagnostics.py` - Existing tests (for patterns)
- `server/config/zendesk_body_strip.yaml` - Configuration for body stripping
- `server/training/data/export_sft.py` - To understand what happens at export stage
