# Project 03: Resilient API Ingestion Framework

## Business Requirements
Fetch upstream FX rates reliably with bounded retries and strict Pydantic v2 response contract validation.

## Architecture

```mermaid
flowchart LR
    CALLER["Ingestion Runner"] -->|"Attempt 1..N"| RETRY["Retry Controller"] --> API["Upstream FX API"] --> SCHEMA["Pydantic v2 Contract"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/03_api_ingestion_framework/api_ingestion_framework.py
```

## Security Controls
- Strict regex ISO currency validation, positive `Decimal` rate enforcement, and UTC-aware `fetched_at` timestamps.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Uses a deterministic in-process mock endpoint rather than live HTTP calls for zero-network reproducibility.

## Troubleshooting
- Increase `max_attempts` if testing multi-failure transient chains.

## Extension Exercises
- Add exponential backoff with jitter (`tenacity`) and a circuit breaker state machine.

## Interview Defense Questions
1. Which HTTP status codes are safe to retry vs non-retryable?
2. Why must API ingestion validate payloads with Pydantic before persisting to Bronze?
