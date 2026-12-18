# Module 02.02 — Dataclasses, Enums, Properties & Descriptors

> **Navigation:** [← Module 01](../01_oop_classes_and_composition/README.md) · [Level 02 Home](../README.md) · [Next: Typing, Protocols & Generics →](../03_typing_protocols_and_generics/README.md)

## Mental Model

Modern Python models value objects and domain events with `@dataclass(frozen=True, slots=True)` and `StrEnum` instead of raw untyped dictionaries. Frozen dataclasses are immutable and hashable, `slots=True` cuts per-instance memory overhead, `__post_init__` enforces invariants on construction, `@property` exposes derived attributes cleanly, and descriptors generalize reusable field validation across classes.

```mermaid
flowchart TB
    A["Raw Dict Payload"] -->|"Validate in<br/>__post_init__"| B["Frozen Slotted Dataclass"]
    B -->|"StrEnum States"| C["Illegal State<br/>Unrepresentable"]
    B -->|"Descriptor /<br/>@property"| D["Safe Derived Metrics"]
```

## Progressive Concepts

1. **`@dataclass(frozen=True, slots=True)` Value Objects**: Immutable, memory-efficient `Money` and `LedgerEntry` records.
2. **`__post_init__` Domain Validation**: Normalizing precision and rejecting invalid states immediately at construction.
3. **`StrEnum` State Machines (Python 3.11+)**: Replacing fragile magic strings (`"SETTLED"`, `"PENDING"`) with JSON-friendly enums.
4. **Computed `@property` & Setters**: Exposing derived fields (`net_amount`, `is_overdue`) without storing redundant mutable state.
5. **`dataclasses.replace` & `asdict`**: Creating updated copies of immutable records cleanly.
6. **Introduction to Descriptors (`__get__`/`__set__`)**: Reusable `PositiveDecimal` attribute validator shared across domain classes.

## Run Locally

```bash
uv run python curriculum/02_intermediate_python/02_dataclasses_enums_and_properties/dataclasses_enums_and_properties.py
```
