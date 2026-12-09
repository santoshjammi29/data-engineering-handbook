# Module 02.01 — OOP, Classes, Composition & Abstract Base Classes

> **Navigation:** [Level 02 Home](../README.md) · [Next: Dataclasses, Enums & Properties →](../02_dataclasses_enums_and_properties/README.md)

## Mental Model

Object-Oriented Programming in Python works best when you **favor composition over deep inheritance**. Use classes to bundle state with the invariants that protect it (for example, a `BankAccount` that refuses negative withdrawals), `@classmethod` for alternate constructors (parsing ISO strings or dicts), and `abc.ABC` when defining explicit polymorphic contracts such as payment rail fee policies.

```mermaid
classDiagram
    class FeePolicy {
        <<abstract>>
        +calculate(amount) Decimal
    }
    class FlatFeePolicy {
        +flat_fee Decimal
        +calculate(amount) Decimal
    }
    class BpsFeePolicy {
        +bps Decimal
        +calculate(amount) Decimal
    }
    class PaymentProcessor {
        +policy FeePolicy
        +net_settlement(amount) Decimal
    }
    FeePolicy <|-- FlatFeePolicy
    FeePolicy <|-- BpsFeePolicy
    PaymentProcessor o-- FeePolicy : composes
```

## Progressive Concepts

1. **Encapsulation & Invariant Enforcement**: Protecting `_balance` behind `deposit()` and `withdraw()` methods.
2. **`@classmethod` & `@staticmethod`**: Alternative constructors (`from_dict`) and stateless validation helpers.
3. **Composition Over Inheritance**: Injecting a `FeePolicy` object into `PaymentProcessor` instead of subclassing every rail combination.
4. **Abstract Base Classes (`ABC`)**: Enforcing required methods at instantiation time rather than failing late at runtime.
5. **Polymorphism Across Payment Rails**: Processing heterogeneous settlement rails through a uniform interface.
6. **Dunder Methods (`__repr__`, `__eq__`)**: Making domain objects inspectable in logs and comparable in tests.

## Run Locally

```bash
uv run python curriculum/02_intermediate_python/01_oop_classes_and_composition/oop_classes_and_composition.py
```
