# Module 01.01 — Collections, Mutability, Slicing & Comprehensions

> **Navigation:** [Level 01 Home](../README.md) · [Next: Functions, Scope & Functional →](../02_functions_scope_and_functional/README.md)

## Mental Model

Choosing the right built-in collection directly controls both **correctness** and **Big-O performance**:
- `list`: ordered, mutable sequence (batch buffers, time-ordered ledger entries).
- `tuple`: ordered, immutable record (fixed coordinate or composite dict key like `(account_id, currency)`).
- `set` / `frozenset`: unordered unique items with `O(1)` membership and set algebra (reconciliation diffs).
- `dict`: insertion-ordered key-value map with `O(1)` lookup (account balances, lookup tables).

```mermaid
flowchart TD
    A["Need a Collection?"] -->|"Key to Value Lookup"| B["dict (O(1) lookup)"]
    A -->|"Unique Elements / Diffs"| C["set or frozenset"]
    A -->|"Ordered Sequence"| D{"Needs Mutation?"}
    D -->|"Yes"| E["list"]
    D -->|"No (Hashable Record)"| F["tuple"]
```

## Progressive Concepts

1. **Lists & Slicing**: Extracting trailing windows (`[-3:]`) and reversing order without mutating the source list.
2. **Tuples as Composite Keys**: Using immutable `(account_id, currency)` tuples as dictionary keys for multi-currency balances.
3. **Set Algebra for Reconciliation**: Finding missing, extra, and matched transaction IDs between two clearing systems.
4. **Shallow vs Deep Copying**: Preventing aliased nested dictionaries from corrupting original ledger snapshots.
5. **Nested Collections & Aggregation**: Grouping synthetic transactions by account and currency cleanly.
6. **List, Dict & Set Comprehensions**: Concise, readable, single-pass transformations and filtering.

## Run Locally

```bash
uv run python curriculum/01_python_foundations/01_collections_and_mutability/collections_and_mutability.py
```
