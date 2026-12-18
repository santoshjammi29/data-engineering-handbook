# 🏛️ Architecture 03: Automated Data Quality Gates & Write-Audit-Publish (WAP)

![Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](../../../assets/whiteboards/data_quality_wap_quarantine_architecture.webp)
> *Architectural Blueprint: [Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](../../docs/whiteboard_diagrams/README.md#data-quality-observability--write-audit-publish-wap-circuit-breaker-flow).*

![6 Delta Lake Optimization Techniques: Lakehouse Performance & Storage Hygiene](../../../assets/whiteboards/databricks_optimization_techniques_architecture.webp)
> *Architectural Blueprint: [6 Delta Lake Optimization Techniques: Lakehouse Performance & Storage Hygiene](../../docs/whiteboard_diagrams/README.md#6-delta-lake-optimization-techniques-lakehouse-performance--storage-hygiene).*

> **Domain**: Data Quality Engineering, Medallion Governance & Lakehouse Reliability  
> **Target Audience**: Senior Data Engineers, Analytics Architects, DataOps Leads  
> **Overview**: Fail-closed Write-Audit-Publish (WAP) promotion pipelines combining Delta Lake staging clones/branches, Great Expectations / Soda Core / DLT expectations, Databricks Lakehouse Monitoring, and automated Dead-Letter Quarantine routing.

---

## 1. End-to-End Write-Audit-Publish (WAP) Control Flow

Traditional ETL pipelines write directly into production Gold tables and run quality checks afterward—exposing downstream Power BI Direct Lake models and regulatory extracts to silent corruption during the gap. **WAP** enforces atomic isolation: new batches land in a **non-published staging table or branch**, pass multi-tier automated assertions, and promote atomically only on zero critical breaches.

```mermaid
flowchart TD
    subgraph WriteStage["1. WRITE: Isolated Staging Ingestion"]
        Bronze["Bronze Raw Ingestion<br/>(Auto Loader / ADF Copy)"]
        StagingWrite["Write Batch to Isolated Staging<br/>(prod_catalog.staging.orders_stage)"]
    end

    subgraph AuditStage["2. AUDIT: Automated<br/>Quality & Drift Gates"]
        SchemaCheck["Contract Gate: Schema, Types,<br/>and Non-Null Keys"]
        RuleEngine["Assertion Engine:<br/>Great Expectations / Soda / DLT"]
        LHMon["Lakehouse Monitoring:<br/>Distribution Drift and Null Ratio"]
        Breaker{"Circuit Breaker:<br/>Fatal Breach?"}
    end

    subgraph PublishStage["3. PUBLISH or QUARANTINE"]
        Quarantine["Isolate Corrupt Records to<br/>prod_catalog.quarantine.orders_dlq"]
        Alerting["Dispatch Azure Monitor / Teams /<br/>PagerDuty Alert with Batch ID"]
        AtomicSwap["Atomic Promote to Gold:<br/>MERGE / SHALLOW CLONE / Tag Swap"]
        DirectLake["Trigger Power BI Direct Lake<br/>Framing Refresh"]
    end

    Bronze --> StagingWrite --> SchemaCheck --> RuleEngine --> LHMon --> Breaker
    Breaker -->|"Pass: Zero Critical Errors"| AtomicSwap --> DirectLake
    Breaker -->|"Fail: Poison-Pill Batch or Drift"| Quarantine --> Alerting
```

---

## 2. Low-Level Mechanics & Operational Invariants

### Four-Tier Quality Gate Hierarchy
1. **Tier 1 — Structural Contract (Fail-Closed)**: Schema conformity, required primary keys (`NOT NULL`), valid ISO currency/country codes, and timestamp monotonicity.
2. **Tier 2 — Referential & Uniqueness Integrity**: Zero duplicate `(business_key, effective_ts)` rows and orphan foreign-key ratio below SLA ceiling (`< 0.1%`).
3. **Tier 3 — Statistical Distribution & Volume Guard**: Compare batch row counts and numerical quantiles (`amount`, `fx_rate`) against a 14-day same-weekday IQR / 3-sigma baseline.
4. **Tier 4 — Quarantine Replay Contract**: Every rejected record written to `quarantine.*` retains `batch_id`, `source_file`, `failed_rule`, `raw_payload`, and `ingested_at` so upstream fixes can replay idempotently without manual table surgery.

### Production Implementation: Lakehouse Monitoring Circuit Breaker in PySpark
```python
from pyspark.sql import functions as F
from pyspark.sql import SparkSession

def run_wap_circuit_breaker(spark: SparkSession, batch_id: str) -> None:
    """Audit staging orders batch and promote atomically to Gold only on pass."""
    staging_df = spark.read.table("prod_catalog.staging.orders_stage").filter(
        F.col("batch_id") == batch_id
    )

    total_rows = staging_df.count()
    if total_rows == 0:
        raise ValueError(f"Circuit Breaker Tripped: Zero rows found for batch_id={batch_id}")

    invalid_df = staging_df.filter(
        F.col("order_id").isNull() | (F.col("order_amount") < 0)
    ).withColumn("failed_rule", F.lit("non_null_order_id_and_positive_amount"))

    invalid_count = invalid_df.count()
    invalid_ratio = invalid_count / total_rows

    if invalid_ratio > 0.001:  # Strict 0.1% fatal ceiling
        invalid_df.write.mode("append").saveAsTable("prod_catalog.quarantine.orders_dlq")
        raise ValueError(
            f"Circuit Breaker Tripped! batch_id={batch_id}, "
            f"invalid_rows={invalid_count}/{total_rows} ({invalid_ratio:.4%})"
        )

    # Quarantine isolated minor bad rows (<0.1%) while promoting clean records atomically
    if invalid_count > 0:
        invalid_df.write.mode("append").saveAsTable("prod_catalog.quarantine.orders_dlq")

    clean_df = staging_df.filter(
        F.col("order_id").isNotNull() & (F.col("order_amount") >= 0)
    )
    clean_df.createOrReplaceTempView("clean_orders_batch")

    spark.sql("""
        MERGE INTO prod_catalog.gold.fact_orders AS target
        USING clean_orders_batch AS source
        ON target.order_id = source.order_id
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)
```

### Declarative Lakeflow / DLT Expectations Alternative
```python
import dlt
from pyspark.sql import functions as F

@dlt.table(name="gold_orders_validated", comment="WAP-enforced Gold orders table")
@dlt.expect_or_fail("valid_order_id", "order_id IS NOT NULL")
@dlt.expect_or_drop("positive_amount", "order_amount >= 0")
def gold_orders_validated():
    return dlt.read("silver_orders_stage").filter(F.col("currency").isin("EUR", "USD", "GBP"))
```

---

## 3. Trade-Offs & Production Hardening

| Architecture Dimension | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **Failure Policy** | Fail-Closed (`expect_or_fail`) on PKs | Delays Gold SLA during upstream outage | Clear quarantine DLQ workflow + automated consumer SLA alert |
| **Partial Bad Records** | Row-level quarantine (`< 0.1%` ceiling) | Complexity of replay pipeline | Standardized `quarantine.*` schema + automated replay notebook |
| **Table Promotion** | Delta `MERGE INTO` / `CLONE` swap | `CLONE` replaces whole table; `MERGE` handles incremental | Use `SHALLOW CLONE` for full snapshots, `MERGE` for CDC increments |
| **Compute Cost** | Single-pass aggregation for metrics | Separate `.count()` actions scan twice | Cache `staging_df` or compute counts in one `.agg()` pass |

---

## 4. Verification & Observability

- **Audit Trail**: Persist every WAP run's assertion pass/fail metrics (`batch_id`, `total_rows`, `quarantined_rows`, `null_rate`) to `prod_catalog.governance.dq_audit_log` and `system.lakehouse_monitoring`.
- **Zero-Leak Invariant**: Schedule continuous Gold reconciliation SQL assertions verifying `SELECT COUNT(*) FROM prod_catalog.gold.fact_orders WHERE order_id IS NULL` always equals `0`.
- **CI Regression Tests**: Run PySpark unit tests (`pytest`) in Azure Pipelines against synthetic poison-pill fixtures before merging expectation changes.
