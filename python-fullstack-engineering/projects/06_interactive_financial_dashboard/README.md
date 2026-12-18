# Project 06: Interactive Financial Dashboard

## Business Requirements
Aggregate multi-currency gross credits, debits, and net cash flows with exact Decimal precision for executive dashboards.

## Architecture

```mermaid
flowchart LR
    TX["Transactions CSV"] -->|"Filter Valid ISO"| AGG["Multi-Currency Decimal<br/>Aggregator"] --> KPI["Executive KPI Payload"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/06_interactive_financial_dashboard/interactive_financial_dashboard.py
```

## Security Controls
- Strict `Decimal` accumulation per currency; never sums mixed currencies without an explicit FX conversion step.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Outputs structured JSON KPI payload ready for Streamlit/Plotly rendering.

## Troubleshooting
- Rows with corrupt amounts are skipped safely rather than crashing KPI computation.

## Extension Exercises
- Bind `compute_currency_kpis` to a Streamlit dashboard with Plotly bar charts.

## Interview Defense Questions
1. Why is summing GBP, EUR, and USD amounts into a single number a critical financial bug?
2. How do you reconcile dashboard KPIs back to the underlying Gold table?
