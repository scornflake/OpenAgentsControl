# Proposed Plan: Large Dump Pattern Analysis for OpenAI-4o Dataset

## 1. Objective
Identify and categorize large text dumps in `chatml.jsonl` that provide minimal conversational value for training data, including paddle canned responses, system dumps, diagnostic dumps, crash logs, and subscription cancellation requests.

## 2. Scope
- **Target file**: `/home/neil/Development/ai/support-trainer/server/data/datasets/openai-4o/chatml.jsonl`
- **Dataset size**: 3,634 rows, ~4.5M characters of message content
- **Focus**: Large text blocks (>200-500 chars depending on type) that don't add meaningful conversational context

## 3. Methodology

### 3.1 Pattern-Based Detection
Use regex patterns and heuristics to identify noise categories:

| Category | Detection Method | Length Threshold | Rationale |
|----------|-----------------|------------------|-----------|
| **Paddle Canned Responses** | Regex for Paddle.com forwarding patterns | >200 chars | Standardized order/license emails |
| **System Dumps** | Apple system info section headers | >500 chars | Machine diagnostics, not conversational |
| **Crash Logs** | Process/stack trace patterns | >500 chars | Technical debugging data |
| **Subscription Cancellation** | Keyword matching | >20 chars | Repetitive, low-information requests |
| **Email Signatures** | Signature separators + contact info | >100 chars | Metadata, not conversation content |
| **Quoted Email Threads** | Lines starting with `>` | >200 chars | Forwarded content, not new input |
| **License Key Exposures** | License key pattern matching | >30 chars | Sensitive data, not conversational |
| **Gibberish** | Non-alphabetic character ratio | >50 chars | Low-quality text |
| **Non-English Content** | Non-ASCII character sequences | >10 chars | Language mismatch for English training |

### 3.2 Context Preservation
For each match, capture:
- Full matched text (no trimming)
- Ticket ID and comment index
- Surrounding conversation context (5 messages before/after)
- Pattern matched and confidence score

### 3.3 Categorization Logic
- **Primary category**: First matching pattern (priority order)
- **Secondary tags**: Additional patterns that also match
- **Overlap handling**: Record all matches, flag conflicts for manual review

## 4. Implementation Plan

### Phase 1: Script Development (2-3 hours)
1. **Create analysis script** (`scripts/analyze_large_dumps.py`):
   - JSONL parser with streaming for large files
   - Pattern matching engine with configurable thresholds
   - Context extraction around matches
   - Markdown report generator

2. **Pattern library**:
   - Import existing patterns from `training/data/analyze_sft_noise.py`
   - Add new patterns for subscription requests, signatures, etc.
   - Configurable length thresholds per category

3. **Output structure**:
   - JSON intermediate file with all matches
   - Human-readable markdown report
   - Summary statistics

### Phase 2: Execution & Validation (1-2 hours)
1. **Run analysis** on full dataset
2. **Manual validation** of 10% sample per category
3. **Pattern refinement** based on false positives
4. **Generate final report** with examples

### Phase 3: Documentation (1 hour)
1. **Create report** (`plans/noise/o4_noise_analysis_3.md`)
2. **Document findings** with full examples
3. **Provide recommendations** for data cleaning

## 5. Expected Outputs

### 5.1 Analysis Report Structure
```
# Large Dump Pattern Analysis: OpenAI-4o Dataset

## Executive Summary
- Total rows analyzed: 3,634
- Total dump characters: [calculated]
- Percentage of dataset: [calculated]

## Category Analysis
### 1. Paddle Canned Responses
- Pattern: [regex]
- Count: [number]
- Total characters: [number]
- Examples: [full ticket context]

[Repeat for each category]

## Cross-Category Analysis
- Overlap matrix
- Most problematic tickets
- Character distribution

## Recommendations
- Categories to remove/keep
- Preprocessing suggestions
- False positive mitigation
```

### 5.2 Data Files
1. `large_dumps_analysis.json` - Structured match data
2. `large_dumps_report.md` - Human-readable report
3. `pattern_validation.csv` - Manual validation results

## 6. Validation Approach

### 6.1 Automated Checks
- Pattern match accuracy (precision/recall)
- Length threshold optimization
- Category overlap analysis

### 6.2 Manual Review
- 10% random sample per category
- Edge case examination
- False positive analysis

### 6.3 Quality Metrics
- **Precision**: % of matches that are true noise
- **Recall**: % of noise captured
- **Coverage**: % of dataset categorized

## 7. Risk Assessment

### 7.1 Technical Risks
- **False positives**: Legitimate long responses flagged as noise
  - *Mitigation*: Context-aware filtering, manual validation
- **Performance**: Large file processing
  - *Mitigation*: Streaming parser, chunk processing
- **Pattern drift**: Changing email formats
  - *Mitigation*: Regular pattern updates

### 7.2 Data Quality Risks
- **Over-filtering**: Removing valuable training examples
  - *Mitigation*: Conservative thresholds, human review
- **Under-filtering**: Missing noise categories
  - *Mitigation*: Multiple detection methods, iterative improvement

## 8. Success Criteria
1. **Identification**: ≥90% of large dumps correctly categorized
2. **Documentation**: Full context preserved for manual verification
3. **Actionable**: Clear recommendations for data cleaning
4. **Reproducible**: Script can be re-run on updated datasets

## 9. Timeline & Effort
- **Total estimated effort**: 4-6 hours
- **Dependencies**: Access to dataset, pattern libraries
- **Deliverables**: Analysis script, validation report, recommendations

## 10. Next Steps (Upon Approval)
1. Create analysis script with pattern library
2. Run initial analysis on dataset
3. Validate results with manual sampling
4. Refine patterns based on findings
5. Generate final report with recommendations
6. Plan integration into data preprocessing pipeline

---

**Note**: This plan assumes read-only access to the dataset during analysis. All file modifications would be limited to creating new analysis outputs, not modifying the original dataset.