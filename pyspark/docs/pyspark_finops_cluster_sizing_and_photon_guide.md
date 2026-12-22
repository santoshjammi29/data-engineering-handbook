# PySpark FinOps, Cluster Wave Sizing & Photon Break-Even Guide

Concrete math and operational guardrails for controlling Apache Spark and Databricks DBU/VM spend without sacrificing SLA freshness.

## 1. Execution Wave Sizing Formula
$$\text{Total Cores} = N_{\text{executors}} \times C_{\text{per\_executor}}, \quad \text{Waves} = \left\lceil \frac{P_{\text{tasks}}}{\text{Total Cores}} \right\rceil$$
- **Goal**: Align task/partition count $P$ to a clean integer multiple of total cores (`efficiency >= 85%`) to avoid long trailing tail waves where 90% of the cluster sits idle.
- **Target partition size**: `128–200 MB` compressed Parquet/Delta after shuffle (`spark.sql.adaptive.advisoryPartitionSizeInBytes`).

## 2. Photon C++ Vectorized Engine Break-Even
$$\text{Effective Unit Cost} = \frac{\text{DBU}_{\text{rate}} \times \text{WallTime}_{\text{hrs}} + \text{VM}_{\text{cost}}}{\text{Million Rows Processed}}$$
- Photon charges a higher DBU/hr rate, so it only **saves money** when speedup beats the blended price uplift (typically **1.6x–2.2x faster** on wide scans, heavy joins, `MERGE`, and aggregations).
- **Enable Photon**: SQL warehouses, wide columnar scans, large joins/aggregations, Delta `MERGE` pipelines.
- **Stay on Classic JVM**: Python UDF-heavy pipelines, tiny jobs (<3 minutes), API/network I/O-bound ingestion.

## 3. High-Impact Cost Controls
1. **Cluster Policies**: Enforce auto-termination (10–20 min idle) and cap max autoscale workers on dev/interactive clusters.
2. **Job Compute over All-Purpose**: Always schedule production ETL on ephemeral Job clusters (cheaper DBU tier, zero idle burn).
3. **Spot with On-Demand Driver**: Put executors on spot instances with fallback; keep the **driver node** on-demand so a spot eviction never restarts the entire DAG.
4. **Eliminate Unnecessary Caching**: Only `.persist()` when a DataFrame is reused across 2+ wide actions; always `.unpersist()` promptly.
5. **Measure Cost per Delivery**: Track DBU/USD per **1M rows** or per **SLA delivery**, never raw DBU rate alone.
