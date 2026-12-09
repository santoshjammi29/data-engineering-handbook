# Module 03.02 — CPython Internals, Memory, GIL & Garbage Collection

> **Navigation:** [← Module 01](../01_iterators_generators_decorators_context/README.md) · [Level 03 Home](../README.md) · [Next: Concurrency (Threads, Processes, Asyncio) →](../03_concurrency_threads_processes_asyncio/README.md)

## Mental Model

CPython manages memory with two cooperating mechanisms: **deterministic reference counting** (frees objects immediately when refcount hits zero) and a **generational cyclic garbage collector (`gc`)** (detects and reclaims reference cycles like parent ↔ child nodes). Meanwhile, the **Global Interpreter Lock (GIL)** serializes Python bytecode execution per process—making threads ideal for I/O-bound workloads and processes (or C-extensions like NumPy/Polars, or PEP 703 free-threaded Python 3.13+/3.14t) necessary for CPU-bound parallelism.

```mermaid
flowchart TD
    A["Python Object Allocated"] -->|"Refcount reaches 0"| B["Immediate Deallocation"]
    A -->|"Reference Cycle (A <-> B)"| C["Cyclic GC (Gen 0 / 1 / 2)"]
    C -->|"gc.collect()"| D["Cycle Reclaimed"]
    E["Memory Audit"] -->|"tracemalloc"| F["Peak & Current Bytes Snapshot"]
```

## Progressive Concepts

1. **CPython Bytecode (`dis`)**: Inspecting how CPython compiles arithmetic and attribute lookups into opcodes.
2. **Reference Counting (`sys.getrefcount`)**: Observing reference count increments and decrements directly.
3. **Cyclic Reference Collection (`gc` & `weakref`)**: Creating an intentional reference cycle and reclaiming it deterministically with `gc.collect()` (and preventing cycles with `weakref`).
4. **Memory Profiling with `tracemalloc`**: Measuring exact peak heap allocation of batch structures.
5. **`__slots__` Memory Footprint**: Proving why `slots=True` drastically shrinks per-object memory for millions of ledger rows.
6. **GIL & Free-Threaded Python 3.13/3.14 (PEP 703) Introspection**: Querying `sys._is_gil_enabled()` (when available) and selecting threads vs processes accordingly.

## Run Locally

```bash
uv run python curriculum/03_advanced_python/02_cpython_memory_gil_and_gc/cpython_memory_gil_and_gc.py
```
