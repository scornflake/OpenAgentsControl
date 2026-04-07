# Stage 2: Zendesk to NDJSON Conversion

## Overview

Stage 2 transforms raw per-ticket JSON files (exported from Zendesk in Stage 1) into a single NDJSON (Newline-Delimited JSON) file with field projection, text cleaning, and filtering. This stage is critical for preparing training data by removing noise and standardizing the format.

**Input**: `data/raw_zendesk/{ticket_id}.json` (one file per ticket)  
**Output**: `data/datasets/tickets.ndjson` (single NDJSON file)

## Pipeline Position

```mermaid
graph LR
    A[Stage 1: Pull] --> B[Stage 2: NDJSON]
    B --> C[Stage 3: Answer Selection]
    B --> D[Stage 4: Visualization]
    
    style B fill:#e1f5fe
```

## High-Level Flow

```mermaid
sequenceDiagram
    participant User
    participant Shell as 2-zendesk-to-ndjson.zsh
    participant Python as training.zendesk.to_ndjson
    participant Config as Config Files
    participant FS as File System
    
    User->>Shell: Run stage 2
    Shell->>Python: Execute module
    Python->>Config: Load field projection config
    Python->>Config: Load body strip config
    Python->>FS: Read raw ticket files
    loop For each ticket
        Python->>Python: Validate & filter
        Python->>Python: Project fields
        Python->>Python: Strip body text
        Python->>Python: Check token limits
        Python->>FS: Write NDJSON line
    end
    Python->>FS: Replace temp file with final output
    Python-->>User: Summary statistics
```

## Detailed Code Walkthrough

### 1. Entry Point: Shell Script

**File**: `server/2-zendesk-to-ndjson.zsh`

```zsh
#!/usr/bin/env zsh
# Stage 2 — raw per-ticket JSON under data/raw_zendesk -> NDJSON
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3
exec "$PY" -m training.zendesk to-ndjson "$@"
```

**Purpose**: Thin wrapper that:
1. Sets working directory to `server/`
2. Uses virtual environment Python if available
3. Delegates to Python module `training.zendesk to-ndjson`
4. Passes all arguments through (`"$@"`)

### 2. Main Python Module: `to_ndjson.py`

**File**: `server/training/zendesk/to_ndjson.py`

#### 2.1 Function: `_iter_ticket_paths()`

```python
def _iter_ticket_paths(data_dir: Path) -> list[Path]:
    """Per-ticket exports are numeric `{id}.json`; skip sync_state.json and other files."""
    out: list[Path] = []
    for p in sorted(data_dir.glob("*.json")):
        stem = p.stem
        if stem == "sync_state":
            continue
        if stem.isdigit():
            out.append(p)
    return out
```

**Purpose**: Discovers ticket files by:
- Globbing for `*.json` in the data directory
- Skipping `sync_state.json` (Zendesk sync metadata)
- Only including files with numeric names (ticket IDs)
- Returning sorted list for deterministic processing

#### 2.2 Function: `_project_record_for_ndjson()`

```python
def _project_record_for_ndjson(path: Path, record: dict[str, Any], cfg: FieldsConfig) -> dict[str, Any]:
    projected = project_record(record, cfg)
    tid = projected["ticket"].get("id")
    if type(tid) is not int:
        raise ProjectionError(f"ticket.id must be an integer, got {type(tid).__name__!r}")
    if tid != int(path.stem):
        raise ProjectionError(
            f"ticket.id {tid} does not match source filename {path.name} (expected {path.stem})"
        )
    return projected
```

**Purpose**: Projects fields and validates consistency:
1. Applies field projection via `project_record()`
2. Validates `ticket.id` is an integer
3. Ensures ticket ID matches filename (data integrity check)

#### 2.3 Main Function: `run_to_ndjson()`

This is the core processing function. Here's the flow:

```mermaid
flowchart TD
    A[Start run_to_ndjson] --> B[Load configs]
    B --> C[Iterate ticket files]
    C --> D{Read JSON}
    D -->|Success| E[Check spam/diagnostics]
    D -->|Failure| F[Abort with error]
    E -->|Skip| G[Log skip reason]
    E -->|Pass| H[Project fields]
    H --> I[Strip body text]
    I --> J[Check token limits]
    J -->|Oversized| K[Skip ticket]
    J -->|OK| L[Write NDJSON line]
    L --> M[More tickets?]
    M -->|Yes| C
    M -->|No| N[Replace temp file]
    N --> O[Print summary]
    
    style G fill:#ffebee
    style K fill:#ffebee
    style F fill:#ffcdd2
```

##### Configuration Loading

```python
# Load field projection config
cfg: FieldsConfig | None = None
if not full:
    cfg_path = Path(args.fields_config)
    cfg = load_fields_config(cfg_path)

# Load body strip config
body_strip_cfg: BodyStripConfig | None = None
if not full:
    strip_path = Path(getattr(args, "body_strip_config", "config/zendesk_body_strip.yaml"))
    body_strip_cfg = load_body_strip_config(strip_path)

# Load author validation config (optional)
if validate_agent_authors:
    authors_path = Path(getattr(args, "authors_config", "config/zendesk_author_ids.yaml"))
    author_map = load_author_map(authors_path)
```

##### Processing Loop

```python
for path in paths:
    # 1. Read and parse JSON
    text = path.read_text(encoding="utf-8")
    record = json.loads(text)
    
    # 2. Check spam/diagnostics (skip entire ticket)
    reason = skip_reason_for_stored_export(record)
    if reason is not None:
        print(f"to-ndjson: skip ticket {tid} ({reason})")
        continue
    
    # 3. Project fields (unless --full mode)
    if full:
        out_obj = dict(record)
    else:
        out_obj = _project_record_for_ndjson(path, record, cfg)
        
        # 4. Check for diagnostic/crash noise
        if ticket_has_diagnostic_or_crash_noise(out_obj, body_strip_cfg):
            print(f"to-ndjson: skip ticket {tid} (diagnostic_or_crash)")
            continue
        
        # 5. Strip body text
        apply_body_strip_to_record(out_obj, body_strip_cfg, ticket_id=tid)
    
    # 6. Validate agent authors (optional)
    if validate_agent_authors and author_map is not None:
        validate_agent_comment_authors(out_obj, author_map, ticket_ctx=str(path))
    
    # 7. Check token limits
    if token_enc is not None:
        os_reason = skip_reason_oversized_fields(out_obj, enc=token_enc, max_tokens=max_field_tokens)
        if os_reason is not None:
            print(f"to-ndjson: skip ticket {tid} ({os_reason})")
            continue
    
    # 8. Write NDJSON line
    line = json.dumps(out_obj, ensure_ascii=False, separators=(",", ":"))
    validate_line_roundtrip(line)  # Ensure no embedded newlines
    fh.write(line + "\n")
    written += 1
```

##### Atomic File Replacement

```python
# Write to temp file first
fd, tmp_name = tempfile.mkstemp(suffix=".ndjson.tmp", prefix="tickets_", dir=str(out_path.parent))
tmp_path = Path(tmp_name)

try:
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        # ... processing loop ...
        pass
    
    # Atomic replace on success
    os.replace(tmp_path, out_path)
    
finally:
    # Cleanup temp file on failure
    if tmp_path.exists():
        tmp_path.unlink()
```

**Why atomic?** Prevents partial writes if process is interrupted. The `os.replace()` is atomic on POSIX systems.

### 3. Field Projection: `fields_config.py`

**File**: `server/training/zendesk/fields_config.py`

#### 3.1 Configuration Structure

```yaml
# config/zendesk_export_fields.yaml
schema_version: 1

root:
  include:
    - fetched_at
    - source

ticket:
  include:
    - id
    - url
    - created_at
    - subject
    - description
    - via
  via_pick:           # Optional: narrow ticket.via to specific paths
    - channel
    - source.from.address
  required:
    - id
    - subject

comments:
  each:
    include:
      - id
      - author_id
      - body
      - created_at
    required:
      - id
      - created_at
```

#### 3.2 Projection Logic

```mermaid
graph TD
    A[Raw Record] --> B[Project root fields]
    A --> C[Project ticket fields]
    A --> D[Project comment fields]
    
    B --> B1[fetched_at]
    B --> B2[source]
    
    C --> C1[Basic fields]
    C --> C2{via_pick set?}
    C2 -->|Yes| C3[Narrow via object]
    C2 -->|No| C4[Copy full via]
    
    D --> D1[For each comment]
    D1 --> D2[Project fields]
    D1 --> D3[Validate required]
    
    style C3 fill:#e8f5e8
    style C4 fill:#e8f5e8
```

**Key functions**:

1. **`project_record()`**: Main entry point
   - Projects root, ticket, and comment fields
   - Validates required fields exist

2. **`project_via_paths()`**: Narrows `ticket.via` object
   - Takes dot-paths like `source.from.address`
   - Builds pruned nested structure
   - Skips missing paths gracefully

3. **`validate_line_roundtrip()`**: Ensures NDJSON integrity
   - Checks for embedded newlines
   - Validates JSON round-trips correctly

### 4. Body Stripping: `body_strip.py`

**File**: `server/training/zendesk/body_strip.py`

#### 4.1 Stripping Pipeline

```mermaid
graph LR
    A[Raw HTML text] --> B[Normalize to plain text]
    B --> C[Strip diagnostics/crashes]
    C --> D[Strip boilerplate]
    D --> E[Strip reply headers]
    E --> F[Strip forwarded messages]
    F --> G[Strip signatures]
    G --> H[Strip marketing/footer]
    H --> I[Clean text]
    
    style B fill:#fff3e0
    style C fill:#ffebee
    style G fill:#e8f5e8
```

#### 4.2 Key Functions

**`apply_body_strip_to_record()`**:
```python
def apply_body_strip_to_record(
    obj: dict[str, Any],
    cfg: BodyStripConfig,
    *,
    ticket_id: int,
    verbose_emit: Callable[[int, str, str, str], None] | None = None,
) -> None:
    """Mutate projected record: ticket.description and comments[].body when present."""
```

Processes:
1. **Ticket subject**: Strips crash/CSAT subject lines
2. **Ticket description**: Full pipeline stripping
3. **Comment bodies**: Full pipeline stripping for each comment

**`ticket_has_diagnostic_or_crash_noise()`**:
```python
def ticket_has_diagnostic_or_crash_noise(
    obj: dict[str, Any], cfg: BodyStripConfig
) -> bool:
    """True if diagnostic/crash detectors would strip something."""
```

Used to drop entire tickets when `diagnostics.drop_ticket_if_detected` is enabled.

#### 4.3 Configuration Sections

| Section | Purpose | Example |
|---------|---------|---------|
| `diagnostics` | Crash dumps, SWB bundles | `swb_support_bundle: true` |
| `noise` | Canned responses, alerts | `drop_canned_cancel: true` |
| `boilerplate` | Zendesk follow-up lines | `strip_followup_opener: true` |
| `signature` | Email signatures | `delimiter_line: "--"` |
| `forwarded_strip` | Gmail forwarded headers | `enabled: true` |
| `reply_header_strip` | "On ... wrote:" tails | `max_rounds: 12` |
| `pipeline` | Footer/marketing strips | `max_rounds: 12` |

#### 4.4 Stripping Pipeline Architecture

The body stripping uses a modular pipeline architecture:

```mermaid
graph TD
    A[Raw HTML text] --> B[strip_common.normalize_text]
    B --> C[strip_diagnostics]
    C --> D[strip_noise]
    D --> E[strip_boilerplate]
    E --> F[strip_forwarded]
    F --> G[strip_reply_headers]
    G --> H[strip_pipeline_run]
    H --> I[strip_signatures]
    I --> J[strip_violations check]
    
    subgraph "strip_pipeline.py"
        H
        I
        J
    end
    
    subgraph "strip_common.py"
        B
        E
        G
    end
    
    subgraph "strip_diagnostics.py"
        C
    end
    
    subgraph "strip_noise.py"
        D
    end
    
    style H fill:#e3f2fd
    style I fill:#e8f5e8
    style J fill:#fff3e0
```

**Key modules**:

| Module | Purpose |
|--------|---------|
| `strip_common.py` | HTML normalization, name detection, salutation helpers |
| `strip_diagnostics.py` | Crash dumps, SWB bundles, CSAT subjects |
| `strip_noise.py` | Canned responses, alerts, Stripe notifications |
| `strip_pipeline.py` | Main orchestrator, signature/footer stripping |
| `strip_violations.py` | Post-strip validation (ensures clean output) |
| `strip_url_allowlist.py` | URL preservation in footer area |

**Pipeline rounds**: The signature/footer stripping uses iterative rounds (`max_rounds: 12`) to handle nested signatures and multiple footer layers.

### 5. Spam Detection: `spam.py`

**File**: `server/training/zendesk/spam.py`

#### 5.1 Detection Logic

```mermaid
graph TD
    A[Check ticket] --> B{Subject == "SCRUBBED"?}
    B -->|Yes| C[Skip: SCRUBBED]
    B -->|No| D{Contains spam phrases?}
    D -->|Yes| E[Skip: spam]
    D -->|No| F{Last comment merged redirect?}
    F -->|Yes| G[Skip: merged_redirect]
    F -->|No| H[Process ticket]
    
    style C fill:#ffebee
    style E fill:#ffebee
    style G fill:#ffebee
```

**Spam phrases** (from `DEFAULT_SPAM_PHRASES`):
- Cryptocurrency spam: "eth coins", "bitcoin", "unclaimed coin"
- Medical spam: "acne"
- Wallet scams: "verify your wallet"

**Merged redirect detection**:
- Checks if last comment starts with "This request was closed and merged"
- These are duplicate tickets; real conversation is elsewhere

### 6. Token Limit Gating: `ticket_field_tokens.py`

**File**: `server/training/zendesk/ticket_field_tokens.py`

#### 6.1 Purpose

Prevents extremely long fields from consuming training resources:
- Uses `tiktoken` with `o200k_base` encoding (GPT-4o family)
- Default limit: 16,384 tokens per field
- Checks `ticket.description` and each `comments[i].body`

#### 6.2 Skip Reasons

| Reason | Meaning |
|--------|---------|
| `oversized_description` | `ticket.description` exceeds token limit |
| `oversized_comment_N` | Comment at index N exceeds token limit |

### 7. Author Validation: `authors_config.py`

**File**: `server/training/zendesk/authors_config.py`

#### 7.1 Purpose

Validates that agent comments come from known staff members. This ensures:
- Only authorized agents' responses are included in training data
- Customer comments don't need to be listed (only agent IDs required)
- Data quality for supervised fine-tuning

#### 7.2 Configuration

**File**: `config/zendesk_author_ids.yaml`

```yaml
schema_version: 1

authors:
  213099299: "Robert Bullen"
  4175: "Neil Clayton"
```

**Key points**:
- Maps Zendesk user IDs to display names
- Only agent/staff IDs need to be listed
- Customer/requester comments are not validated
- Edit this list when onboarding new agents

#### 7.3 Validation Logic

```mermaid
graph TD
    A[Check comment] --> B{Is author the requester?}
    B -->|Yes| C[Skip validation]
    B -->|No| D{Author in config?}
    D -->|Yes| E[Valid agent]
    D -->|No| F[Validation error]
    
    style F fill:#ffebee
```

The validation ensures that:
1. Every non-requester comment author appears in the config
2. Missing authors cause an error (not a skip)
3. This catches misconfigured exports or new agents

## Configuration Files

### Field Projection Config

**File**: `config/zendesk_export_fields.yaml`

Controls which fields are copied from raw JSON to NDJSON. Key design decisions:
- **`via_pick`**: Narrows `ticket.via` to essential paths (channel, source)
- **`required`**: Ensures critical fields exist (id, subject, created_at)
- **`tags`**: Always set to `[]` (global no-tags policy)

### Body Strip Config

**File**: `config/zendesk_body_strip.yaml`

Complex configuration with multiple sections. Key settings:
- **`drop_ticket_if_detected`**: Drop entire ticket if diagnostic noise found
- **`max_rounds`**: Limit iterations for signature/footer stripping
- **`violations`**: Post-strip validation rules

## Error Handling

### Abort Conditions (Exit Code 1)

1. **Input directory missing**
2. **Config file missing/invalid**
3. **JSON parse error** (malformed ticket file)
4. **Projection error** (missing required fields)
5. **File system errors** (write failures)

### Skip Conditions (Logged, Continue Processing)

1. **Spam**: Cryptocurrency/medical spam phrases
2. **SCRUBBED**: Privacy-redacted tickets
3. **merged_redirect**: Duplicate Zendesk tickets
4. **diagnostic_or_crash**: Crash dumps/SWB bundles
5. **oversized_***: Fields exceeding token limits

## Output Format

### NDJSON Structure

Each line is a JSON object with this shape:

```json
{
  "fetched_at": "2024-01-15T10:30:00Z",
  "source": "zendesk",
  "ticket": {
    "id": 12345,
    "url": "https://example.zendesk.com/agent/tickets/12345",
    "created_at": "2024-01-15T10:00:00Z",
    "subject": "Help with my purchase",
    "description": "I bought...",
    "via": {
      "channel": "email",
      "source": {
        "from": {
          "address": "user@example.com",
          "name": "John Doe"
        }
      }
    },
    "tags": []
  },
  "comments": [
    {
      "id": 67890,
      "author_id": 111,
      "body": "Thanks for reaching out...",
      "created_at": "2024-01-15T10:15:00Z",
      "public": true
    }
  ]
}
```

### Summary Statistics

After processing, prints to stderr:
```
to-ndjson: wrote 4521 record(s) to data/datasets/tickets.ndjson
to-ndjson: skipped filtered: 23
to-ndjson: skipped diagnostic_or_crash: 12
to-ndjson: skipped oversized: 5
to-ndjson: (spam=18, merged_redirect=5, diagnostic_or_crash=12, oversized_description=3, oversized_comment_0=2)
```

## CLI Usage

```bash
# Basic usage (uses default configs)
./2-zendesk-to-ndjson.zsh

# Custom paths
python -m training.zendesk to-ndjson \
  --data-dir data/raw_zendesk \
  --output data/datasets/tickets.ndjson \
  --fields-config config/zendesk_export_fields.yaml \
  --body-strip-config config/zendesk_body_strip.yaml

# Full mode (no projection/stripping)
python -m training.zendesk to-ndjson --full

# Verbose body stripping
python -m training.zendesk to-ndjson --body-strip-verbose

# Validate agent authors
python -m training.zendesk to-ndjson --validate-agent-authors

# Custom token limit
python -m training.zendesk to-ndjson --max-field-tokens 8192
```

## Testing

### Integration Tests

**File**: `training/tests/test_body_strip_tickets_ndjson.py`

Tests body stripping against committed test asset:
- Requires `training/tests/assets/tickets.ndjson` (≥3000 lines)
- Validates post-strip violations are empty
- Tests both description and comment stripping

Run with:
```bash
cd server/
pytest training/tests/test_body_strip_tickets_ndjson.py
```

### Unit Tests

Individual modules have unit tests:
- `test_body_strip.py` - Body stripping logic
- `test_spam.py` - Spam detection
- `test_fields_config.py` - Field projection

## Common Issues

### 1. Missing Config Files

**Error**: `to-ndjson: fields config not found: config/zendesk_export_fields.yaml`

**Solution**: Run from `server/` directory or use absolute paths.

### 2. Large Tickets Skipped

**Symptom**: Many `oversized_*` skips

**Solution**: Increase `--max-field-tokens` or investigate if tickets contain legitimate long content.

### 3. Diagnostic Tickets Dropped

**Symptom**: Tickets with crash reports are skipped

**Solution**: Set `diagnostics.drop_ticket_if_detected: false` in body strip config (not recommended for training data).

## Performance Considerations

1. **Sequential Processing**: Tickets processed one at a time (no parallelism)
2. **Memory Efficient**: Streams output, doesn't load all tickets into memory
3. **Token Counting**: Uses `tiktoken` which can be slow for very long texts
4. **Atomic Writes**: Uses temp file + replace for crash safety

## Configuration Dataclasses

The body strip configuration is loaded into frozen dataclasses for type safety:

```python
@dataclass(frozen=True)
class BodyStripConfig:
    schema_version: int
    enabled: bool
    diagnostics: DiagnosticsStripConfig
    noise: NoiseStripConfig
    boilerplate: BoilerplateStripConfig
    signature: SignatureStripConfig
    forwarded_strip: ForwardedStripConfig
    reply_header_strip: ReplyHeaderStripConfig
    pipeline: PipelineConfig
    violations: ViolationsConfig
```

**Key design decisions**:
- **Frozen dataclasses**: Immutable after loading, prevents accidental mutation
- **Schema versioning**: Allows breaking changes while maintaining backward compatibility
- **Nested configs**: Each stripping phase has its own config dataclass
- **Pattern compilation**: Regex patterns compiled at load time for performance

## Data Flow Diagram

```mermaid
graph TB
    subgraph "Stage 1 Output"
        A[data/raw_zendesk/12345.json]
        B[data/raw_zendesk/12346.json]
        C[data/raw_zendesk/...]
    end
    
    subgraph "Stage 2 Processing"
        D[Load Configs]
        E[Iterate Files]
        F[Parse JSON]
        G[Filter Spam]
        H[Project Fields]
        I[Strip Bodies]
        J[Check Tokens]
        K[Write NDJSON]
    end
    
    subgraph "Stage 2 Output"
        L[data/datasets/tickets.ndjson]
    end
    
    subgraph "Stage 3 Input"
        M[tickets.ndjson]
    end
    
    A --> F
    B --> F
    C --> F
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    
    style D fill:#e3f2fd
    style G fill:#ffebee
    style I fill:#e8f5e8
    style J fill:#fff3e0
```

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Throughput** | ~100-200 tickets/sec | Depends on body length and stripping complexity |
| **Memory** | O(1) per ticket | Streams output, doesn't accumulate |
| **Token counting** | ~10k tokens/sec | `tiktoken` encoding is CPU-bound |
| **Disk I/O** | Sequential reads | One file at a time |

**Optimization opportunities**:
1. **Parallel processing**: Could process multiple tickets concurrently
2. **Caching**: Token counts could be cached for repeated runs
3. **Early exit**: Skip token counting for obviously short texts

## Debugging Tips

### 1. Verbose Body Stripping

```bash
python -m training.zendesk to-ndjson --body-strip-verbose
```

Outputs to stderr:
```
to-ndjson: strip ticket 12345 ticket.description diagnostic (crash_subject)
to-ndjson: strip ticket 12345 comments[0].body signature (delimiter)
```

### 2. Full Mode (No Stripping)

```bash
python -m training.zendesk to-ndjson --full
```

Bypasses all projection and stripping - useful for debugging raw data.

### 3. Check Skip Reasons

The summary statistics show exactly why tickets were skipped:
```
to-ndjson: (spam=18, merged_redirect=5, diagnostic_or_crash=12, oversized_description=3)
```

### 4. Validate Single Ticket

```python
import json
from training.zendesk.to_ndjson import _project_record_for_ndjson
from training.zendesk.fields_config import load_fields_config

cfg = load_fields_config("config/zendesk_export_fields.yaml")
with open("data/raw_zendesk/12345.json") as f:
    record = json.load(f)
    
projected = _project_record_for_ndjson(Path("12345.json"), record, cfg)
print(json.dumps(projected, indent=2))
```

## Related Documentation

- [Stage 1: Zendesk Pull](../docs/features/zendesk.md#stage-1-pull)
- [Stage 3: Answer Selection](../docs/features/zendesk.md#stage-3-answer-selection)
- [Data Format Reference](../docs/training/DATA_FORMAT.md)
- [Body Strip Configuration](../config/zendesk_body_strip.yaml)
- [Field Projection Configuration](../config/zendesk_export_fields.yaml)
- [Author IDs Configuration](../config/zendesk_author_ids.yaml)