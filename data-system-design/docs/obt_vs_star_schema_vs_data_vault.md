# One Big Table (OBT) vs. Star Schema (SCD2) vs. Data Vault 2.0

> **Architectural Reality:** There is no universally "best" warehouse model. Choose **Data Vault 2.0** when regulatory lineage and parallel multi-source ingestion dominate, **Star Schema** for multi-fact conformed enterprise BI, and **One Big Table (OBT)** for low-latency columnar serving, ML feature flat-tables, and AI/Genie self-service.

## 1. Visual Structural Comparison

```mermaid
flowchart TB
    subgraph DV["Data Vault 2.0 (Raw Integration Layer)"]
        HUB["Hub (Business Keys)"] --- LNK["Link (Relationships)"]
        HUB --- SAT["Satellite (Historized Attributes)"]
    end
    subgraph STAR["Kimball Star Schema (Conformed Marts)"]
        FACT["Fact Table (Grain + Measures)"] --> DIM1["Dim Customer (SCD2)"]
        FACT --> DIM2["Dim Date / Product"]
    end
    subgraph OBT["One Big Table (Serving / AI / Columnar)"]
        WIDE["Wide Denormalized Table (Fact + Pre-Joined Dims)"]
    end
    DV -->|"Conformed Business Rules"| STAR
    STAR -->|"Materialized Wide Serving View / Table"| OBT
```

## 2. Benchmarked Comparison Matrix

| Dimension | One Big Table (OBT) | Star Schema (Kimball + SCD2) | Data Vault 2.0 (Hub / Link / Sat) |
| :--- | :--- | :--- | :--- |
| **Primary Optimization Goal** | Zero-join query speed & AI/BI simplicity | Conformed multi-fact grain accuracy & storage efficiency | Auditability, parallel loading, non-destructive schema agility |
| **Join Count at Query Time** | **0 joins** (fastest single-table scan) | **2–6 joins** (Fact to Dimensions) | **6–15+ joins** (unsuitable for direct BI querying) |
| **Storage Amplification (100M facts)** | **High (2.5x–6x)** pre-compression; columnar RLE/dictionary encoding compresses repeated dimension strings well (`1.3x–2.2x` on disk) | **Low (1.0x baseline)** — dimension attributes stored once | **Highest (2.0x–4.0x)** due to hash keys, load metadata, and split satellites |
| **SCD Type 2 / History Updates** | Expensive — updating one customer city rewrites affected fact Parquet/Delta files (mitigated by Deletion Vectors / Liquid Clustering) | **Clean & Cheap** — update 1 row in `DimCustomer`; Fact rows untouched | **Insert-Only Native** — append new Satellite row with `load_dts` and `hash_diff` |
| **Multi-Grain & Fan-Out Safety** | **High Risk** if mixing Header + Line-Item facts in one table (double-counting traps) | **Strong** — explicit fact grain + conformed dimensions prevent fan-out | **Strong** at integration layer via Links; requires Point-in-Time (`PIT`) & Bridge tables for marts |
| **Direct Lake / VertiPaq / BI** | Acceptable for simple single-subject marts; larger dictionary memory on wide fact strings | **Optimal** — VertiPaq star-schema joins are sub-millisecond and keep dictionaries tiny | **Poor** — must materialize into Star Schema or OBT first |
| **Databricks Genie / Text-to-SQL** | **Best out-of-the-box accuracy** (LLM writes single-table `WHERE`/`GROUP BY` without guessing join keys) | **Very Good** when FK constraints & column comments are well-documented | **Poor** unless wrapped behind curated semantic views / Gold marts |
| **Build & Maintenance Complexity** | Low (single pipeline step, easy backfill) | Medium (surrogate keys, late-arriving dims, SCD2 merges) | High (hash keys, PIT/Bridge tables, strict modeling standards) |

## 3. When to Choose Each Pattern

### Choose **One Big Table (OBT)** When:
- Serving a **single well-defined grain** (e.g., `order_line_events`, `web_sessions`) to columnar OLAP engines (`ClickHouse`, `DuckDB`, `BigQuery`), ML training sets, or **Databricks Genie** spaces.
- Dimension attributes rarely change retroactively (immutable event snapshots, e.g., price/tier *at time of purchase*).
- Compute/latency savings from eliminating distributed shuffle joins outweigh incremental storage cost.

### Choose **Star Schema (Kimball + SCD Type 2)** When:
- Multiple business processes share **conformed dimensions** (`Orders`, `Returns`, `Inventory`, `Budget` all slicing by `DimDate`, `DimProduct`, `DimCustomer`).
- Power BI **Direct Lake / Import (VertiPaq)** or enterprise semantic layers (`dbt MetricFlow`, Unity Catalog Metric Views) serve hundreds of governed reports.
- Slowly changing attributes (customer segment, territory hierarchy) require both *as-was* (historical) and *as-is* (current) reporting without rewriting multi-billion-row fact tables.

### Choose **Data Vault 2.0** When:
- Operating in **heavily regulated banking, insurance, or healthcare** environments requiring 100% non-destructive audit trails and multi-source provenance.
- 10+ upstream source systems feed the same core business entities (`Customer`, `Account`, `Contract`) asynchronously with differing arrival schedules and frequent source schema drift.
- Used strictly as the **Silver Integration Layer** feeding downstream **Gold Star Schemas / OBTs** (never expose raw Hubs/Links/Satellites directly to BI users).

## 4. Recommended Hybrid Medallion Pattern

1. **Bronze:** Raw immutable append-only ingestion (`JSON`/`Parquet`/CDC events).
2. **Silver:** Either **Star-ready cleansed entities** (typical modern teams) or **Data Vault 2.0** (regulated multi-ERP enterprises).
3. **Gold:** **Conformed Star Schema** as the system-of-record semantic layer, plus selectively materialized **OBT Gold tables/views** for high-concurrency OLAP dashboards, ML feature extraction, and Text-to-SQL / Genie spaces.

## Cross-Links

- [System Design Track Home](../README.md)
- [ClickHouse OLAP Internals & DuckDB Comparison](../../sql/docs/clickhouse_olap_internals_and_duckdb_comparison.md)
- [Databricks vs. Snowflake vs. Fabric](../../docs/databricks_vs_snowflake_vs_fabric.md)
