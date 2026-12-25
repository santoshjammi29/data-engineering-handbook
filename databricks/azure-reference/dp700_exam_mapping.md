# DP-700 (Microsoft Fabric Data Engineer Associate) — Exam Mapping Layer

> **Scope:** Your Azure & Fabric core depth (`OneLake`, `Direct Lake`, `F-SKU CU smoothing`, `Shortcuts`, `V-Order`) already covers the underlying platform architecture. This guide maps the specific **DP-700** exam objectives that appear most frequently in scenario questions.

## 1. Real-Time Intelligence: Eventstream Windowing Functions

Fabric **Eventstream** / **Eventhouse (KQL)** and Stream Analytics SQL evaluate streaming aggregations over five distinct window types:

```mermaid
flowchart TD
    Q{"Which Eventstream Window?"} -->|"Fixed non-overlapping buckets"| TUMB["Tumbling Window (e.g., every 30s)"]
    Q -->|"Fixed buckets advancing faster than size"| HOP["Hopping Window (60s size, 15s hop)"]
    Q -->|"Trigger only when events arrive or change"| SLD["Sliding Window (Exact event-driven)"]
    Q -->|"Group activity separated by inactivity gap"| SES["Session Window (5m timeout, 30m max)"]
    Q -->|"Events sharing exact identical timestamp"| SNP["Snapshot Window (Zero-duration batch)"]
```

| Window Type | Overlap? | Trigger Semantics | Example Fabric SQL (`GROUP BY`) | Typical Use Case |
| :--- | :---: | :--- | :--- | :--- |
| **Tumbling** | No | Every fixed interval $T$ | `TumblingWindow(second, 30)` | Non-overlapping 30s KPI counters & billing rollups |
| **Hopping** | Yes | Every hop interval $H$ over window size $W$ | `HoppingWindow(second, 60, 15)` | Moving averages ("rolling 60s error rate every 15s") |
| **Sliding** | Yes | On every event arrival or window exit | `SlidingWindow(minute, 5)` | Threshold alerting ("alert if 3+ failed logins within 5 min") |
| **Session** | Variable | Closes after inactivity timeout (optional max duration) | `SessionWindow(minute, 5, 30)` | User clickstream sessions & IoT device bursts |
| **Snapshot** | No | Groups rows with identical `TIMESTAMP BY` value | `System.Timestamp()` / `SnapshotWindow()` | Aggregating burst telemetry stamped at the exact same millisecond |

> **Exam Trap:** For **Eventstream** outputs routing to **Lakehouse Delta tables**, always check whether schema inference and `TIMESTAMP BY` event-time watermarks are configured so late events do not silently distort Tumbling/Session aggregates.

## 2. Ingestion & Transformation Decision Tree (`Dataflow Gen2` vs. `Data Pipeline` vs. `Notebook`)

| Criteria | **Dataflow Gen2** | **Data Pipeline (Fabric ADF)** | **Fabric Notebook (PySpark / T-SQL)** |
| :--- | :--- | :--- | :--- |
| **Primary Persona & UI** | Analysts / low-code **Power Query** visual transforms | Engineers orchestrating **control flow + high-speed Copy Activity** | Data engineers writing **PySpark, Spark SQL, or Scala** |
| **Best Workload** | `< 10–50 GB` messy Excel/CSV/SaaS connectors needing Power Query shaping | Orchestrating notebooks, loops (`ForEach`), `Copy` binary/Parquet ingestion (`100 GB–TB+`), event triggers | Complex joins, `MERGE` upserts, streaming (`Structured Streaming`), ML, **V-Order** tuning |
| **Staging & Cost Watchout** | Uses intermediate Lakehouse/Warehouse **Staging** by default for complex queries — disable staging when unnecessary to save CU | Minimal CU for metadata control flow; **Data Movement** scales by Intelligent Throughput Optimization | Runs on **Spark Starter Pools** (fast startup) or High-Concurrency sessions; watch **24h CU smoothing** on large executor autoscaling |
| **DP-700 Rule of Thumb** | Choose when question specifies *citizen developer / Power Query M / low-code transformation* | Choose when question specifies *orchestration, retry/conditional branching, high-throughput raw Copy Activity* | Choose when question specifies *complex transformations, programmatic Delta MERGE, PySpark/Spark SQL, or large-scale partitioning* |

## 3. Database Mirroring (Zero-ETL into OneLake)

**Fabric Mirroring** replicates transactional/warehouse operational databases continuously into **OneLake Delta** format without building custom Spark CDC pipelines:

- **Supported Sources (Exam Focus):** Azure SQL Database, Azure SQL Managed Instance, Azure Cosmos DB, Snowflake, PostgreSQL (Azure Database for PostgreSQL), and Open Mirroring (custom landing-zone CDC partner pattern).
- **How It Works:**
  1. Initial snapshot lands base Delta Parquet files in OneLake.
  2. Continuous change-feed / transaction-log reader replicates inserts, updates, and deletes in near real time (seconds to minutes) **with free Fabric Mirroring storage/compute quotas up to source capacity rules**.
  3. Downstream Power BI **Direct Lake** semantic models and Lakehouse SQL Analytics Endpoints query the mirrored Delta tables directly with zero manual ETL orchestration.
- **When NOT to Use Mirroring:** When you need complex multi-source Bronze-to-Silver schema unification, heavy PII tokenization before landing, or historical SCD2 snapshots not captured natively by the source mirror — use a **Data Pipeline + Notebook** or **Eventstream** instead.

## 4. DP-700 Governance & Security Checklist (`OLS` / `RLS` / `CLS` + OneLake)

| Security Layer | Scope & Enforcement Point | Exam Implementation Detail |
| :--- | :--- | :--- |
| **Workspace Roles** | Coarse control over workspace items (`Admin`, `Member`, `Contributor`, `Viewer`) | Grant **Viewer** only if users need read access to *all* workspace Lakehouses/Warehouses; prefer **Item-level sharing** (`Read`, `ReadData`, `ReadAll`) for least privilege |
| **OneLake Data Access Roles** | Folder/table-level RBAC directly on Lakehouse Delta folders | Replaces broad `ReadAll` so Spark/OneLake shortcut consumers only read authorized Bronze/Silver/Gold tables |
| **OLS (Object-Level Security)** | Hide entire **tables or columns** from unauthorized identities | Configured via Warehouse `DENY SELECT ON dbo.Salary` or Power BI Semantic Model **TMDL/Tabular OLS** roles |
| **RLS (Row-Level Security)** | Filter **rows** dynamically per caller identity (`USER_NAME()` / `USERPRINCIPALNAME()`) | Enforced via T-SQL `CREATE SECURITY POLICY` inline table-valued predicate in Warehouse/SQL Analytics Endpoint, or DAX filter expressions in Semantic Models |
| **CLS (Column-Level Security)** | Restrict **specific sensitive columns** (e.g., `ssn`, `salary`) while exposing remaining table columns | Enforced via `GRANT SELECT ON dbo.Employees (emp_id, dept)` or `DENY SELECT ON dbo.Employees (ssn) TO [Analysts]` in Fabric Warehouse / SQL Endpoint |
| **Dynamic Data Masking (DDM)** | Obfuscate sensitive values at query time (`MASKED WITH (FUNCTION = 'partial(...)')`) without breaking schema | Supported on Fabric Data Warehouse & SQL Analytics Endpoint; combine with CLS/RLS for strict compliance |

> **Critical Direct Lake Security Gotcha:** **Direct Lake** semantic models bypass SQL Analytics Endpoint RLS/CLS if configured with a fixed connection identity unless **SSO (Single Sign-On) + OneLake security / Semantic Model RLS** is explicitly enforced; otherwise, SQL Endpoint RLS forces Direct Lake to **fall back to DirectQuery**!

## Cross-Links

- [Azure & Fabric Track Home](README.md)
- [Databricks vs. Snowflake vs. Fabric](../../docs/databricks_vs_snowflake_vs_fabric.md)
- [OneLake Shortcuts & CU Smoothing Lab](labs/fabric_onelake_shortcuts_cu_lab/README.md)
