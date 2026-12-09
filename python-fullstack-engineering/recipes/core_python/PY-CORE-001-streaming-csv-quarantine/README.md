# PY-CORE-001: Streaming CSV Ingestion with Dead-Letter Quarantine

## Problem
Large flat-file banking feeds cannot be loaded fully into memory, and a single malformed row must never silently corrupt the batch or abort ingestion without dead-letter capture.

## Files
- `streaming_csv_quarantine_example.py` — Generator-based streaming CSV parser separating valid `Decimal` rows from quarantined dead-letter records.
- `test_streaming_csv_quarantine_example.py` — Unit tests verifying valid row counts, quarantine reasons, and zero-exception processing.
- `streaming_csv_quarantine_exercise.py` — Hands-on prompt to enforce a max quarantine ratio circuit breaker.
- `streaming_csv_quarantine_solution.py` — Reference solution implementing quarantine ratio threshold enforcement.
- `sample_data.json` — Synthetic CSV lines including malformed decimals and invalid currencies.
