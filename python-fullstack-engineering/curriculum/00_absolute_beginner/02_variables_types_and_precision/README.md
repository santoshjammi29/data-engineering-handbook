# Module 00.02 — Variables, Built-in Types & Financial Precision

> **Navigation:** [← Module 01](../01_python_runtime_and_repl/README.md) · [Level 00 Home](../README.md) · [Next: Operators, I/O & f-Strings →](../03_operators_io_and_fstrings/README.md)

## Mental Model

In Python, a **variable is a name bound to an object in memory**, not a fixed-size box of bytes. Every object carries a type (`int`, `float`, `str`, `bool`, `NoneType`, `Decimal`). In financial engineering, the single most important type decision is choosing **`Decimal` (base-10) over `float` (IEEE-754 binary)** for money, interest rates, and reconciliation totals.

```mermaid
flowchart TD
    A["Raw Input ('19.99')"] -->|"float('19.99')"| B["IEEE-754 Binary Float"]
    A -->|"Decimal('19.99')"| C["Exact Base-10 Decimal"]
    B -->|"Repeated Additions"| D["Precision Drift<br/>(0.30000000000000004)"]
    C -->|"ROUND_HALF_EVEN"| E["Exact Ledger Cent Accuracy"]
```

## Progressive Concepts

1. **Object References & `type()` / `isinstance()`**: Inspecting runtime types and understanding why `bool` is a subclass of `int`.
2. **Arbitrary-Precision `int` & Minor Units**: Storing monetary amounts in integer cents/pence when high-speed integer math is needed.
3. **Binary `float` Pitfalls**: Why `0.1 + 0.2 != 0.3` and how it breaks double-entry ledger reconciliation.
4. **Exact `Decimal` + `ROUND_HALF_EVEN`**: Banker's rounding eliminates upward rounding bias across millions of daily transactions.
5. **Strings (`str`) & Immutability**: Normalizing account identifiers, currency codes, and SWIFT/BIC strings without mutating originals.
6. **`None` Sentinel & Identity Checks**: Always compare against `None` using `is None` / `is not None`.

## Run Locally

```bash
uv run python curriculum/00_absolute_beginner/02_variables_types_and_precision/variables_types_and_precision.py
```
