# ⚡ The PySpark Handbook

**Spark & Databricks Study** · [21 long videos, 136 worked questions and 21 recaps](../databricks/projects/video-study/README.md) · [PySpark Knowledge Base & 57 Shorts](knowledge_base/README.md)

**Heavy Spark workloads** · [Create and size a cluster](../databricks/projects/heavy-spark/README.md) · [Optimize and maintain production jobs](../databricks/projects/heavy-spark/operations.md) · [Sizing calculator](../databricks/projects/heavy-spark/size.py)

**Advanced Spark and Databricks** · [Investigate a 90% settlement overstatement](../databricks/projects/settlement-lab/README.md) · [78 timestamped video exercises](../databricks/projects/settlement-lab/sources.md)

**Related whiteboards** · [Driver, executors and lazy evaluation](../assets/whiteboards/spark_01_driver_executors_lazy_eval.webp) · [Partitions and narrow vs. wide transformations](../assets/whiteboards/spark_02_partitions_narrow_vs_wide.webp) · [Jobs, stages, tasks and skew](../assets/whiteboards/spark_03_jobs_stages_tasks_skew.webp) · [Joins, caching and persistence](../assets/whiteboards/spark_04_joins_caching_persist.webp) · [AQE, file formats and pruning](../assets/whiteboards/spark_05_aqe_file_formats_pruning.webp)

> **Navigation:** [Monorepo Hub](../README.md) · [80 Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [Spark & Databricks Study Knowledge Base](knowledge_base/README.md) · [All Visual Diagrams](../assets/whiteboards/README.md) · [Spark Experiments](experiments/README.md) · [Module Catalog](MODULES.md)

Find a PySpark pattern, inspect its source, and follow the matching performance or recovery guide. Start with the [module catalog](MODULES.md), [performance experiments](experiments/README.md), or [contributor guide](CONTRIBUTING.md).

### Quick Access: Interview Prep & Visual Diagrams

| Resource | Direct Links |
| :--- | :--- |
| **Tech Interview Prep** | [L1 Junior/Associate](interview/01_junior_and_associate_pyspark_engineer.md) · [L2 Mid-Level](interview/02_mid_level_data_engineer.md) · [L3 Senior Distributed](interview/03_senior_distributed_systems_engineer.md) · [**L4 Staff/Principal + Talking Points**](interview/04_staff_and_principal_spark_architect.md) · [50 Flashcards](interview/05_flashcards_deck_50.md) |
| **Visual Diagrams** | [Track Diagrams Catalog](docs/whiteboard_diagrams/README.md) · [Cluster Sizing & Waves](../assets/whiteboards/spark_cluster_sizing_waves_math.webp) · [Symptom-to-Fix Triage](../assets/whiteboards/spark_symptom_to_fix_triage_map.webp) · [Join Fan-Out & Idempotence](../assets/whiteboards/spark_join_fanout_and_idempotence.webp) · [Delta MERGE & DVs](../assets/whiteboards/delta_merge_write_amplification_dv.webp) · [Liquid Clustering vs Z-Order](../assets/whiteboards/delta_liquid_clustering_vs_zorder.webp) · [Auto Loader & Checkpoints](../assets/whiteboards/databricks_autoloader_checkpoints_schema.webp) · [Compute & Photon Matrix](../assets/whiteboards/databricks_compute_cost_photon_matrix.webp) |
| **Knowledge Base** | [**Spark & Databricks Study Spark & Databricks Knowledge Base**](knowledge_base/README.md) — 21 long-form lessons + 57 Shorts mental models, 16-symptom diagnostic field guide & 2 worked labs |

<a id="-goal-based-paths"></a>

## Topics Directory at a Glance

Start with the SQL-to-PySpark example if you already write SQL. For a performance problem, follow the [driver and executor memory runbook](reference/runbooks/01_driver_and_executor_oom_triage.md) and use the module examples to compare plans. The [roadmap](docs/ROADMAP.md) lists the full progression.

| Your Goal | Start Here | What You Master |
|---|---|---|
| **1. Core Foundations** | [`01_foundations/`](labs/01_foundations) | `SparkSession`, explicit schemas, `try_cast`, complex types (`ARRAY`/`STRUCT`/`MAP`), HOFs, window functions, joins, and the [SQL-to-PySpark Rosetta Stone](labs/01_foundations/033_sql_to_pyspark_rosetta_stone.py). |
| **2. Production ETL & Testing** | [`02_production_patterns/`](labs/02_production_patterns) | PyArrow Pandas UDFs, [`pytest` & `assertDataFrameEqual`](labs/02_production_patterns/012_pytest_and_assert_dataframe_equal_testing_patterns.py), multi-format ingestion, Medallion/SCD 1–4, Data Vault 2.0, and E2E domain pipelines. |
| **3. Performance, Skew & Streaming Triage** | [`03_performance_and_streaming/`](labs/03_performance_and_streaming) · [`runbooks/`](reference/runbooks) | Catalyst/AQE, two-phase skew salting, OOM triage, `BroadcastNestedLoopJoin` fixes, Structured Streaming watermarks, RocksDB state, and DLQ quarantine. |
| **4. Spark 3.5 → 4.0 Upgrade** | [`04_spark4_and_modern_api/`](labs/04_spark4_and_modern_api) | [Spark Connect](labs/04_spark4_and_modern_api/001_spark_connect_decoupled_client_architecture.py), [ANSI default gotchas](labs/04_spark4_and_modern_api/002_ansi_mode_default_and_spark35_to_40_migration_gotchas.py), [`VARIANT` shredding](labs/04_spark4_and_modern_api/003_variant_semi_structured_data_type_and_shredding.py), [Python Data Source API](labs/04_spark4_and_modern_api/004_python_data_source_api_custom_connectors.py), [Polymorphic UDTFs](labs/04_spark4_and_modern_api/005_polymorphic_python_udtfs_and_table_arguments.py), [SQL Pipe syntax](labs/04_spark4_and_modern_api/006_sql_pipe_syntax_and_parameterized_sql.py), and [structured JSON logging](labs/04_spark4_and_modern_api/007_structured_json_logging_and_observability.py). |
| **5. Lakehouse Formats** | [`05_lakehouse_formats/`](labs/05_lakehouse_formats) | Delta `_delta_log`, `MERGE INTO`, Time Travel, `VACUUM`, Liquid Clustering, CDF, and [Delta vs. Iceberg vs. Parquet](labs/05_lakehouse_formats/044_delta_vs_iceberg_vs_parquet_format_patterns.py). |
| **6. Multi-Cloud Adapters** | [`06_platform_adapters/`](labs/06_platform_adapters) | Isolated adapters for **Databricks** (Unity Catalog, Auto Loader, Photon, [DABs](labs/06_platform_adapters/databricks_asset_bundles/databricks.yml)), [**Microsoft Fabric OneLake**](labs/06_platform_adapters/096_microsoft_fabric_onelake_and_notebookutils_adapter.py), [**AWS EMR / Glue / S3A**](labs/06_platform_adapters/097_aws_emr_glue_catalog_and_s3_committer_adapter.py), [**GCP Dataproc / BigQuery**](labs/06_platform_adapters/098_gcp_dataproc_serverless_and_bigquery_connector.py), and [**Kubernetes / Volcano**](labs/06_platform_adapters/099_kubernetes_spark_operator_and_volcano_adapter.py). |
| **7. Design & Interview Practice** | [Sketch a Spark architecture](docs/whiteboard_diagrams/handbook_whiteboard_blueprints.md) · [Practice junior questions](interview/01_junior_and_associate_pyspark_engineer.md) · [Rehearse senior scenarios](interview/03_senior_distributed_systems_engineer.md) | Explain the plan, the failure mode, and the evidence you would inspect. |

---

<a id="-static-verification-zero-jvm"></a>

<details>
<summary>Quickstart — run static checks without a JVM</summary>

No Java, Spark runtime, or heavy notebook dependencies are required to validate this repository:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m compileall -q .
ruff check .
pytest tests/
```

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the code-only PR rules and the [organization Security Policy](https://github.com/santoshjammi29/data-engineering-handbook) for vulnerability disclosure.

</details>

## 🗺️ Level 1–4 Curriculum Roadmap

| Tier | Directory | Modules | Core Scope & Engineering Focus |
| :---: | :--- | :---: | :--- |
| **L1–L2** | [`01_foundations/`](labs/01_foundations) | `31` | DataFrame API, `try_cast`, nested types, HOFs, SQL windows, joins, SQL-to-PySpark Rosetta Stone |
| **L2–L3** | [`02_production_patterns/`](labs/02_production_patterns) | `30` | Arrow UDFs, `assertDataFrameEqual`, CSV/Parquet/Avro/JDBC ingestion, Medallion/SCD/Data Vault, E2E capstones |
| **L3–L4** | [`03_performance_and_streaming/`](labs/03_performance_and_streaming) | `21` | Catalyst, AQE, skew salting, bucketing, memory/OOM diagnostics, watermarks, stream-stream joins, DLQs |
| **L2–L3** | [`04_spark4_and_modern_api/`](labs/04_spark4_and_modern_api) | `7` | Spark Connect gRPC, ANSI default, `VARIANT`, Python Data Source API, Polymorphic UDTFs, SQL Pipe `\|>`, JSON logs |
| **L3** | [`05_lakehouse_formats/`](labs/05_lakehouse_formats) | `12` | Delta ACID transactions, `MERGE INTO`, Liquid Clustering, CDF, constraints, Delta vs. Iceberg vs. Parquet |
| **L3–L4** | [`06_platform_adapters/`](labs/06_platform_adapters) | `18` + DABs | Databricks UC/Auto Loader/Photon/DABs, Fabric OneLake, AWS EMR/Glue, GCP Dataproc/BQ, K8s Spark Operator |
| **L4** | [`architectures/`](reference/architectures) · [`runbooks/`](reference/runbooks) | `10` | 4 engine deep dives + 6 incident triage runbooks (OOM, spill, skew, RocksDB state, Delta OCC, Arrow GC) |

> Track personal mastery with interactive checkboxes in [`docs/ROADMAP.md`](docs/ROADMAP.md) and review the controlled vocabulary in [`docs/TAXONOMY.md`](../docs/shared/TAXONOMY.md).

---

## 🚨 Anti-Pattern Quick Reference

| ❌ Anti-Pattern | ✅ PySpark 4.0+ Fix | Blast Radius |
|---|---|---|
| `spark.sparkContext.*` or `.rdd.*` in pipeline logic | Use DataFrame APIs, `spark.conf`, `mapInPandas`, or `F.spark_partition_id()` | Fails immediately under **Spark Connect** (`PySparkNotImplementedError`) |
| Unchecked `.cast("int")` on dirty string inputs | Use `F.col("col").try_cast(T.IntegerType())` or `TRY_CAST(...)` | Crashes jobs in **Spark 4.0 ANSI default mode** (`spark.sql.ansi.enabled=true`) |
| Chaining 30+ `.withColumn()` calls in a loop | Batch via `df.withColumns({...})` or a single `.select(...)` | Exponential **Catalyst logical plan bloat** and driver OOM during planning |
| Row-by-row Python `@udf` over millions of rows | Native `F.*` expressions, HOFs (`transform`/`filter`), or Arrow `@pandas_udf` | **10x–100x slower** due to Py4J row serialization and broken Catalyst pushdown |
| `.collect()` / `.toPandas()` on unbounded tables | Aggregate/filter first, `.limit(n)`, or stream with `toLocalIterator` / Arrow | Instant **Driver OutOfMemoryError** and cluster crash |
| Join on skewed keys without skew mitigation | Enable AQE (`skewJoin.enabled=true`) or **two-phase key salting** | Single straggler task runs for hours while 99% of executors idle |
| Missing join condition / non-equi filter in `.join()` | Explicit equi-join key + range filter, or bounded window / bucketed join | Triggers **$O(M \times N)$ `BroadcastNestedLoopJoin`** Cartesian explosion |
| Stateful streaming without `withWatermark()` | Pair `withWatermark()` + RocksDB state store (`transformWithState` in 4.0+) | Unbounded state growth leading to **executor heap/disk exhaustion** |
| Hardcoding `dbutils` / cloud SDKs in Core ETL | Keep Core in `01_`–`05_`; isolate vendor hooks behind `06_platform_adapters/` | Locks pipelines to one vendor and blocks local/CI unit testing |

---

## 📚 Complete 119-Module Catalog

[Browse modules by directory](MODULES.md) or look up their paths in the [structured catalog](manifest.json). Reading examples requires no setup. Executing DataFrame examples requires a compatible Spark runtime. Run the [static checks](../.github/workflows/ci.yml) with Python alone.

## 🏗️ Architectures, Runbooks & Interview Prep

| Architectural Deep Dives (`L4`) | Production Incident Runbooks (`L4`) | 4-Tier Interview Guides |
|---|---|---|
| [01. Catalyst & Tungsten Engine](reference/architectures/01_catalyst_optimizer_and_tungsten_engine.md) | [01. Driver & Executor OOM Triage](reference/runbooks/01_driver_and_executor_oom_triage.md) | [Tier 1: Junior & Associate](interview/01_junior_and_associate_pyspark_engineer.md) |
| [02. Unified Memory & Spill](reference/architectures/02_spark_unified_memory_management_and_spill_mechanics.md) | [02. Shuffle Spill & Partition Sizing](reference/runbooks/02_shuffle_spill_and_partition_sizing.md) | [Tier 2: Mid-Level Data Engineer](interview/02_mid_level_data_engineer.md) |
| [03. Adaptive Query Execution (AQE)](reference/architectures/03_adaptive_query_execution_aqe_deep_dive.md) | [03. Data Skew & Two-Phase Salting](reference/runbooks/03_data_skew_and_two_phase_salting.md) | [Tier 3: Senior Distributed Systems](interview/03_senior_distributed_systems_engineer.md) |
| [04. Stateful Streaming & RocksDB](reference/architectures/04_structured_streaming_and_stateful_stream_processing.md) | [04. Streaming State Store & Watermarks](reference/runbooks/04_streaming_state_store_and_watermark_drops.md) | [Tier 4: Staff & Principal Architect](interview/04_staff_and_principal_spark_architect.md) |
| [157 Core Curriculum Topics](topics/README.md) | [05. Delta ACID Concurrency & OCC](reference/runbooks/05_delta_acid_concurrency_and_metadata_bottlenecks.md) | [50 Rapid-Fire Flashcards](interview/05_flashcards_deck_50.md) |
| [Taxonomy & Evidence Standards](../docs/shared/TAXONOMY.md) | [06. Pandas UDF Arrow & GC Pauses](reference/runbooks/06_pandas_udf_arrow_serialization_and_gc_pauses.md) | [Interactive Study Roadmap](docs/ROADMAP.md) |

---

## 🖼️ Whiteboard Architecture Blueprints

All **9 `.webp` architectural whiteboard blueprints** live in [`assets/whiteboards/`](../assets/whiteboards) with multi-persona breakdowns and failure modes in [`docs/whiteboard_diagrams/README.md`](docs/whiteboard_diagrams/README.md) and [`docs/whiteboard_diagrams/handbook_whiteboard_blueprints.md`](docs/whiteboard_diagrams/handbook_whiteboard_blueprints.md).

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/whiteboard_diagrams/README.md#spark-catalyst-photon-engine">
        <img src="../assets/whiteboards/catalyst_photon_engine.webp" alt="Catalyst Optimizer, AQE and Photon Engine" width="100%" />
      </a>
      <br><strong>Catalyst Optimizer, AQE &amp; Photon</strong> — Physical/logical optimization &amp; runtime re-planning.
    </td>
    <td width="50%" valign="top">
      <a href="docs/whiteboard_diagrams/README.md#spark-shuffle-memory-execution">
        <img src="../assets/whiteboards/spark_shuffle_memory_execution.webp" alt="Spark Memory Architecture and Shuffle Mechanics" width="100%" />
      </a>
      <br><strong>Unified Memory &amp; Shuffle Execution</strong> — Execution vs. storage pools &amp; Tungsten off-heap layout.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/whiteboard_diagrams/README.md#spark-data-skew-aqe-optimization">
        <img src="../assets/whiteboards/spark_data_skew_aqe_optimization.webp" alt="Spark Data Skew Remediation and AQE" width="100%" />
      </a>
      <br><strong>Data Skew &amp; AQE Optimization</strong> — Two-phase key salting &amp; adaptive partition splitting.
    </td>
    <td width="50%" valign="top">
      <a href="docs/whiteboard_diagrams/README.md#spark-streaming-state-store">
        <img src="../assets/whiteboards/spark_streaming_state_store.webp" alt="Structured Streaming State Store and Watermarking" width="100%" />
      </a>
      <br><strong>Streaming State Store &amp; Watermarking</strong> — RocksDB LSM state, eviction &amp; incremental checkpoints.
    </td>
  </tr>
</table>

---

## 🌐 Sister Repositories & Ecosystem

Part of the 14-repository **Modern Data Engineering Lakehouse Ecosystem** ([moderndataengineer.uk](https://moderndataengineer.uk)):

- **[The Databricks Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks)** — 105 Databricks recipes, Unity Catalog, Lakeflow & DABs
- **[Spark Experiments](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/pyspark/experiments)** — Empirical 1M+ row skew, salting & spill benchmarks
- **[The SQL Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql)** — Relational query engines, MPP & window internals
- **[Streaming Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/streaming)** — Kafka KRaft, Apache Flink & event-time pipelines
- **[DataOps & CI/CD Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd)** — GitOps, Airflow, DABs & automated data quality
- **[System Design Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design)** — Storage formats, CAP/PACELC & BCDR
- **[Interview Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/interview-preparation)** — Staff/Principal defense playbooks & 100 Spark data issues
- **[The Security Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/security)** — Zero-Trust lakehouse perimeters, OIDC & encryption

---

## 📜 License

Distributed under the **[MIT License](LICENSE)** — Maintained by [Santosh Jammi](https://github.com/santoshjammi29).

[Practice PYSPARK-033 with a local submission](docs/practice.md) · [Runtime compatibility](docs/audit/COMPATIBILITY_MATRIX.md)
