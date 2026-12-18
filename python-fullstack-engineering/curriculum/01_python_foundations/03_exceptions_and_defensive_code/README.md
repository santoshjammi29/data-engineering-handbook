# Module 01.03 — Exceptions & Defensive Code

> **Navigation:** [← Module 02](../02_functions_scope_and_functional/README.md) · [Level 01 Home](../README.md) · [Next: Files, CSV, JSON, XML & Pathlib →](../04_files_csv_json_xml_pathlib/README.md)

## Mental Model

In banking and data pipelines, silent failures are far worse than loud crashes. Good defensive code validates inputs at system boundaries, catches only specific exception types it can recover from, preserves root causes with `raise DomainError(...) from exc`, and guarantees resource cleanup in `finally` blocks.

```mermaid
flowchart TD
    A["try: Parse & Validate Payment"] -->|"InvalidOperation or ValueError"| B["except: Route to Dead-Letter Queue"]
    A -->|"Success"| C["else: Post to Ledger"]
    B --> D["finally: Emit Audit<br/>Metric & Release Lock"]
    C --> D
```

## Progressive Concepts

1. **Full `try` / `except` / `else` / `finally` Lifecycle**: Keeping the `try` block minimal so `else` only runs when parsing succeeded.
2. **Exception Chaining (`raise ... from exc`)**: Wrapping low-level `InvalidOperation` into domain-specific `ValueError` without losing the original traceback.
3. **Boundary Input Validation**: Rejecting negative amounts, unknown currencies, and malformed account IDs before state mutation.
4. **EAFP vs LBYL**: Knowing when to ask forgiveness (`try`/`except KeyError`) vs look before you leap (`if key in mapping`).
5. **Quarantine / Dead-Letter Pattern**: Collecting bad records with structured error reasons while allowing valid rows in a batch to complete.
6. **Exception Groups (`ExceptionGroup`, Python 3.11+)**: Aggregating multiple independent validation errors from a single payload.

## Run Locally

```bash
uv run python curriculum/01_python_foundations/03_exceptions_and_defensive_code/exceptions_and_defensive_code.py
```
