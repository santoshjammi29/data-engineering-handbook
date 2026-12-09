# Project 17: DataOps Release Management

## Business Requirements
Enforce automated release gates validating Semantic Versioning, change ticket evidence, CI pass status, and Maker-Checker approval.

## Architecture

```mermaid
flowchart LR
    RC["Release Candidate"] --> GATE["SemVer + Ticket + CI +<br/>Maker-Checker Gate"]
    GATE -->|"All Pass"| PROD["Approved for Prod"]
    GATE -->|"Any Fail"| BLOCK["Blocked + Reasons"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/17_dataops_release_management/dataops_release_management.py
```

## Security Controls
- Enforces `maker_id != approver_id`, strict SemVer (`vX.Y.Z`), and change-ticket (`CHG-xxxx`) regex checks.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Evaluates release metadata in memory; integrate with GitHub Actions environment protection rules in CI.

## Troubleshooting
- Inspect `blocking_reasons` when `approved_for_prod` is `False`.

## Extension Exercises
- Attach SHA-256 artifact digests and Cosign provenance verification to `ReleaseCandidate`.

## Interview Defense Questions
1. Why do regulated financial institutions require linked change tickets and dual approval for production releases?
2. How do you automate DataOps release gates in GitHub Actions without slowing down engineering velocity?
