# ⚡ DataEngineerWiki Spark & Databricks Knowledge Base

> **Navigation:** [PySpark Handbook](../README.md) · [Monorepo Hub](../../README.md) · [All Visual Whiteboards](../../assets/whiteboards/README.md) · [Runbooks](../reference/runbooks/01_driver_and_executor_oom_triage.md) · [Architectures](../reference/architectures/01_catalyst_optimizer_and_tungsten_engine.md)

A structured, production-focused knowledge base synthesized from all **78 `@DataEngineerWiki` videos** (**21 long-form lessons** + **57 Shorts**) plus the companion *Visual Field Guide* and *Engineering Workbook*. Every guide follows one discipline: **Symptom → Spark UI / Delta Metric → Root Mechanism → Targeted Fix → Mathematical Proof**.

---

## 🗺️ Knowledge Base Map

| Guide | What You Master | Primary Visual Diagrams |
| :--- | :--- | :--- |
| [**01. Spark Execution & Cluster Sizing**](01_spark_execution_and_cluster_sizing.md) | Lazy evaluation, driver vs. executor slots, partitions/tasks/files, wave math, narrow sink bottlenecks, Classic vs. Serverless vs. SQL Warehouse, Photon break-even | [Cluster Sizing & Waves](../../assets/whiteboards/spark_cluster_sizing_waves_math.webp) · [Compute & Photon Matrix](../../assets/whiteboards/databricks_compute_cost_photon_matrix.webp) |
| [**02. Performance, Skew, Memory & Joins**](02_performance_skew_memory_and_joins.md) | 5-level tuning loop, data skew & two-phase salting traps, unified memory & spill, driver vs. executor OOM, Broadcast vs. Sort-Merge, SCD2 join fan-out & `DISTINCT` traps | [Symptom-to-Fix Triage](../../assets/whiteboards/spark_symptom_to_fix_triage_map.webp) · [Join Fan-Out & Idempotence](../../assets/whiteboards/spark_join_fanout_and_idempotence.webp) · [Skew & AQE](../../assets/whiteboards/spark_data_skew_aqe_optimization.webp) |
| [**03. Delta Lake, MERGE & Layout Optimization**](03_delta_lake_merge_and_layout_optimization.md) | `_delta_log` ACID & OCC, MERGE write amplification vs. Deletion Vectors, Time Travel / `RESTORE` / `VACUUM` 7-day trap, Liquid Clustering vs. Z-Ordering vs. Partitioning | [Delta MERGE & DVs](../../assets/whiteboards/delta_merge_write_amplification_dv.webp) · [Liquid Clustering vs Z-Order](../../assets/whiteboards/delta_liquid_clustering_vs_zorder.webp) · [Delta Mechanism](../../assets/whiteboards/delta_lake_mechanism.webp) |
| [**04. Production Pipelines, Streaming & Governance**](04_production_pipelines_streaming_and_governance.md) | Medallion rebuild contracts, Auto Loader (`cloud_files_state`, file events, schema evolution, `AvailableNow`), Lakeflow SDP vs. Jobs, Unity Catalog 3-level grants, Managed vs. External, DABs CI/CD | [Auto Loader & Checkpoints](../../assets/whiteboards/databricks_autoloader_checkpoints_schema.webp) · [Medallion](../../assets/whiteboards/databricks_medallion_architecture.webp) · [Unity Catalog](../../assets/whiteboards/unity_catalog_architecture.webp) |
| [**05. 57 Shorts: Mental Models & Senior Traps**](05_shorts_mental_models_and_traps.md) | Complete categorized compendium of all 57 Shorts — exact junior reflex vs. senior mechanism across Execution, Joins, Delta, Streaming, Compute, Data Quality & Career | [Join Decision Tree](../../assets/whiteboards/spark_join_decision_tree.webp) |
| [**06. Symptom-to-Fix Diagnostic Field Guide**](06_symptom_to_fix_diagnostic_field_guide.md) | 16 production incident playbooks (confirm cause → fix → back-of-the-envelope math → verify) + 2 worked labs (800 GB heavy stage sizing & settlement reconciliation) | [Symptom-to-Fix Triage](../../assets/whiteboards/spark_symptom_to_fix_triage_map.webp) · [Memory & Spill](../../assets/whiteboards/spark_memory_management_spill_diagram.webp) |

---

## 🖼️ Quick-Reference Visual Gallery

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="01_spark_execution_and_cluster_sizing.md">
        <img src="../../assets/whiteboards/spark_cluster_sizing_waves_math.webp" alt="Spark Cluster Sizing and Wave Math" width="100%" />
      </a>
      <br><strong>Cluster Sizing &amp; Wave Math</strong> — Driver vs. worker slots, 800 GB shuffle sizing, and narrow JDBC sink bottlenecks.
    </td>
    <td width="50%" valign="top">
      <a href="06_symptom_to_fix_diagnostic_field_guide.md">
        <img src="../../assets/whiteboards/spark_symptom_to_fix_triage_map.webp" alt="Spark Symptom-to-Fix Triage Map" width="100%" />
      </a>
      <br><strong>Symptom-to-Fix Triage Map</strong> — Branching diagnostic gate from Spark UI evidence to root cause and fix.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="02_performance_skew_memory_and_joins.md">
        <img src="../../assets/whiteboards/spark_join_fanout_and_idempotence.webp" alt="Join Fan-Out and Idempotent Replay" width="100%" />
      </a>
      <br><strong>Join Fan-Out &amp; Idempotent Replay</strong> — SCD Type 2 doubling vs. as-of interval joins, and retry-safe MERGE.
    </td>
    <td width="50%" valign="top">
      <a href="03_delta_lake_merge_and_layout_optimization.md">
        <img src="../../assets/whiteboards/delta_merge_write_amplification_dv.webp" alt="Delta MERGE Write Amplification vs Deletion Vectors" width="100%" />
      </a>
      <br><strong>Delta MERGE: Write Amplification vs. DVs</strong> — Wide vs. narrow file search and Copy-on-Write vs. Deletion Vectors.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="03_delta_lake_merge_and_layout_optimization.md">
        <img src="../../assets/whiteboards/delta_liquid_clustering_vs_zorder.webp" alt="Liquid Clustering vs Z-Ordering vs Partitioning" width="100%" />
      </a>
      <br><strong>Liquid Clustering vs. Z-Ordering</strong> — File skipping mechanics, 4 migration questions, and payback math.
    </td>
    <td width="50%" valign="top">
      <a href="04_production_pipelines_streaming_and_governance.md">
        <img src="../../assets/whiteboards/databricks_autoloader_checkpoints_schema.webp" alt="Auto Loader Discovery, Checkpoints and Schema Evolution" width="100%" />
      </a>
      <br><strong>Auto Loader, Checkpoints &amp; Schema Evolution</strong> — File events vs. listing, RocksDB state, and `_rescued_data` quarantine.
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <a href="01_spark_execution_and_cluster_sizing.md">
        <img src="../../assets/whiteboards/databricks_compute_cost_photon_matrix.webp" alt="Databricks Compute Tiers and Photon Cost Break-Even" width="100%" />
      </a>
      <br><strong>Compute Tiers &amp; Photon Cost Break-Even</strong> — Classic vs. Serverless vs. SQL Warehouse routing, idle tails, and Photon +25% rate / −20% runtime math.
    </td>
  </tr>
</table>

---

## 📅 4-Week Mastery Study Plan (45 Min / Day)

| Week | Focus | Core Guides & Lessons | Weekly Proof Deliverable |
| :---: | :--- | :--- | :--- |
| **Week 1** | **Follow the Execution** | [01. Execution & Sizing](01_spark_execution_and_cluster_sizing.md) · [02. Skew & Memory](02_performance_skew_memory_and_joins.md) | Draw the driver, executors, tasks, and exchanges for one production action from memory. |
| **Week 2** | **Size & Tune Compute** | [01. Compute & Photon](01_spark_execution_and_cluster_sizing.md) · [06. Lab 1: Sizing](06_symptom_to_fix_diagnostic_field_guide.md#lab-1-size-a-heavy-spark-stage) | Defend a worker count, shuffle partition count, and Photon ROI calculation on a real workload. |
| **Week 3** | **Delta Tables & Layout** | [03. Delta, MERGE & Layout](03_delta_lake_merge_and_layout_optimization.md) · [06. Lab 2: Settlement](06_symptom_to_fix_diagnostic_field_guide.md#lab-2-reconcile-a-settlement) | Explain which files are live at version N, prove a replay is idempotent, and calculate layout payback. |
| **Week 4** | **Operate Production Pipelines** | [04. Pipelines & Governance](04_production_pipelines_streaming_and_governance.md) · [05. 57 Shorts](05_shorts_mental_models_and_traps.md) | Rehearse a failed run recovery, trace a UC permission error, and answer all 4 follow-up tiers. |

---

## 📺 Source Catalog: 21 Long-Form Lessons (`@DataEngineerWiki`)

| # | Lesson | Video | Mapped Guide |
| :---: | :--- | :--- | :--- |
| 01 | How to Size a Databricks Cluster, Step by Step | [Watch](https://www.youtube.com/watch?v=5xNgwP0VC1w) | [01](01_spark_execution_and_cluster_sizing.md) |
| 02 | What Is Data Skew in Spark? Why One Task Never Finishes | [Watch](https://www.youtube.com/watch?v=z4DnZqdC_3E) | [02](02_performance_skew_memory_and_joins.md) |
| 03 | Lakeflow Pipelines (DLT) vs Spark Jobs: Which One on Databricks? | [Watch](https://www.youtube.com/watch?v=Ug1ywvx5j1w) | [04](04_production_pipelines_streaming_and_governance.md) |
| 04 | How to Deploy Databricks Jobs With Asset Bundles | [Watch](https://www.youtube.com/watch?v=Le8J5AicSs4) | [04](04_production_pipelines_streaming_and_governance.md) |
| 05 | Delta Lake MERGE, Clearly Explained: Upserts on Databricks | [Watch](https://www.youtube.com/watch?v=-VuzGY8BvHk) | [03](03_delta_lake_merge_and_layout_optimization.md) |
| 06 | How I Would Learn Spark Performance Tuning If I Started Over | [Watch](https://www.youtube.com/watch?v=43697ifE3zE) | [02](02_performance_skew_memory_and_joins.md) |
| 07 | How to Cut Your Databricks Compute Costs | [Watch](https://www.youtube.com/watch?v=PK0vrcPT2MY) | [01](01_spark_execution_and_cluster_sizing.md) |
| 08 | Why Does Your Spark Job Run Out of Memory? Follow One Partition | [Watch](https://www.youtube.com/watch?v=CumxIHRt5sw) | [02](02_performance_skew_memory_and_joins.md) |
| 09 | What Is Delta Lake? Why Parquet Files Alone Weren't Enough | [Watch](https://www.youtube.com/watch?v=GLtWmy1KoqY) | [03](03_delta_lake_merge_and_layout_optimization.md) |
| 10 | Managed vs External Tables in Unity Catalog | [Watch](https://www.youtube.com/watch?v=fT35zzmMI5U) | [04](04_production_pipelines_streaming_and_governance.md) |
| 11 | How I Would Learn PySpark for Databricks If I Started Over | [Watch](https://www.youtube.com/watch?v=kOCZOoKD4b4) | [01](01_spark_execution_and_cluster_sizing.md) |
| 12 | 10 Databricks Data Engineer Interview Questions, Answered | [Watch](https://www.youtube.com/watch?v=PoL1tfXL-Nw) | [06](06_symptom_to_fix_diagnostic_field_guide.md) |
| 13 | Job vs All-Purpose vs Serverless Compute on Databricks | [Watch](https://www.youtube.com/watch?v=Rm_Nd3hZHcY) | [01](01_spark_execution_and_cluster_sizing.md) |
| 14 | What Is Medallion Architecture? Bronze, Silver, Gold on Databricks | [Watch](https://www.youtube.com/watch?v=NIoO7j8gyds) | [04](04_production_pipelines_streaming_and_governance.md) |
| 15 | Delta Lake Time Travel Explained in 10 Minutes | [Watch](https://www.youtube.com/watch?v=uxjd3udTRgM) | [03](03_delta_lake_merge_and_layout_optimization.md) |
| 16 | Unity Catalog Objects Explained: Why GRANT SELECT Isn't Enough | [Watch](https://www.youtube.com/watch?v=fw5TxRxmfBE) | [04](04_production_pipelines_streaming_and_governance.md) |
| 17 | Auto Loader, Clearly Explained: How Databricks Finds New Files | [Watch](https://www.youtube.com/watch?v=wKVdAOyzWHQ) | [04](04_production_pipelines_streaming_and_governance.md) |
| 18 | How I Would Learn Databricks If I Started Over Today | [Watch](https://www.youtube.com/watch?v=yC4NsccYbb4) | [01](01_spark_execution_and_cluster_sizing.md) |
| 19 | Spark Partitions, Clearly Explained: Files, Tasks and Cores | [Watch](https://www.youtube.com/watch?v=HmN0BJffB2k) | [01](01_spark_execution_and_cluster_sizing.md) |
| 20 | Liquid Clustering on Databricks: how Delta stops reading every file | [Watch](https://www.youtube.com/watch?v=QWiEq684An0) | [03](03_delta_lake_merge_and_layout_optimization.md) |
| 21 | Liquid Clustering vs Z-Ordering: 4 questions that decide | [Watch](https://www.youtube.com/watch?v=sp-5ku4AqtU) | [03](03_delta_lake_merge_and_layout_optimization.md) |

All **57 Shorts** are indexed with exact URLs and senior takeaways in [05. 57 Shorts: Mental Models & Senior Traps](05_shorts_mental_models_and_traps.md).
