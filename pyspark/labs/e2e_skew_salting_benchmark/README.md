# E2E Project 3: Spark Join Skew Salting & AQE Benchmark

This lab separates **zero-dependency offline skew estimation** from a **real, reproducible PySpark join benchmark** with strict financial reconciliation assertions.

## Components

| File | Dependencies | Purpose |
|------|--------------|---------|
| `imbalance_estimator.py` | Pure Python stdlib | Computes `partition_imbalance_ratio`, `summarize_skew`, synthetic counts, and deterministic SHA-256 `salt_skewed_key`. |
| `skew_benchmark.py` | Pure Python stdlib | Backward-compatible re-export of `imbalance_estimator.py`. |
| `spark_skew_benchmark.py` | PySpark + Java (JDK 17+) | Real Spark join benchmark comparing `naive_smj`, `aqe_skew_join`, `salted_smj`, and `isolated_hot_key_broadcast` with row-count, cent-total, and distinct `payment_id` reconciliation. |

```mermaid
flowchart TD
  Raw["Skewed Fact Table (80% hot key)"] --> Naive["naive_smj: AQE Off Baseline"]
  Raw --> AQE["aqe_skew_join: AQE Skew Join"]
  Raw --> Salt["salted_smj: Deterministic Salt + Explode Dim"]
  Raw --> Iso["isolated_hot_key_broadcast: Split Hot Key + Broadcast"]
  Naive --> Rec["Reconcile Rows, Cents, Distinct payment_id"]
  AQE --> Rec
  Salt --> Rec
  Iso --> Rec
```

## Running Tests (Zero Dependencies for Pure-Python Tests)
```bash
uv run --with pytest pytest pyspark/tests/test_e2e_projects.py pyspark/tests/test_skew_benchmark.py -v
```

## Running the Real PySpark Benchmark
Requires a JDK (e.g., Homebrew `openjdk@17`) and `pyspark`:
```bash
JAVA_HOME=/opt/homebrew/opt/openjdk@17 uv run --with pyspark python3 \
  pyspark/labs/e2e_skew_salting_benchmark/spark_skew_benchmark.py \
  --rows 20000 --distribution hot_key
```

## Honest Limitations
- **Local mode vs cluster**: Running with `local[*]` executes Spark's Catalyst planner, AQE rules, and shuffle engine, but shares local CPU/RAM/disk. It does **not** reproduce cross-node network skew or executor OOM contention seen on production clusters.
- **Null-heavy skew**: `LEFT JOIN` preserves `NULL` keys for accurate financial totals; an `INNER JOIN` would silently drop `NULL` rows.
- **Exploding the dimension**: `salted_smj` multiplies the dimension table by `salt_buckets`, so prefer `isolated_hot_key_broadcast` when the hot dimension slice fits comfortably in executor memory.
- **Never fabricated**: `spark_skew_benchmark.py` fails clearly with a `RuntimeError` if PySpark/Java is missing rather than printing simulated timings.
