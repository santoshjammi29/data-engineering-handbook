# Project 01: Banking Transaction Calculator

## Business Requirements
Compute exact settlement fees (basis points) and FX conversions without binary floating-point drift.

## Architecture

```mermaid
flowchart TB
    IN["Transaction Input<br/>(Decimal)"] -->|"Basis Points"| FEE["Fee Engine<br/>(ROUND_HALF_EVEN)"] --> FX["FX Converter"] --> OUT["Settlement Breakdown"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/01_transaction_calculator/transaction_calculator.py
```

## Security Controls
- Strict `decimal.Decimal` arithmetic with `ROUND_HALF_EVEN`, positive amount guards, and bounded basis-point validation.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Single-currency fee schedule; does not pull live market FX feeds.

## Troubleshooting
- Ensure amounts are passed as strings (`Decimal('1250.55')`), never floats (`Decimal(1250.55)`).

## Extension Exercises
- Add tiered volume-based fee schedules and multi-hop triangulation FX (GBP -> EUR -> USD).

## Interview Defense Questions
1. Why is binary `float` unacceptable for banking ledgers and FX settlements?
2. How does `ROUND_HALF_EVEN` reduce systematic bias compared to `ROUND_HALF_UP`?
