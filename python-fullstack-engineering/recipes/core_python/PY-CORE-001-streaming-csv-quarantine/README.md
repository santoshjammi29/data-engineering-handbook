# PY-CORE-001: Streaming CSV Ingestion with Dead-Letter Quarantine

## Problem
Large flat-file banking feeds cannot be loaded fully into memory, and a single malformed row must never silently corrupt the batch or abort ingestion without dead-letter capture.

## Files
- `example.py` — Generator-based streaming CSV parser separating valid `Decimal` rows from quarantined dead-letter records.
- `test_example.py` — Unit tests verifying valid row counts, quarantine reasons, and zero-exception processing.
- `exercise.py` — Hands-on prompt to enforce a max quarantine ratio circuit breaker.
- `solution.py` — Reference solution implementing quarantine ratio threshold enforcement.
- `sample_data.json` — Synthetic CSV lines including malformed decimals and invalid currencies.
