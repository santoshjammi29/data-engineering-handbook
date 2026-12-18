# Performance Experiments & Reproducible Benchmarks

This directory contains **25 reproducible performance experiments** covering Core Python, vectorized analytics (NumPy, Pandas, Polars, DuckDB), concurrency (`threading`, `multiprocessing`, `asyncio`, `Semaphore`), storage formats & compression codecs, SQL indexing & connection pooling, API caching & serialization, memory optimization, streaming micro-batching, pagination, data quality overhead, profiling overhead, and exact `Decimal` banking math.

## Files

- [`benchmarks.py`](benchmarks.py) — 25 self-contained `def bench_<name>() -> BenchmarkResult` functions measuring both wall-clock latency (`time.perf_counter`) and peak Python heap allocation (`tracemalloc`).
- [`run_benchmarks.py`](run_benchmarks.py) — CLI runner that executes all 25 benchmarks on the local machine, records live OS/CPU/Python/package versions, and writes measured output to `BENCHMARK_RESULTS.md`.
- [`BENCHMARK_RESULTS.md`](BENCHMARK_RESULTS.md) — Real measured host results (never fabricated).

## How to Run

```bash
cd /Users/santosh/Documents/antigravity/data-engineering-handbook/python-fullstack-engineering
uv run python experiments/run_benchmarks.py
```

## Methodology

1. **Monotonic timing**: Every measurement uses `time.perf_counter()` (immune to NTP wall-clock jumps).
2. **Heap tracking**: Peak Python memory is measured via `tracemalloc.get_traced_memory()` in KiB. Note that native C/Rust allocations (Polars, DuckDB, NumPy, PyArrow) occur outside Python's heap allocator; for native RSS profiling in Linux/macOS, pair with `memray`.
3. **Zero external dependencies**: All 25 experiments run offline using temporary directories and in-memory SQLite/DuckDB databases.
