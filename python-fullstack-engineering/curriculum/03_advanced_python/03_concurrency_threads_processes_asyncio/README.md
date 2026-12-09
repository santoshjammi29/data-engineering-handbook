# Module 03.03 — Concurrency: Asyncio, Threads, Processes & Backpressure

> **Navigation:** [← Module 02](../02_cpython_memory_gil_and_gc/README.md) · [Level 03 Home](../README.md) · [Next: Profiling, Caching & Vectorization →](../04_profiling_caching_vectorization_serialization/README.md)

## Mental Model

Concurrency in Python maps directly to workload shape:
- **High-concurrency I/O (1,000s of API calls / sockets)**: `asyncio` with `TaskGroup`, `asyncio.timeout`, `asyncio.Semaphore` (bounded concurrency), and `asyncio.Queue(maxsize=...)` (backpressure).
- **Blocking I/O (legacy SDKs / DB drivers)**: `concurrent.futures.ThreadPoolExecutor`.
- **CPU-bound Python computation**: `concurrent.futures.ProcessPoolExecutor` (bypasses the GIL across cores).

```mermaid
flowchart TD
    A["Workload Type"] -->|"High-Volume Async I/O"| B["asyncio + Semaphore + Bounded Queue"]
    A -->|"Blocking Sync I/O"| C["ThreadPoolExecutor"]
    A -->|"CPU-Bound Math / Hashing"| D["ProcessPoolExecutor"]
```

## Progressive Concepts

1. **`asyncio` Event Loop & `TaskGroup` (Python 3.11+)**: Structured concurrency that cancels sibling tasks cleanly on failure.
2. **Timeouts & Cancellation (`asyncio.timeout`)**: Enforcing strict SLA budgets on upstream clearing calls.
3. **Bounded Concurrency with `asyncio.Semaphore`**: Preventing downstream rate-limit exhaustion (`429 Too Many Requests`).
4. **Producer-Consumer Queues & Backpressure (`asyncio.Queue(maxsize=2)`)**: Throttling fast producers when consumers fall behind.
5. **`ThreadPoolExecutor` for Blocking I/O**: Running blocking I/O functions concurrently across a bounded thread pool.
6. **`ProcessPoolExecutor` for CPU-Bound Batches**: Fanning out CPU-bound chunk aggregations across worker processes.

## Run Locally

```bash
uv run python curriculum/03_advanced_python/03_concurrency_threads_processes_asyncio/concurrency_threads_processes_asyncio.py
```
