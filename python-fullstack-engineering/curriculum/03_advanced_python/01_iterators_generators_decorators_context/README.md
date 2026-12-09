# Module 03.01 — Iterators, Generators, Decorators, Context Managers & Data Model

> **Navigation:** [Level 03 Home](../README.md) · [Next: CPython Memory, GIL & GC →](../02_cpython_memory_gil_and_gc/README.md)

## Mental Model

Python's elegance comes from its **Data Model** (dunder protocols). Instead of special syntax for every feature, `for` loops speak `__iter__`/`__next__`, `with` blocks speak `__enter__`/`__exit__`, attribute access speaks descriptors (`__get__`/`__set__`), class creation speaks metaclasses (`__new__`/`__init_subclass__`), and decorators compose cross-cutting concerns (audit logging, timing, authorization) cleanly around pure functions.

```mermaid
flowchart TB
    A["Raw Ledger Stream"] -->|"Lazy Generator<br/>(yield)"| B["Filtered Postings"]
    B -->|"Decorator<br/>(@audit_call)"| C["Domain Handler"]
    C -->|"Context Manager<br/>(with)"| D["Scoped Audit Transaction"]
```

## Progressive Concepts

1. **Custom Iterator Protocol (`__iter__` / `__next__`)**: Streaming paginated API chunks without loading all pages into RAM.
2. **Lazy Generator Pipelines (`yield`)**: Composing filter and transform stages in `O(1)` memory.
3. **Parameterized Decorators with `functools.wraps`**: Adding audit trails while preserving `__name__` and `__doc__`.
4. **Context Managers (`@contextmanager` & class-based)**: Guaranteeing lock release and audit scope closure even on exceptions.
5. **Metaclass / `__init_subclass__` Plugin Registry**: Auto-registering payment rail handlers declaratively.
6. **C3 Linearization (MRO) & Dunder Data Model**: Inspecting `__mro__` and implementing `__len__`, `__getitem__`, and `__add__`.

## Run Locally

```bash
uv run python curriculum/03_advanced_python/01_iterators_generators_decorators_context/iterators_generators_decorators_context.py
```
