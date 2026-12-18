# 🏛️ Architecture Blueprint: Enterprise Unified Lakehouse with Microsoft Fabric & Azure Databricks

![Microsoft Fabric Unified Architecture & OneLake](../../../assets/whiteboards/fabric_onelake_architecture.webp)
> *Architectural Blueprint: [Microsoft Fabric Unified Architecture & OneLake](../docs/whiteboard_diagrams/README.md#fabric-onelake-architecture). View full multi-persona breakdown and engine mechanisms in the master index.*

![Power BI Direct Lake Mode & VertiPaq Semantic Engine](../../../assets/whiteboards/powerbi_direct_lake_vertipaq.webp)
> *Architectural Blueprint: [Power BI Direct Lake Mode & VertiPaq Semantic Engine](../docs/whiteboard_diagrams/README.md#powerbi-direct-lake-vertipaq). View full multi-persona breakdown and engine mechanisms in the master index.*

![Microsoft Fabric OneLake Shortcuts & Direct Lake Mode](../../../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp)
> *Architectural Blueprint: [Microsoft Fabric OneLake Shortcuts & Direct Lake Mode](../docs/whiteboard_diagrams/README.md#fabric-onelake-direct-lake-architecture). View full multi-persona breakdown and engine mechanisms in the master index.*

A production-tested blueprint for architecting a multi-engine, enterprise-grade Lakehouse unifying **Microsoft Fabric OneLake**, **Azure Databricks with Unity Catalog**, and **Power BI Direct Lake mode**.

---

## 📑 Table of Contents
1. [Executive Summary & Problem Statement](#1-executive-summary--problem-statement)
2. [Target Architecture Diagram](#2-target-architecture-diagram)
3. [Data Flow & Medallion Lifecycle](#3-data-flow--medallion-lifecycle)
4. [5-Persona Operational Responsibility Model](#4-5-persona-operational-responsibility-model)
5. [Under-the-Hood Engine Mechanics](#5-under-the-hood-engine-mechanics)
6. [Production Triage & Incident Runbook](#6-production-triage--incident-runbook)

---

## 1. Executive Summary & Problem Statement

Modern enterprise data organizations struggle with fragmented architectures: separate copies of data for BI reporting, independent ETL compute clusters, divergent security policies, and high data movement egress costs.

This architecture establishes a **single unified Delta Lake storage foundation** accessible simultaneously by:
- **Azure Databricks** (heavy PySpark batch processing, complex ML, and streaming ETL).
- **Microsoft Fabric** (ad-hoc SQL queries, data warehousing, and business analyst pipelines).
- **Power BI** (sub-second semantic model reporting via **Direct Lake mode** with zero import caching).

---

## 2. Target Architecture Diagram

```mermaid
flowchart TD
    subgraph Ingestion_Sources["Enterprise Ingestion<br/>Sources"]
        direction TB
        ERP["SAP / Oracle ERP via CDC"]
        AppDB["Cosmos DB / Azure SQL"]
        Logs["Event Hubs / Kafka<br/>Streaming"]
    end

    subgraph Storage_Fabric["OneLake Universal Storage<br/>Layer (Delta Parquet<br/>Native)"]
        direction TB
        Bronze[("🥉 Bronze: Raw Source<br/>Fidelity")]
        Silver[("🥈 Silver: Cleaned,<br/>Conformed,<br/>Deduplicated")]
        Gold[("🥇 Gold: Star Schemas &<br/>Business Aggregations")]
    end

    Ingestion_Sources -->|"Databricks Auto<br/>Loader / ADF"| Bronze
    Bronze -->|"PySpark / Delta<br/>Live Tables"| Silver
    Silver -->|"dbt-core / Spark /<br/>Fabric"| Gold

    subgraph Compute_Engines["Multi-Engine Decoupled<br/>Compute"]
        direction TB
        ADB["Azure Databricks<br/>(Photon / Unity<br/>Catalog)"]
        FabricSpark["Fabric Spark & Data<br/>Engineering"]
        FabricWH["Fabric Data Warehouse<br/>(T-SQL Engine)"]
    end

    Gold <--> ADB
    Gold <--> FabricSpark
    Gold <--> FabricWH

    subgraph Consumption_Tier["Enterprise Consumption<br/>Tier"]
        direction TB
        DirectLake["Power BI Direct Lake<br/>Mode (Sub-second<br/>In-Memory)"]
        Copilot["Fabric Copilot &<br/>Generative AI"]
        DataSharing["Delta Sharing & B2B<br/>Clean Rooms"]
    end

    Gold --> DirectLake
    Gold --> Copilot
    Gold --> DataSharing
    Storage_Fabric ~~~ Compute_Engines ~~~ Consumption_Tier
```

---

## 3. Data Flow & Medallion Lifecycle

### 🥉 Bronze Tier (Raw Landing & Append-Only)
- **Ingestion**: Continuous streaming via Databricks Auto Loader (`cloudFiles`) or Azure Data Factory CDC.
- **Format**: Append-only Delta Lake with schema inference and evolution enabled.
- **Rescue Data**: Corrupt JSON rows quarantined automatically into `_rescued_data` column without crashing ingestion pipelines.

### 🥈 Silver Tier (Cleaned & Conformed)
- **Transformations**: Deduplication using watermark-based lookups, schema validation, datatype casting, and PII masking.
- **ACID Operations**: Idempotent `MERGE INTO` statement handling SCD Type 1 updates and SCD Type 2 historical tracking.
- **Liquid Clustering**: Partitioning optimized via Delta Lake Liquid Clustering (`CLUSTER BY (tenant_id, event_date)`).

### 🥇 Gold Tier (Business Star Schema)
- **Modeling**: Dimensional Kimball star schemas (Fact and Dimension tables).
- **Optimization**: Files compacted to 128MB–512MB Parquet chunks with **V-Order** enabled for blistering VertiPaq memory loading.

---

## 4. 5-Persona Operational Responsibility Model

| Role | Key Focus & Primary Responsibilities | Daily Tooling |
| :--- | :--- | :--- |
| **Lead Architect** | Overall platform topology, capacity sizing (F-SKU / DBU), Zero Trust landing zones, and cost governance. | Azure Portal, Cost Management, Bicep/Terraform |
| **Senior Data Engineer** | Medallion transformation pipelines, stream-batch joins, ACID merge logic, and Liquid Clustering. | Databricks Asset Bundles (DABs), VS Code, PySpark |
| **Data Engineer** | Source ingestion connectors, CDC change tracking, pipeline alerting, and unit testing. | Azure Data Factory, dbt-core, GitHub Actions |
| **Data Steward** | Centralized data cataloging, sensitivity labels, column masking, and regulatory compliance. | Microsoft Purview, Unity Catalog Metastore |
| **Business Analyst** | Direct Lake semantic modeling, executive dashboard design, DAX measures, and ad-hoc SQL querying. | Power BI Desktop, Fabric SQL Analytics Endpoint |

---

## 5. Under-the-Hood Engine Mechanics

### Direct Lake Mode Execution Flow
Unlike traditional Power BI modes that either import data into proprietary VertiPaq memory or submit slow `DirectQuery` SQL translations, **Direct Lake** reads Delta Parquet columns directly from OneLake into the VertiPaq cache on demand:

```mermaid
sequenceDiagram
    autonumber
    participant User as Business User<br/>(Power BI<br/>Visual)
    participant Engine as VertiPaq<br/>Analysis<br/>Services<br/>Engine
    participant OneLake as OneLake Delta<br/>Parquet Files

    User->>Engine: 1. Request visual slice<br/>(e.g.<br/>Sales by Region)
    Engine->>Engine: 2. Check in-memory column<br/>cache
    alt Column already resident in memory
        Engine-->>User: 3a. Return sub-second visual<br/>rendering
    else Column not loaded
        Engine->>OneLake: 3b. Read Delta Parquet<br/>column<br/>segment directly via V-Order
        OneLake-->>Engine: 4. Stream column into<br/>VertiPaq<br/>memory
        Engine-->>User: 5. Render visual in<br/>sub-second<br/>response
    end
```

---

## 6. Production Triage & Incident Runbook

### Incident 1: Direct Lake Falls Back to DirectQuery
- **Symptom**: Power BI report latency spikes from 300ms to 25 seconds; visual headers indicate fallback.
- **Root Cause**: The underlying table exceeded the F-SKU memory ceiling, or Row-Level Security (RLS) was applied at the Lakehouse level rather than inside the Semantic Model.
- **Remediation**:
  1. Remove high-cardinality decimal strings from Gold views.
  2. Implement semantic model incremental refresh partitions.
  3. Ensure RLS is defined inside the Power BI model definitions.

### Incident 2: Delta Lake Concurrent Write Conflicts (`ConcurrentModificationException`)
- **Symptom**: Scheduled streaming job fails during `MERGE INTO` operation with a concurrent write conflict.
- **Root Cause**: Multiple simultaneous Spark jobs or ADF pipelines writing to overlapping partition predicates.
- **Remediation**:
  1. Migrate from static partitioning to **Delta Liquid Clustering** (`CLUSTER BY`).
  2. Tighten the `MERGE` condition filter with deterministic partition pruning predicates.
  3. Enable Delta Lake conflict mitigation:
     ```python
     spark.conf.set("spark.databricks.delta.writeParallelStagingFiles", "true")
     ```

---

[← Back to Main Cheat Sheet](../README.md)

---

## 4. Fabric Real-Time Intelligence (Eventhouse) & Direct Lake VertiPaq Acceleration

Microsoft Fabric integrates **Real-Time Intelligence (Eventhouse)** with **Direct Lake mode**, enabling sub-second query latency directly over raw streaming Delta Parquet without traditional import refreshes.

```mermaid
flowchart TB
    subgraph IngestPlane["Streaming & Operational<br/>Feeds"]
        IoT["IoT Telemetry / Event<br/>Hubs"]
        CDC["Azure Cosmos DB Change<br/>Feed"]
    end

    subgraph EventhouseEngine["Fabric Real-Time<br/>Intelligence (KQL<br/>Eventhouse)"]
        Shards["High-Throughput<br/>Ingestion Shards"]
        DeltaSync["Automatic Background<br/>Delta Sync<br/>Daemon"]
    end

    subgraph OneLakeStore["OneLake Central Lakehouse"]
        DeltaParquet["Delta Parquet with<br/>V-Order Layout"]
    end

    subgraph DirectLakeBI["Power BI Direct Lake<br/>Semantic Engine"]
        VertiPaq["VertiPaq Columnar Memory<br/>Paging<br/>(&lt; 200ms DAX)"]
        Copilot["Fabric Copilot<br/>Conversational<br/>Exploration"]
    end

    IngestPlane --> Shards --> DeltaSync --> DeltaParquet --> VertiPaq --> Copilot
```

### Production Implementation: Fabric KQL Querying & Direct Lake Integration
```kusto
// Kusto Query Language (KQL) streaming analytics in Fabric Eventhouse
TelemetryLogs
| where Timestamp >= ago(15m)
| where SeverityLevel == "CRITICAL"
| summarize ErrorCount = count(), P99Latency = percentile(LatencyMs, 99) by ServiceName
| order by ErrorCount desc
```

### Key Real-Time Invariants:
- **Zero ETL Data Duplication**: Eventhouse automatically materializes incoming streaming logs as standardized Delta Parquet in OneLake.
- **V-Order Memory Paging**: Delta Parquet files are organized with Microsoft V-Order sorting, enabling VertiPaq to map files directly into memory without transcoding.
