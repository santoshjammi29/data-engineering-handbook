# Module 01.02 — Functions, Scope & Functional Tools

> **Navigation:** [← Module 01](../01_collections_and_mutability/README.md) · [Level 01 Home](../README.md) · [Next: Exceptions & Defensive Code →](../03_exceptions_and_defensive_code/README.md)

## Mental Model

Functions are the primary unit of composition and testability in Python. Mastering parameter passing (positional, keyword-only `*`, `*args`, `**kwargs`), avoiding mutable default arguments, understanding **LEGB scope** (Local → Enclosing → Global → Built-in), and applying `map`, `filter`, `zip(..., strict=True)`, `enumerate`, and multi-key `sorted()` lets you write concise, deterministic data transforms.

```mermaid
flowchart TB
    A["Name Lookup"] -->|"1st"| B["Local (Inside Function)"]
    B -->|"2nd"| C["Enclosing (Outer<br/>Closure)"]
    C -->|"3rd"| D["Global (Module Level)"]
    D -->|"4th"| E["Built-in (len, sum,<br/>dict)"]
```

## Progressive Concepts

1. **Keyword-Only Parameters & Safe Defaults**: Preventing subtle argument-order bugs and avoiding mutable default arguments (`list`/`dict`).
2. **`*args` and `**kwargs` Forwarding**: Building flexible fee calculators and structured audit event builders.
3. **LEGB Scope & Closures**: Capturing fee schedules or FX spreads in enclosing scopes without global mutable state.
4. **`map`, `filter` & `lambda`**: Expressing small inline transformations cleanly.
5. **`enumerate` & `zip(..., strict=True)`**: Pairing parallel columns safely so mismatched lengths fail fast instead of silently truncating.
6. **Multi-Key Custom Sorting**: Sorting transactions by currency ascending and amount descending with deterministic tie-breaking.

## Run Locally

```bash
uv run python curriculum/01_python_foundations/02_functions_scope_and_functional/functions_scope_and_functional.py
```
