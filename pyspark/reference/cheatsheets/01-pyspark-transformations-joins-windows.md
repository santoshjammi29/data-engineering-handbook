# PySpark 4.0 Quick-Reference Cheat Sheet: Transformations, Windows & Joins

## 1. Transformation vs Action
- **Lazy Transformations**: `select`, `filter`, `withColumn`, `groupBy`, `join`, `dropDuplicates` (narrow vs wide).
- **Actions (trigger DAG)**: `count`, `collect`, `show`, `write`, `saveAsTable`, `take`.

## 2. Join Strategy Selection Matrix
| Strategy | When Catalyst Picks It | Network Shuffle | Memory Risk |
| :--- | :--- | :---: | :--- |
| **Broadcast Hash (BHJ)** | One side `< autoBroadcastJoinThreshold` (10 MB default) | Fact side: **None** | Driver/Executor OOM if table > RAM |
| **Sort-Merge (SMJ)** | Both sides large, equi-join | **Both sides** | Spill on skewed keys |
| **Shuffle Hash (SHJ)** | One side moderately small, non-sorted | Both sides | Hash build OOM if skew |
| **Cartesian / BNLJ** | Missing equi-join predicate (`!=`, range without hint) | Extreme | Cluster-wide timeout |

## 3. Window Tie-Breaking (Deterministic Dedupe)
```python
from pyspark.sql import Window, functions as F

w = Window.partitionBy("entity_id").orderBy(F.col("event_ts").desc(), F.col("seq").desc())
latest = df.withColumn("rn", F.row_number().over(w)).filter(F.col("rn") == 1).drop("rn")
```
Always include a **unique tie-breaker** (`seq` / `ingested_at`) so retries never flip winners.
