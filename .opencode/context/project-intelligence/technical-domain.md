<!-- Context: project-intelligence/technical | Priority: critical | Version: 2.1 | Updated: 2026-04-07 -->

# Technical Domain

> Document the technical foundation, architecture, and key decisions for the support trainer.

## Quick Reference

- **Purpose**: Understand how the project works technically
- **Update When**: New features, refactoring, tech stack changes
- **Audience**: Developers, DevOps, technical stakeholders

## Primary Stack

| Layer | Technology | Version | Rationale |
|-------|-----------|---------|-----------|
| Language | Python 3.12+ | 3.12 | Modern Python with type hints and async support |
| Framework | FastAPI | Latest | Async web framework for API endpoints |
| LLM Training | Unsloth | 2025.12.0+ | Optimized LLM fine-tuning library |
| Data Processing | Pandas, Datasets | Latest | Efficient data manipulation and dataset handling |
| Testing | unittest, pytest | Latest | Comprehensive test coverage |
| Infrastructure | NVIDIA CUDA | Required | GPU acceleration for LLM training |

## Architecture Pattern

```
Type: Pipeline-based with modular components
Pattern: Data ingestion → processing → export → training/evaluation
Diagram: See docs/architecture.md (if exists)
```

### Why This Architecture?

The project follows a pipeline architecture where data flows through stages:
1. **Ingest**: Raw ticket data from Zendesk and other sources
2. **Process**: Normalization, PII removal, quality filtering
3. **Select Answers**: LLM-assisted selection of best responses
4. **Export**: Convert to SFT format (ChatML JSONL)
5. **Train/Eval**: Fine-tune LLMs with the prepared data and try to evaluate generated vs human provided answers

This architecture enables:
- Clear separation of concerns
- Reusable components across different datasets
- Easy experimentation with different processing pipelines
- Scalable training on GPU clusters

## Project Structure

```
training/
├── __init__.py
├── ingest/              # Data ingestion and normalization
├── data/               # Data processing and export tools
├── eval/               # Evaluation metrics and reporting
├── zendesk/            # Zendesk-specific integrations
├── tests/              # Unit and integration tests
└── prompts/            # LLM prompt templates

server/
├── requirements.txt    # Python dependencies
├── *.zsh                # Pipeline orchestration scripts
└── config/             # Configuration files

data/
├── datasets/           # Processed datasets for experiments
└── experiments/        # Training run outputs
```

**Key Directories**:
- `training/` - Core Python package with all data processing logic
- `server/` - Shell scripts and configuration for pipeline orchestration
- `data/datasets/` - Processed datasets ready for training
- `data/experiments/` - Outputs from training runs

## Key Technical Decisions

| Decision | Rationale | Impact |
|----------|-----------|--------|
| Python 3.12+ | Modern features, async support | Enables efficient I/O-bound operations |
| Unsloth for training | Optimized LLM fine-tuning | Faster training on limited GPU resources |
| Modular pipeline stages | Separation of concerns | Easy to modify individual components |
| YAML configuration | Declarative config | Clear separation between code and parameters |
| PII detection with Presidio | Compliance requirements | Automatic redaction of sensitive data |

See `decisions-log.md` for full decision history with alternatives.

## Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Files | snake_case | data_processor.py |
| Modules | lowercase with underscores | training.data |
| Classes | PascalCase | DataProcessor |
| Functions | snake_case | process_data |
| Variables | snake_case | user_data |
| Constants | UPPER_SNAKE_CASE | MAX_TOKENS |

## Integration Points

| System | Purpose | Protocol | Direction |
|--------|---------|----------|-----------|
| Zendesk API | Ticket data ingestion | REST API | Inbound |
| OpenAI/Anthropic APIs | LLM inference for answer selection | HTTP API | Outbound |
| Hugging Face Hub | Model hosting and sharing | HTTP API | Bidirectional |
| Local filesystem | Dataset storage | File I/O | Internal |

## Technical Constraints

| Constraint | Origin | Impact |
|------------|--------|--------|
| NVIDIA CUDA | Unsloth requirements | Training only works on GPU-enabled systems |
| PII compliance | Legal requirements | Must redact sensitive information from tickets |
| Token limits | LLM context windows | Data must be filtered to fit within model limits |
| Memory constraints | Large datasets | Need efficient streaming and chunking |

## Development Environment

```
Setup: python -m venv .venv && source .venv/bin/activate && pip install -r server/requirements.txt
Requirements: Python 3.12+, NVIDIA CUDA (for training), Git
Local Dev: cd server && python -m training.data --help
Testing: pytest training/tests/ || cd server && pytest training/tests/
```

## Deployment

```
Environment: Production/Staging/Development
Platform: Self-hosted or cloud GPU instances
CI/CD: GitHub Actions for testing, manual deployment for training runs
Monitoring: Logging via stdout/stderr, basic metrics collection
```

## Onboarding Checklist

- [ ] Know the primary tech stack (Python, FastAPI, Unsloth)
- [ ] Understand the pipeline architecture and stages
- [ ] Know the key project directories and their purpose
- [ ] Understand major technical decisions and rationale
- [ ] Know integration points (Zendesk API, LLM APIs)
- [ ] Be able to set up local development environment with venv
- [ ] Know how to run tests (`pytest training/tests/`)
- [ ] Understand the data flow from raw tickets to SFT format

## 📂 Codebase References

**Implementation**: `server/training/` - Core Python package with data processing logic
**Config**: `server/requirements.txt` - Python dependencies
**Scripts**: `server/*.zsh` - Pipeline orchestration scripts
**Data**: `data/datasets/`, `data/experiments/` - Dataset storage and training outputs
**Tests**: `server/training/tests/` - Unit and integration tests

## Related Files

- `business-domain.md` - Why this technical foundation exists
- `business-tech-bridge.md` - How business needs map to technical solutions
- `decisions-log.md` - Full decision history with context