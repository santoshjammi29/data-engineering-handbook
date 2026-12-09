# PY-SEC-001: RBAC + Maker-Checker Four-Eyes Authorization Engine

## Problem
High-value wire transfers and ledger adjustments in regulated banks require both Role-Based Access Control (RBAC) and strict four-eyes separation of duties (`maker_id != checker_id`) with tamper-evident audit trails.

## Files
- `rbac_maker_checker_example.py` — RBAC + Maker-Checker authorization engine with SHA-256 hash-chained audit events.
- `test_rbac_maker_checker_example.py` — Security negative tests verifying self-approval denial, unauthorized role denial, and valid approval.
- `rbac_maker_checker_exercise.py` — Hands-on prompt to enforce dual-checker approval for amounts >= 100,000.
- `rbac_maker_checker_solution.py` — Reference solution implementing dual-checker approval rules.
- `sample_data.json` — Synthetic actors and wire approval proposals.
