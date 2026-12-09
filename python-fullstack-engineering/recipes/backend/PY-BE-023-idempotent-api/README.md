# PY-BE-023: Idempotent Payment API with Payload Hash Verification

## Problem
Network retries and webhook redeliveries can send the same payment creation request multiple times. Without durable idempotency key tracking and payload hash verification, a retry can double-debit a customer or silently accept a mutated payload under an existing key.

## Files
- `example.py` — Production-grade `IdempotentPaymentService` with SHA-256 payload digest checks and `Decimal` amounts.
- `test_example.py` — Unit tests verifying initial creation, safe replay, and conflict rejection (`409`-equivalent).
- `exercise.py` — Hands-on prompt to add TTL expiration to idempotency keys.
- `solution.py` — Reference solution implementing TTL-aware idempotency key eviction.
- `sample_data.json` — Synthetic payment requests including duplicates and payload conflicts.
