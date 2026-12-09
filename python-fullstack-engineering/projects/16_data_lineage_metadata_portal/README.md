# Project 16: Data Lineage & Metadata Portal

## Business Requirements
Represent Source-to-Gold dataset dependencies as a directed graph and compute downstream blast radius via BFS traversal.

## Architecture

```mermaid
flowchart LR
    SRC["src.core_transactions"] --> B["bronze.transactions"] --> S["silver.transactions_validated"] --> G["gold.daily_ledger"] --> R["gold.regulatory_reconciliation"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/16_data_lineage_metadata_portal/data_lineage_metadata_portal.py
```

## Security Controls
- Cycle-safe BFS traversal (`seen` set) prevents infinite loops on malformed lineage graphs.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Static dataset-level lineage; column-level lineage can be added via SQL AST parsing.

## Troubleshooting
- Verify `start_node` exists in `LINEAGE_EDGES` to obtain non-empty downstream impact.

## Extension Exercises
- Add reverse upstream root-cause traversal and column-level lineage edges.

## Interview Defense Questions
1. How does automated lineage accelerate incident triage during a regulatory reporting break?
2. What is the difference between table-level and column-level lineage?
