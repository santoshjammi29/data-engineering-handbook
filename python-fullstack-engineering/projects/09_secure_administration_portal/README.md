# Project 09: Secure Administration Portal

## Business Requirements
Enforce Four-Eyes Maker-Checker approvals and record every decision in a tamper-evident SHA-256 hash-chained audit trail.

## Architecture

```mermaid
flowchart TB
    REQ["Approval Request"] --> MC{"maker_id != checker_id"}
    MC -->|"No"| BLK["Block + Audit Violation"]
    MC -->|"Yes"| OK["Approve + Append SHA-256<br/>Chain"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/09_secure_administration_portal/secure_administration_portal.py
```

## Security Controls
- Case-insensitive self-approval blocking and cryptographic hash chaining from a fixed genesis hash.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Stores audit chain in memory; flagship platform persists it in SQLAlchemy.

## Troubleshooting
- If `verify_chain()` returns `False`, inspect which entry hash diverged from `prev_hash`.

## Extension Exercises
- Export audit checkpoints periodically to immutable WORM object storage.

## Interview Defense Questions
1. Why is Maker-Checker separation of duties required for privileged banking operations?
2. How does SHA-256 hash chaining detect post-hoc tampering in an audit table?
