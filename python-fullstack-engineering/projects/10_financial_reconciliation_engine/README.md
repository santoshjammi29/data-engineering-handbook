# Project 10: Financial Reconciliation Engine

## Business Requirements
Compare Decimal source and target batch control totals, compute exact variance, and flag breaks exceeding tolerance.

## Architecture

```mermaid
flowchart LR
    SRC["Source Batch (Decimal)"] --> RECON["Control Total Engine"]
    TGT["Target Batch (Decimal)"] --> RECON
    RECON -->|"Within Tolerance"| MATCH["MATCHED"]
    RECON -->|"Exceeds Tolerance"| BRK["BREAK_DETECTED"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/10_financial_reconciliation_engine/financial_reconciliation_engine.py
```

## Security Controls
- Zero binary float arithmetic (`0.10 + 0.20 == 0.30` matches cleanly) and explicit tolerance bounds.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Evaluates batch-level control totals; item-level matching can be layered on top.

## Troubleshooting
- Verify `tolerance` is non-negative and quantized to 2 decimal places.

## Extension Exercises
- Add item-level left/right anti-join break attribution by `transaction_id`.

## Interview Defense Questions
1. Why do banks run daily control-total reconciliations between core systems and data warehouses?
2. How should automated pipelines respond when a reconciliation break is detected?
