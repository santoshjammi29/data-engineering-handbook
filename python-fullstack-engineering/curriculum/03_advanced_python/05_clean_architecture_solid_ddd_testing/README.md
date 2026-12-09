# Module 03.05 — Clean Architecture, SOLID, DDD & Property-Based Testing

> **Navigation:** [← Module 04](../04_profiling_caching_vectorization_serialization/README.md) · [Level 03 Home](../README.md) · [Track Home](../../README.md)

## Mental Model

Large financial platforms survive years of regulatory and infrastructure change only when **business rules live at the center with zero framework dependencies**. Clean Architecture and Domain-Driven Design (DDD) enforce this via:
- **Value Objects** (`Money`): immutable, self-validating, compared by value.
- **Aggregates** (`LedgerAccount`): enforce consistency boundaries (e.g., double-entry balance and maker-checker four-eyes rules).
- **Ports & Dependency Inversion (SOLID)**: Application use cases depend on `Protocol` ports, never on concrete SQLite/Postgres/FastAPI adapters.
- **Property-Based Testing (`hypothesis`)**: Generating hundreds of randomized edge-case inputs to prove mathematical invariants (such as zero-sum conservation of money across transfers).

```mermaid
flowchart TB
    A["CLI / HTTP Adapter"] -->|"Calls Use Case"| B["Application Service<br/>(TransferUseCase)"]
    B -->|"Enforces Invariants"| C["DDD Aggregate<br/>(LedgerAccount)"]
    B -->|"Depends on Port"| D["AccountRepository<br/>Protocol"]
    E["InMemory / SQL Adapter"] -.->|"Implements"| D
```

## Progressive Concepts

1. **SOLID — Single Responsibility & Open/Closed**: Separating risk scoring rules from settlement persistence so new rules plug in without editing existing ones.
2. **DDD Value Object (`Money`)**: Enforcing currency homogeneity and exact `ROUND_HALF_EVEN` quantization.
3. **DDD Aggregate (`LedgerAccount`) & Maker-Checker Control**: Enforcing `maker_id != checker_id` and non-negative balance invariants inside the aggregate.
4. **Clean Architecture Ports & Dependency Injection**: Wiring `TransferUseCase` to an `AccountRepository` `Protocol` with zero framework imports.
5. **Double-Entry Zero-Sum Conservation**: Verifying every transfer produces balanced debit and credit legs.
6. **Hypothesis Property-Based Testing**: Automatically fuzzing `Decimal` transfer amounts to verify conservation of money across random inputs.

## Run Locally

```bash
uv run python curriculum/03_advanced_python/05_clean_architecture_solid_ddd_testing/clean_architecture_solid_ddd_testing.py
```
