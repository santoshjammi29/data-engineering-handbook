# Module 00.04 — Control Flow & Loops

> **Navigation:** [← Module 03](../03_operators_io_and_fstrings/README.md) · [Level 00 Home](../README.md) · [Next: Debugging, VS Code & Git →](../05_debugging_vscode_and_git/README.md)

## Mental Model

Control flow turns static expressions into decision engines and batch processors. In banking data pipelines, `if`/`elif`/`else` implements tiered risk routing, `for` loops iterate deterministically over ledger entries, `while` loops drive bounded retry/backoff or amortization schedules, and `break`/`continue`/`for...else` handle early-exit fraud halts and missing-record checks.

```mermaid
flowchart TD
    A["Next Transaction"] -->|"status == CANCELLED"| B["continue (Skip Entry)"]
    A -->|"amount exceeds halt threshold"| C["break (Halt Batch)"]
    A -->|"Valid Entry"| D["Classify Tier (if/elif/else)"]
    D -->|"Update Control Total"| A
```

## Progressive Concepts

1. **Tiered `if`/`elif`/`else` Routing**: Mapping transaction amounts and channels to approval tiers.
2. **`for` Loop Aggregation**: Computing exact `Decimal` control totals across a ledger batch.
3. **`continue` for Filtering**: Skipping voided or reversed entries without deeply nested conditionals.
4. **`break` & `for...else` Circuit Breaker**: Halting a batch on a critical anomaly and confirming clean completion via `else`.
5. **Bounded `while` Loops**: Modeling a loan principal payoff schedule with an explicit safety cap to prevent infinite loops.
6. **`pass` & Structural `match`/`case` (Python 3.10+)**: Clean placeholders and pattern matching on payment event payloads.

## Run Locally

```bash
uv run python curriculum/00_absolute_beginner/04_control_flow_and_loops/control_flow_and_loops.py
```
