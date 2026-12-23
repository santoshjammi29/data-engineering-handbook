# PySpark 4.0 Quick-Reference Cheat Sheet: Catalyst, AQE & Memory Tuning

```mermaid
flowchart LR
  AST["SQL / DataFrame AST"] --> An["Analysis (Catalog)"]
  An --> Opt["Logical Optimization (Pushdown/Pruning)"]
  Opt --> Phys["Physical Planning (CBO/Join)"]
  Phys --> Code["Tungsten WSCG / Photon C++"]
```

## Key Tuning Configs
| Config | Default | Tuning Guidance |
| :--- | :--- | :--- |
| `spark.sql.adaptive.enabled` | `true` | Keep enabled for runtime coalescing, BHJ switch & skew split |
| `spark.sql.adaptive.advisoryPartitionSizeInBytes` | `64 MB` | Set `128–200 MB` on wide Delta/Parquet writes |
| `spark.sql.autoBroadcastJoinThreshold` | `10 MB` | Raise carefully (`32–64 MB`) only with driver RAM headroom |
| `spark.sql.shuffle.partitions` | `200` | Align to `2–4x` total cores when AQE is off; let AQE coalesce |
| `spark.memory.fraction` | `0.6` | Unified execution + storage pool (remaining 0.4 is user memory) |

## Spill & OOM Quick Triage
- **Disk Spill > 0**: Increase partition count, remove unnecessary `.cache()`, check skew (`max task >> median`).
- **Driver OOM (137)**: Never `.collect()` or `.toPandas()` large DataFrames; check oversized broadcast tables.
- **Executor OOM (137)**: Lower cores-per-executor (more RAM/slot), switch Python UDFs to Pandas/Arrow UDFs.
