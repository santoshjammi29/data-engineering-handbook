# Project 05: Data Profiling Application

## Business Requirements
Compute automated column completeness, null/empty counts, and distinct cardinality across banking datasets.

## Architecture

```mermaid
flowchart LR
    CSV["Synthetic Banking CSV"] --> PROF["Column Profiler"] --> METRICS["Completeness +<br/>Cardinality Report"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/05_data_profiling_application/data_profiling_application.py
```

## Security Controls
- Read-only inspection with zero raw record echoing in summary output to avoid PII exposure.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Computes structural metrics only; does not calculate percentile histograms.

## Troubleshooting
- Empty CSV files return `100.0%` completeness with `total_rows=0`.

## Extension Exercises
- Add numeric min/max/p99 outlier detection and export profiles as JSON contracts.

## Interview Defense Questions
1. How does automated profiling catch upstream schema drift before downstream models break?
2. What is the difference between data profiling and data quality assertions?
