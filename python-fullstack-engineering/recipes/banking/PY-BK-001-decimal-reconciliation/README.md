# PY-BK-001: Exact Decimal Ledger Reconciliation Engine

## Problem
Daily Nostro/Vostro and sub-ledger-to-GL reconciliations must detect missing entries, extra entries, and penny-level amount breaks with zero floating-point drift.

## Files
- `decimal_reconciliation_example.py` — Exact `Decimal` control-total & key-level reconciliation engine.
- `test_decimal_reconciliation_example.py` — Unit tests validating matched, missing, extra, and amount-break detection.
- `decimal_reconciliation_exercise.py` — Hands-on exercise to add tolerance-band auto-clearing for minor FX rounding differences.
- `decimal_reconciliation_solution.py` — Reference solution implementing tolerance-aware reconciliation.
- `sample_data.json` — Synthetic ledger vs. settlement statement entries.
