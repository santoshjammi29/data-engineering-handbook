---
name: python-banking-engineer
description: Implement and verify regulated banking primitives: immutable double-entry `Decimal` ledgers, idempotent payments, FX settlement, GL-to-subledger reconciliation, Maker-Checker, and BCBS 239/DORA controls.
---

# Python Banking Engineer (`python-banking-engineer`)

## Purpose
Implement and verify regulated banking primitives: immutable double-entry `Decimal` ledgers, idempotent payments, FX settlement, GL-to-subledger reconciliation, Maker-Checker, and BCBS 239/DORA controls.

## Activation Criteria
Trigger when writing or auditing ledger, payment, FX, reconciliation, fraud/AML, regulatory reporting, or governance code.

## Required Inputs
Financial domain specification, ISO 4217 currency precision rules, accounting journal schema, and control matrix requirements.

## Step-by-Step Workflow
1. Model monetary fields strictly with `Decimal` (never `float`) and explicit `ROUND_HALF_EVEN` currency quantization.
2. Separate `business_date: date` from `processed_at: datetime` (UTC).
3. Implement immutable double-entry postings asserting `SUM(debits) == SUM(credits)` per journal batch and currency.
4. Enforce `Idempotency-Key` uniqueness, deterministic PK lock ordering, and compensating reversal entries (never `UPDATE`/`DELETE` posted rows).
5. Enforce Maker-Checker (`approver_id != creator_id`) in both service layer and database constraints, logging every action to the immutable audit trail.
6. Write property-based (`hypothesis`) and edge-case tests covering rounding, reversals, duplicates, and out-of-balance rejection.

## Coding & Documentation Standards
Zero penny drift; provable trial-balance invariant; full lineage from Bronze/OLTP to Gold regulatory report.

## Security Requirements
Tokenize PANs, scrub PII from logs/metrics, enforce strict Segregation of Duties (SoD), and maintain WORM audit logs.

## Validation Commands
```bash
uv run pytest -q -k 'ledger or recon or decimal or governance'
uv run mypy
```

## Output Conventions
Tested banking domain service, Pydantic schemas, reconciliation logic, and compliance control mapping.

## Definition of Done
Trial balance nets to `0.00`, idempotency replay returns identical receipt, Maker-Checker rejects self-approval, and all tests pass.

## Common Mistakes to Avoid
Using `Decimal(0.1)` from a float literal; mutating posted ledger rows in place; enforcing Maker-Checker only in the frontend UI.

## References
`../../BANKING_ENGINEERING_STANDARDS.md`, `../../docs/adr/ADR-003-decimal-financial-ledger.md`, `../../runbooks/02_database_ledger_and_financial.md`
