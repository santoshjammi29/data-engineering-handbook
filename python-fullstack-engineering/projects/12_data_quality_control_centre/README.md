# Project 12: Data Quality Control Centre

## Business Requirements
Evaluate severity-graded banking DQ rules (positive amount, ISO currency, idempotency key) and quarantine failing records.

## Architecture

```mermaid
flowchart TB
    IN["Incoming Batch"] --> RULES["DQ Rule Engine"]
    RULES -->|"Pass"| VALID["Valid Records"]
    RULES -->|"Fail"| QUAR["Quarantine + Reason<br/>Codes"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/12_data_quality_control_centre/data_quality_control_centre.py
```

## Security Controls
- Zero silent coercion of negative amounts or unknown currencies; explicit rule IDs attached to every failure.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Evaluates an in-memory batch; extend to read Parquet/Delta tables for large volumes.

## Troubleshooting
- Check `dq_reasons` on quarantined rows to diagnose upstream contract violations.

## Extension Exercises
- Add SLA threshold alerting when `pass_rate_pct` drops below `99.5%`.

## Interview Defense Questions
1. When should a data quality failure quarantine individual rows vs halt the entire pipeline?
2. How do you prevent quarantined records from being forgotten permanently?
