---
name: python-performance-optimizer
description: Profile, benchmark, and optimize Python runtimes, FastAPI endpoints, SQLAlchemy queries, Polars/DuckDB pipelines, and PySpark jobs using real measured evidence.
---

# Python Performance Optimizer (`python-performance-optimizer`)

## Purpose
Profile, benchmark, and optimize Python runtimes, FastAPI endpoints, SQLAlchemy queries, Polars/DuckDB pipelines, and PySpark jobs using real measured evidence.

## Activation Criteria
Trigger when diagnosing latency spikes, memory leaks, GIL contention, Spark skew/spill, or authoring reproducible benchmarks in `experiments/`.

## Required Inputs
Target slow code path or benchmark scenario, baseline workload parameters, and target latency/memory/cost SLO.

## Step-by-Step Workflow
1. Establish a reproducible baseline using `time.perf_counter()`, `tracemalloc`, `py-spy`, or `EXPLAIN ANALYZE`.
2. Identify the dominant bottleneck (I/O wait, N+1 SQL, Python row loop, serialization, or memory allocation) before changing code.
3. Apply targeted optimization (vectorized Polars lazy scan, `selectinload`, `slots=True`, async HTTPX pooling, Arrow zero-copy, or AQE/salting).
4. Re-measure under identical conditions and record real timings/RSS deltas in `experiments/BENCHMARK_RESULTS.md`.
5. Verify functional equivalence (especially `Decimal` accuracy) via automated `pytest` assertions.

## Coding & Documentation Standards
Never fabricate or estimate benchmark numbers; every reported speedup must come from an actual run of `experiments/run_benchmarks.py`.

## Security Requirements
Ensure profiling artifacts and benchmark datasets contain strictly synthetic data with zero PII.

## Validation Commands
```bash
uv run python experiments/run_benchmarks.py
uv run pytest -q
```

## Output Conventions
Reproducible benchmark script (`def bench_*`), measured before/after metrics, and optimized production code.

## Definition of Done
Measurable latency/memory improvement confirmed on live run, zero correctness regression, and clean `ruff`/`mypy`.

## Common Mistakes to Avoid
Optimizing without profiling first; introducing `float` precision loss in pursuit of speed; leaking memory via unbounded caches.

## References
`../../AGENTS.md`, `../../runbooks/01_python_runtime_and_api.md`, `../../docs/comparisons/README.md`
