# Module 02.03 — Typing, Structural Protocols & Generics

> **Navigation:** [← Module 02](../02_dataclasses_enums_and_properties/README.md) · [Level 02 Home](../README.md) · [Next: Packaging, uv, Pytest & Logging →](../04_packaging_uv_pytest_logging/README.md)

## Mental Model

Static type annotations turn whole classes of runtime bugs (`NoneType` attribute errors, swapped arguments, mismatched repository interfaces) into instant `mypy --strict` errors before code ever deploys. `typing.Protocol` brings Go-style **structural subtyping** (duck typing with static verification), while `TypeVar` and `Generic[T]` let you write reusable, type-safe repositories, result wrappers, and batch processors.

```mermaid
flowchart LR
    A["Domain Service"] -->|"Depends on"| B["LedgerStore Protocol"]
    C["InMemoryLedgerStore"] -.->|"Structurally<br/>satisfies"| B
    D["SQLiteLedgerStore"] -.->|"Structurally<br/>satisfies"| B
```

## Progressive Concepts

1. **Modern Union & Collection Syntax (PEP 585 / 604)**: Using `list[T]`, `dict[K, V]`, and `X | None` cleanly.
2. **Structural Subtyping with `Protocol`**: Decoupling services from concrete storage implementations without forced inheritance.
3. **Generic Containers (`Generic[T]`, `TypeVar`)**: Building a reusable `BatchResult[T]` envelope for ETL pipelines.
4. **Type Narrowing with `TypeGuard`**: Validating untyped JSON dictionaries into strongly typed `TypedDict` payloads.
5. **`Literal` & `NewType` Domain Safety**: Preventing accidental mixing of `AccountId` and `CustomerId` strings.
6. **`@runtime_checkable` Protocols**: Combining static verification with boundary runtime assertions.

## Run Locally

```bash
uv run python curriculum/02_intermediate_python/03_typing_protocols_and_generics/typing_protocols_and_generics.py
```
