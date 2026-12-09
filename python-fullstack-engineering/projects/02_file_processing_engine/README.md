# Project 02: Deterministic File Processing Engine

## Business Requirements
Ingest batch banking CSV files deterministically while routing malformed amounts or invalid currencies to a dead-letter quarantine.

## Architecture

```mermaid
flowchart TB
    CSV["Synthetic CSV Feed"] -->|"Stream Reader"| VAL["Decimal + ISO Validator"]
    VAL -->|"Valid"| TOT["Control Total<br/>Accumulator"]
    VAL -->|"Invalid"| DLQ["Dead-Letter Quarantine"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/02_file_processing_engine/file_processing_engine.py
```

## Security Controls
- Explicit `InvalidOperation` handling, ISO-4217 currency allowlist, and mandatory `idempotency_key` checks.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Counts quarantined rows in memory rather than writing a separate Parquet dead-letter sink.

## Troubleshooting
- If `transactions.csv` is missing, verify you are running from `python-fullstack-engineering/`.

## Extension Exercises
- Persist quarantined rows with rejection reason codes to `quarantine.jsonl`.

## Interview Defense Questions
1. Why should batch ingestion quarantine bad rows instead of failing the entire file silently?
2. How do control totals help detect truncation during file transfers?
