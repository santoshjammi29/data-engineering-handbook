# Snowflake Virtual Warehouse FinOps & Scaling Guide

> **Navigation:** [Snowflake Track](README.md) · [Snowpipe & Dynamic Tables vs. Lakeflow](snowpipe_dynamic_tables_vs_lakeflow.md) · [Snowpark + dbt Lab](labs/snowpark_dbt_lab/README.md)

Controlling Snowflake compute spend requires mastering **credit burn rates**, **minimum billing granularity**, **auto-suspend vs. SSD cache trade-offs**, **multi-cluster scaling policies**, and **Serverless vs. Virtual Warehouse break-even**.

---

## 1. Warehouse T-Shirt Sizing & Credit Burn Math

Each T-shirt step doubles compute nodes (8 threads per node on Standard warehouses) and doubles credits per hour:

| Size | Nodes / Clusters (1x) | Credits / Hour | Credits / Min | Standard (\$2/cr) / Hr | Enterprise (\$3/cr) / Hr | Best Workload Fit |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`XS`** | 1 node | 1 | 0.0167 | \$2.00 | \$3.00 | Snowpipe tasks, light metadata queries, dev/CI tests |
| **`S`** | 2 nodes | 2 | 0.0333 | \$4.00 | \$6.00 | Incremental dbt models (under 50 GB), small BI |
| **`M`** | 4 nodes | 4 | 0.0667 | \$8.00 | \$12.00 | Standard ELT pipelines, departmental BI dashboards |
| **`L`** | 8 nodes | 8 | 0.1333 | \$16.00 | \$24.00 | Heavy joins, wide Silver-to-Gold `MERGE` transformations |
| **`XL`** | 16 nodes | 16 | 0.2667 | \$32.00 | \$48.00 | Multi-TB backfills, ML feature generation |
| **`2XL`** | 32 nodes | 32 | 0.5333 | \$64.00 | \$96.00 | Large-scale historical reprocessing, complex CTAS |
| **`3XL`** | 64 nodes | 64 | 1.0667 | \$128.00 | \$192.00 | Massive aggregations with high memory pressure |
| **`4XL`** | 128 nodes | 128 | 2.1333 | \$256.00 | \$384.00 | Terabyte-scale memory-bound shuffles |
| **`5XL`** | 256 nodes | 256 | 4.2667 | \$512.00 | \$768.00 | Extreme concurrency / petabyte batch windows |
| **`6XL`** | 512 nodes | 512 | 8.5333 | \$1,024.00 | \$1,536.00 | Largest dedicated MPP footprint |

> **Billing Granularity Rule**: When a Virtual Warehouse starts (or resumes), Snowflake bills a **60-second minimum**, followed by **per-second billing** thereafter. Repeatedly waking up an `L` warehouse for 5-second metadata pings every 2 minutes burns `60s` per wakeup — **12x** the actual execution time.

---

## 2. `AUTO_SUSPEND`: 60s vs. 300s Trade-Off

```mermaid
flowchart TD
    Q["Query Arrives"] --> State{"Warehouse<br/>Running?"}
    State -- Yes --> Cache["Warm Local NVMe SSD Cache<br/>(Zero Resume Overhead)"]
    State -- No --> Resume["Auto-Resume (~1-3s)<br/>Triggers 60s Minimum Charge"]
    Cache --> Idle["Query Completes -> Idle Timer Starts"]
    Resume --> Idle
    Idle --> Policy{"AUTO_SUSPEND<br/>Policy?"}
    Policy -->|"60s (Default ELT/Interactive)"| Save["Suspends Fast: Minimal Idle Burn<br/>Cold SSD Cache on Next Wake"]
    Policy -->|"300s+ (High-Repeat BI Only)"| Warm["Keeps SSD Cache Warm 5 min<br/>Burns Extra 4 min/Idle Gap"]
```

### FinOps Decision Rule
- **Use `AUTO_SUSPEND = 60`** for ELT, dbt, scheduled jobs, and sporadic ad-hoc SQL. Keeping a `LARGE` warehouse (`8 cr/hr`, \$24/hr Enterprise) idle for an extra 4 minutes per wakeup (300s vs 60s) wastes `0.533 credits` (\$1.60) *every single idle gap*. Across 10 gaps/day, that is **\$480/month wasted** on one warehouse.
- **Use `AUTO_SUSPEND = 300` (or `180`)** *only* on dedicated high-frequency BI warehouses where dashboard queries hit every 2–4 minutes and dropping the local NVMe SSD cache causes repeated remote object-storage scans that take longer (and force users to scale up).
- **Use `STATEMENT_TIMEOUT_IN_SECONDS`**: Always cap runaway ad-hoc queries (e.g., `900`–`1800`s) at the warehouse or user level so an accidental cross-join cannot run overnight.

---

## 3. Multi-Cluster Warehouses: `STANDARD` vs. `ECONOMY` & `MAX_CONCURRENCY_LEVEL`

Scaling **up** (XS -> L) increases memory and CPU per query (latency optimization). Scaling **out** (Multi-Cluster `MIN_CLUSTER_COUNT = 1`, `MAX_CLUSTER_COUNT = 4`) adds identical clusters to absorb **concurrent query queuing** (throughput optimization).

| Parameter / Policy | Behavior | FinOps Impact | When to Choose |
| :--- | :--- | :--- | :--- |
| **`SCALING_POLICY = STANDARD`** | Spins up an additional cluster immediately when any query queues (or the system estimates queuing). Waits 2–3 consecutive 1-minute checks with low load before shutting down. | Higher credit usage; minimizes P95 queue wait latency. | Executive BI dashboards, customer-facing analytics SLAs. |
| **`SCALING_POLICY = ECONOMY`** | Spins up an additional cluster *only* when queued/running load is sufficient to keep the new cluster busy for ~6 minutes. Shuts down faster (after 5–6 checks). | Saves **20–40% credits** on bursty workloads; accepts brief queueing. | Internal analytics, scheduled batch orchestrations, dbt multi-thread runs. |
| **`MAX_CONCURRENCY_LEVEL`** | Default `8`. Controls how many queries execute concurrently on a single cluster before queuing (or triggering multi-cluster scale-out). | Lowering (e.g. `4`) gives each heavy query more RAM (less spill) but queues faster; raising (e.g. `12–16`) reduces queuing for tiny sub-second point lookups. | Tune down for memory-heavy ELT; tune up for high-QPS dashboard tiles. |

```sql
CREATE WAREHOUSE IF NOT EXISTS WH_BI_ANALYTICS
  WAREHOUSE_SIZE = 'MEDIUM'
  WAREHOUSE_TYPE = 'STANDARD'
  MIN_CLUSTER_COUNT = 1
  MAX_CLUSTER_COUNT = 4
  SCALING_POLICY = 'ECONOMY'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  MAX_CONCURRENCY_LEVEL = 8
  STATEMENT_TIMEOUT_IN_SECONDS = 900
  INITIALLY_SUSPENDED = TRUE;
```

---

## 4. Query Acceleration Service (QAS) & Resource Monitors

- **Query Acceleration Service (`ENABLE_QUERY_ACCELERATION = TRUE`)**: Offloads outlier massive table scans (e.g., an analyst forgetting a `WHERE event_date >= ...` filter on an `S` warehouse) to shared serverless compute without permanently resizing the warehouse to `XL`. Always cap with `QUERY_ACCELERATION_MAX_SCALE_FACTOR` (e.g., `4` or `8`) so a single bad query cannot burst uncontrollably.
- **Resource Monitors**: Attach credit quotas at the **Account** and **Warehouse** levels with `NOTIFY` at `75%`, `90%`, `SUSPEND` at `100%` (gracefully completes in-flight queries), and `SUSPEND_IMMEDIATE` at `110%`.

---

## 5. Serverless Compute vs. Virtual Warehouse Break-Even

Snowflake bills **Serverless** features (Snowpipe, Automatic Clustering, Search Optimization, Serverless Tasks, Dynamic Tables serverless mode) per compute-second consumed on Snowflake-managed pools (typically with a serverless credit multiplier, e.g., ~1.25x–2x vs user-managed warehouse rates depending on feature), with **zero 60-second minimum wakeup overhead** and **zero idle waste**.

| Dimension | User-Managed Virtual Warehouse | Snowflake Serverless Compute |
| :--- | :--- | :--- |
| **Minimum Billing** | **60 seconds** per start/resume | **Per-second** (no 60s wakeup penalty) |
| **Short, Frequent Tasks** | Poor efficiency (e.g., 5s task every 2 min = 12x overbilling) | **Winner**: pays only for the 5s execution window |
| **Long Steady Transforms** | **Winner**: predictable lower per-credit cost + warm SSD cache | Higher unit rate per compute-second |
| **Right-Sizing Effort** | Manual T-shirt sizing + concurrency tuning | Automatic elastic scaling per job |

**Break-Even Formula**: For a periodic micro-batch job running `t < 60` seconds every `interval` minutes on a warehouse of `C` credits/hr:
- **User Warehouse cost/run** = `max(t, 60) / 3600 * C` credits.
- **Serverless cost/run** = `(t / 3600) * C_eff * serverless_multiplier`.
- Whenever `t <= 20–30s` and runs frequently with idle gaps > `AUTO_SUSPEND`, Serverless beats a dedicated Virtual Warehouse on both cost and operational simplicity.

---

## 6. Essential FinOps Diagnostic Queries (`SNOWFLAKE.ACCOUNT_USAGE`)

```sql
-- 1. Top Warehouses by Remote Disk Spill (Memory Pressure / Undersized)
SELECT
    warehouse_name,
    COUNT(*) AS query_count,
    ROUND(SUM(bytes_spilled_to_remote_storage) / POWER(1024, 3), 2) AS remote_spill_gb,
    ROUND(SUM(bytes_spilled_to_local_storage) / POWER(1024, 3), 2) AS local_spill_gb
FROM snowflake.account_usage.query_history
WHERE start_time >= DATEADD('day', -7, CURRENT_TIMESTAMP())
  AND bytes_spilled_to_remote_storage > 0
GROUP BY warehouse_name
ORDER BY remote_spill_gb DESC;

-- 2. Cloud Services Overhead Exceeding 10% Free Allowance
SELECT
    warehouse_name,
    SUM(credits_used_compute) AS compute_credits,
    SUM(credits_used_cloud_services) AS cloud_services_credits,
    ROUND(SUM(credits_used_cloud_services) / NULLIF(SUM(credits_used_compute), 0) * 100, 2) AS cs_pct
FROM snowflake.account_usage.warehouse_metering_history
WHERE start_time >= DATEADD('day', -30, CURRENT_TIMESTAMP())
GROUP BY warehouse_name
HAVING cs_pct > 10.0
ORDER BY cloud_services_credits DESC;
```
