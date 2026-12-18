# Module 03.04 — Profiling, Caching, Vectorization, Serialization & Big-O

> **Navigation:** [← Module 03](../03_concurrency_threads_processes_asyncio/README.md) · [Level 03 Home](../README.md) · [Next: Clean Architecture, SOLID & DDD →](../05_clean_architecture_solid_ddd_testing/README.md)

## Mental Model

Never optimize blindly—**measure first**. Use `cProfile` to locate CPU hotspots and `tracemalloc` to locate memory bloat. Once you have evidence, apply the highest-leverage fixes in order:
1. **Algorithmic complexity (Big-O)**: Replace `O(N^2)` list scans with `O(1)` set/dict lookups.
2. **Memoization (`functools.lru_cache`)**: Cache pure, repeatable reference-data lookups (FX rates, risk tiers).
3. **Vectorization (`numpy`)**: Push tight numeric loops into contiguous C/SIMD arrays for analytical risk/portfolio math.
4. **Compact Binary Serialization (`struct`)**: Pack fixed-width telemetry/tick records with zero JSON parsing overhead.

```mermaid
flowchart TB
    A["Profile (cProfile +<br/>tracemalloc)"] -->|"Fix Algorithm First"| B["O(N) Hash Lookup"]
    B -->|"Pure Hot Calls"| C["lru_cache Memoization"]
    C -->|"Analytical Arrays"| D["NumPy Vectorization"]
    D -->|"Wire / Disk<br/>Efficiency"| E["Binary struct Packing"]
```

## Progressive Concepts

1. **`cProfile` + `pstats` Bottleneck Inspection**: Capturing function call counts and cumulative time programmatically.
2. **Memory Profiling (`tracemalloc`)**: Comparing generator streaming vs list materialization memory footprints.
3. **`functools.lru_cache` Memoization**: Caching pure FX spread lookups and inspecting `cache_info()` hit/miss counters.
4. **NumPy Vectorization**: Computing portfolio VaR / weighted exposure across 10,000 synthetic positions in C speed.
5. **JSON vs CSV vs Binary `struct` Serialization**: Comparing serialized byte sizes for fixed-schema financial ticks.
6. **Big-O Reconciliation Analysis**: Comparing `O(N*M)` nested-loop matching against `O(N+M)` hash-set matching.

## Run Locally

```bash
uv run python curriculum/03_advanced_python/04_profiling_caching_vectorization_serialization/profiling_caching_vectorization_serialization.py
```
