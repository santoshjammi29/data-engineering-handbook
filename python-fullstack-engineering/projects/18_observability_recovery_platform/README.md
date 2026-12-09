# Project 18: Observability & Recovery Platform

## Business Requirements
Calculate availability SLIs, track remaining SLO error budgets with Decimal precision, and raise SEV-1 alerts on exhaustion.

## Architecture

```mermaid
flowchart TB
    TEL["Request Telemetry"] --> SLI["Availability SLI<br/>Calculator"] --> BUD["Error Budget Evaluator"] --> ALERT["OK / SEV-1 Alert"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/18_observability_recovery_platform/observability_recovery_platform.py
```

## Security Controls
- Zero floating-point rounding drift in SLA/SLO percentages; guards against division by zero.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Single-window availability calculation; does not model multi-window burn-rate alerts yet.

## Troubleshooting
- Ensure `total_requests` is strictly positive.

## Extension Exercises
- Implement Google SRE multi-window, multi-burn-rate alerting (e.g., 1h + 6h burn rates).

## Interview Defense Questions
1. How do SLIs, SLOs, and error budgets balance reliability against feature velocity?
2. Why are correlation IDs essential when tracing a failed banking transaction across microservices and pipelines?
