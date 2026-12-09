# Level 03 — Advanced Python: Internals, Concurrency, Performance & Architecture

> **Navigation:** [← Level 02](../02_intermediate_python/README.md) · **Level 03** · [Track Home](../../README.md)

## Overview

Level 03 dives into Senior/Staff-level Python mastery: the iterator/generator/descriptor/metaclass data model, CPython bytecode, reference counting, cyclic GC, `tracemalloc`, and the GIL (including Python 3.13/3.14 free-threading considerations); production concurrency (`asyncio`, `Semaphore`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, bounded queues & backpressure); profiling, `lru_cache`, NumPy vectorization, and binary serialization; and Clean Architecture, SOLID, DDD aggregates, and Hypothesis property-based testing.

## Prerequisites

- Completion of [Level 02 — Intermediate Python](../02_intermediate_python/README.md).
- Solid command of OOP, `dataclass`, `Protocol`, `sqlite3`, and `pytest`.

## Learning Modules

| # | Module | Core Concepts | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Iterators, Generators, Decorators & Context Managers](01_iterators_generators_decorators_context/README.md) | Custom iterators, lazy generators, closures, `@wraps` decorators, context managers, descriptors, metaclasses, MRO, dunder model | [`examples.py`](01_iterators_generators_decorators_context/iterators_generators_decorators_context.py) |
| 02 | [CPython Memory, GIL & Garbage Collection](02_cpython_memory_gil_and_gc/README.md) | CPython bytecode (`dis`), `sys.getrefcount`, cyclic `gc`, `tracemalloc`, `__slots__` memory savings, GIL & PEP 703 free-threaded 3.13/3.14 | [`examples.py`](02_cpython_memory_gil_and_gc/cpython_memory_gil_and_gc.py) |
| 03 | [Concurrency: Threads, Processes & Asyncio](03_concurrency_threads_processes_asyncio/README.md) | `asyncio` event loop, tasks, timeouts/cancellation, `Semaphore` bounded concurrency, `ThreadPoolExecutor`, `ProcessPoolExecutor`, bounded queues & backpressure | [`examples.py`](03_concurrency_threads_processes_asyncio/concurrency_threads_processes_asyncio.py) |
| 04 | [Profiling, Caching, Vectorization & Serialization](04_profiling_caching_vectorization_serialization/README.md) | `cProfile`, `tracemalloc`, `functools.lru_cache`, NumPy vectorization, JSON/CSV/`struct` binary serialization, Big-O scaling | [`examples.py`](04_profiling_caching_vectorization_serialization/profiling_caching_vectorization_serialization.py) |
| 05 | [Clean Architecture, SOLID, DDD & Property Testing](05_clean_architecture_solid_ddd_testing/README.md) | SOLID principles, Clean Architecture ports/adapters, DDD Aggregates & Value Objects, dependency injection, `hypothesis` property-based testing | [`examples.py`](05_clean_architecture_solid_ddd_testing/clean_architecture_solid_ddd_testing.py) |

## Quick Verification

```bash
uv run python curriculum/03_advanced_python/01_iterators_generators_decorators_context/iterators_generators_decorators_context.py
uv run pytest -q tests/test_curriculum_l0_l3.py
```
