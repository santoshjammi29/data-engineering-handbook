# Module 00.03 — Operators, I/O & f-Strings

> **Navigation:** [← Module 02](../02_variables_types_and_precision/README.md) · [Level 00 Home](../README.md) · [Next: Control Flow & Loops →](../04_control_flow_and_loops/README.md)

## Mental Model

Operators let you express business rules cleanly: arithmetic operators compute fees and installments, chained comparisons enforce risk thresholds (`0 <= score <= 100`), logical operators short-circuit expensive checks, membership operators (`in` / `not in`) validate currency allowlists, and f-strings format audit-ready financial statements with aligned columns and exact decimal precision.

```mermaid
flowchart TB
    A["Raw Transaction Fields"] -->|"Arithmetic & Decimal Ops"| B["Fee & Net Settlement"]
    B -->|"Comparison & Logical Ops"| C["Policy Gate (Pass or<br/>Review)"]
    C -->|"f-String Formatting"| D["Aligned Audit Statement"]
```

## Progressive Concepts

1. **Arithmetic & Floor/Modulo Operators**: Using `//` and `%` for batch chunking and exact `Decimal` division for fee calculations.
2. **Chained Comparisons**: Expressing range bounds cleanly (`Decimal("0.00") < amount <= daily_limit`).
3. **Short-Circuit Logical Operators (`and`, `or`, `not`)**: Avoiding unnecessary evaluations when an early condition fails.
4. **Membership & Identity Operators**: `in` against `frozenset` allowlists vs `is` for `None` checks.
5. **f-String Format Specifiers**: Right-aligned currency columns (`:>12,.2f`), zero-padded sequence numbers (`:06d`), and debug expressions (`f"{var=}"`).
6. **Buffered I/O (`io.StringIO`)**: Writing testable, deterministic I/O pipelines without blocking on interactive `input()`.

## Run Locally

```bash
uv run python curriculum/00_absolute_beginner/03_operators_io_and_fstrings/operators_io_and_fstrings.py
```
