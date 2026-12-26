# Visual Architecture Whiteboards Gallery (107 Canonical Diagrams)

> **Back to Hub:** [`../../README.md`](../../README.md) · **Master Interview Bank:** [`../../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](../../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)  
> All deduplicated high-resolution `1376×768` (16:9) `.webp` engineering whiteboards live in this single root directory and are linked via relative paths across all 6 tracks.

---

<a id="1-databricks-delta-lake--lakehouse"></a>

## 1. Databricks, Delta Lake & Lakehouse (17)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Databricks Ecosystem Landscape** | [`databricks_ecosystem_landscape.webp`](databricks_ecosystem_landscape.webp) | [Databricks](../../databricks/README.md) |
| **Databricks Medallion Architecture** | [`databricks_medallion_architecture.webp`](databricks_medallion_architecture.webp) | [Databricks](../../databricks/README.md) |
| **Delta Lake Transaction Log & Mechanism** | [`delta_lake_mechanism.webp`](delta_lake_mechanism.webp) | [Databricks](../../databricks/README.md) |
| **Lakeflow Declarative Pipelines (DLT)** | [`databricks_dlt_pipeline.webp`](databricks_dlt_pipeline.webp) | [Databricks](../../databricks/README.md) |
| **Auto Loader & Lakehouse Ingestion** | [`lakehouse_ingestion_autoloader_architecture.webp`](lakehouse_ingestion_autoloader_architecture.webp) | [Databricks](../../databricks/README.md) |
| **Unity Catalog Governance Architecture** | [`unity_catalog_architecture.webp`](unity_catalog_architecture.webp) | [Databricks](../../databricks/README.md) |
| **Databricks Optimization Techniques** | [`databricks_optimization_techniques_architecture.webp`](databricks_optimization_techniques_architecture.webp) | [Databricks](../../databricks/README.md) |
| **Table Maintenance, Compaction & VACUUM** | [`table_maintenance_compaction_vacuum_architecture.webp`](table_maintenance_compaction_vacuum_architecture.webp) | [Databricks](../../databricks/README.md) |
| **Databricks Asset Bundles (DABs) DevOps** | [`databricks_dabs_devops_pipeline.webp`](databricks_dabs_devops_pipeline.webp) | [Databricks](../../databricks/README.md) |
| **Lakehouse CI/CD Promotion Lifecycle** | [`lakehouse_cicd_promotion_lifecycle_architecture.webp`](lakehouse_cicd_promotion_lifecycle_architecture.webp) | [DataOps CI/CD](../../dataops-cicd/README.md) |
| **Lakehouse FinOps & Cost Optimization** | [`lakehouse_finops_cost_optimization.webp`](lakehouse_finops_cost_optimization.webp) | [Databricks](../../databricks/README.md) |
| **Lakehouse ACID Concurrency Control** | [`lakehouse_acid_concurrency.webp`](lakehouse_acid_concurrency.webp) | [System Design](../../data-system-design/README.md) |
| **Banking Risk, ALM & BCBS 239 Lakehouse** | [`banking_risk_alm_bcbs239_architecture.webp`](banking_risk_alm_bcbs239_architecture.webp) | [Banking Risk](../../databricks/projects/banking-risk/README.md) |
| **Auto Loader Checkpoints & Schema Evolution** | [`databricks_autoloader_checkpoints_schema.webp`](databricks_autoloader_checkpoints_schema.webp) | [PySpark KB](../../pyspark/knowledge_base/04_production_pipelines_streaming_and_governance.md) |
| **Databricks Compute Cost & Photon Break-Even Matrix** | [`databricks_compute_cost_photon_matrix.webp`](databricks_compute_cost_photon_matrix.webp) | [PySpark KB](../../pyspark/knowledge_base/01_spark_execution_and_cluster_sizing.md) |
| **Delta Liquid Clustering vs. Z-Ordering & Partitioning** | [`delta_liquid_clustering_vs_zorder.webp`](delta_liquid_clustering_vs_zorder.webp) | [PySpark KB](../../pyspark/knowledge_base/03_delta_lake_merge_and_layout_optimization.md) |
| **Delta MERGE Write Amplification & Deletion Vectors** | [`delta_merge_write_amplification_dv.webp`](delta_merge_write_amplification_dv.webp) | [PySpark KB](../../pyspark/knowledge_base/03_delta_lake_merge_and_layout_optimization.md) |

---

<a id="2-pyspark-catalyst-aqe--compute-internals"></a>

## 2. PySpark, Catalyst, AQE & Compute Internals (18)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Catalyst Optimizer & Photon Engine** | [`catalyst_photon_engine.webp`](catalyst_photon_engine.webp) | [PySpark](../../pyspark/README.md) |
| **Photon Vectorized Engine vs. JVM** | [`photon_engine_vs_jvm.webp`](photon_engine_vs_jvm.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Adaptive Query Execution (AQE)** | [`spark_aqe_architecture_diagram.webp`](spark_aqe_architecture_diagram.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Data Skew & AQE Optimization** | [`spark_data_skew_aqe_optimization.webp`](spark_data_skew_aqe_optimization.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Join Strategy Decision Tree** | [`spark_join_decision_tree.webp`](spark_join_decision_tree.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Memory Management & Shuffle Spill** | [`spark_memory_management_spill_diagram.webp`](spark_memory_management_spill_diagram.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Shuffle & Memory Execution** | [`spark_shuffle_memory_execution.webp`](spark_shuffle_memory_execution.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Broadcast Variables & Accumulators** | [`spark_broadcast_accumulators.webp`](spark_broadcast_accumulators.webp) | [PySpark](../../pyspark/README.md) |
| **Spark SaveMode Semantics & Pitfalls** | [`spark_savemode_architecture_diagram.webp`](spark_savemode_architecture_diagram.webp) | [PySpark](../../pyspark/README.md) |
| **Python, Apache Arrow & Polars Architecture** | [`python_arrow_polars_architecture.webp`](python_arrow_polars_architecture.webp) | [PySpark](../../pyspark/README.md) |
| **Driver, executors and lazy evaluation** | [`spark_01_driver_executors_lazy_eval.webp`](spark_01_driver_executors_lazy_eval.webp) | [PySpark](../../pyspark/README.md) |
| **Partitions and narrow vs. wide transformations** | [`spark_02_partitions_narrow_vs_wide.webp`](spark_02_partitions_narrow_vs_wide.webp) | [PySpark](../../pyspark/README.md) |
| **Jobs, stages, tasks and skew** | [`spark_03_jobs_stages_tasks_skew.webp`](spark_03_jobs_stages_tasks_skew.webp) | [PySpark](../../pyspark/README.md) |
| **Joins, caching and persistence** | [`spark_04_joins_caching_persist.webp`](spark_04_joins_caching_persist.webp) | [PySpark](../../pyspark/README.md) |
| **AQE, file formats and pruning** | [`spark_05_aqe_file_formats_pruning.webp`](spark_05_aqe_file_formats_pruning.webp) | [PySpark](../../pyspark/README.md) |
| **Spark Cluster Sizing & Execution Waves Math** | [`spark_cluster_sizing_waves_math.webp`](spark_cluster_sizing_waves_math.webp) | [Heavy Spark Lab](../../databricks/projects/heavy-spark/README.md) · [PySpark KB](../../pyspark/knowledge_base/01_spark_execution_and_cluster_sizing.md) |
| **Spark Join Fan-Out & Pipeline Idempotence** | [`spark_join_fanout_and_idempotence.webp`](spark_join_fanout_and_idempotence.webp) | [Settlement Lab](../../databricks/projects/settlement-lab/README.md) · [PySpark KB](../../pyspark/knowledge_base/02_performance_skew_memory_and_joins.md) |
| **Spark Symptom-to-Fix Diagnostic Triage Map** | [`spark_symptom_to_fix_triage_map.webp`](spark_symptom_to_fix_triage_map.webp) | [PySpark KB](../../pyspark/knowledge_base/06_symptom_to_fix_diagnostic_field_guide.md) |

---

## 3. SQL, Snowflake, dbt & Data Modeling (20)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **SQL Server Query Engine Optimization** | [`sql_server_query_engine_optimization.webp`](sql_server_query_engine_optimization.webp) | [SQL](../../sql/README.md) |
| **Azure SQL Deployment Models & Service Tiers** | [`azure_sql_service_tiers_architecture.webp`](azure_sql_service_tiers_architecture.webp) | [SQL](../../sql/README.md) · [Azure Reference](../../databricks/azure-reference/README.md) |
| **Azure SQL HA/DR, Auto-Failover Groups & CAP** | [`azure_sql_hadr_geo_replication_cap.webp`](azure_sql_hadr_geo_replication_cap.webp) | [SQL](../../sql/README.md) · [System Design](../../data-system-design/README.md) |
| **CAP & PACELC Theorem: SQL Trade-Offs** | [`cap_pacelc_sql_distributed_tradeoffs.webp`](cap_pacelc_sql_distributed_tradeoffs.webp) | [System Design](../../data-system-design/README.md) · [SQL](../../sql/README.md) |
| **T-SQL Isolation Levels, Locking & MVCC** | [`tsql_isolation_levels_mvcc_locking.webp`](tsql_isolation_levels_mvcc_locking.webp) | [SQL](../../sql/README.md) |
| **T-SQL Blocking Chains & Deadlock Triage** | [`tsql_deadlocks_blocking_triage_map.webp`](tsql_deadlocks_blocking_triage_map.webp) | [SQL](../../sql/README.md) |
| **T-SQL Indexing Internals & SARGability** | [`tsql_indexing_internals_sargability.webp`](tsql_indexing_internals_sargability.webp) | [SQL](../../sql/README.md) |
| **T-SQL Parameter Sniffing & Azure SQL IQP** | [`tsql_parameter_sniffing_plan_cache_iqp.webp`](tsql_parameter_sniffing_plan_cache_iqp.webp) | [SQL](../../sql/README.md) |
| **T-SQL Physical Joins, Memory Grants & TempDB** | [`tsql_query_tuning_joins_tempdb_spills.webp`](tsql_query_tuning_joins_tempdb_spills.webp) | [SQL](../../sql/README.md) |
| **Azure SQL Zero-Trust Security & Ledger** | [`azure_sql_security_zero_trust_governance.webp`](azure_sql_security_zero_trust_governance.webp) | [Security](../../dataops-cicd/security/README.md) · [SQL](../../sql/README.md) |
| **Tough T-SQL & Azure SQL Interview Patterns** | [`tsql_architect_interview_patterns_cheatsheet.webp`](tsql_architect_interview_patterns_cheatsheet.webp) | [SQL](../../sql/README.md) · [Interview Prep](../../data-system-design/interview-preparation/README.md) |
| **dbt Analytics Engineering DAG** | [`dbt_analytics_engineering_dag.webp`](dbt_analytics_engineering_dag.webp) | [dbt](../../sql/dbt/README.md) |
| **SCD Types in the Lakehouse (Type 1–6)** | [`scd_types_lakehouse.webp`](scd_types_lakehouse.webp) | [SQL](../../sql/README.md) · [dbt](../../sql/dbt/README.md) |
| **Kimball Dimensional Star Schema** | [`kimball_dimensional_star_schema.webp`](kimball_dimensional_star_schema.webp) | [System Design](../../data-system-design/README.md) |
| **Data Vault 2.0 Enterprise Architecture** | [`data_vault_enterprise_architecture.webp`](data_vault_enterprise_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Power BI DAX Engine & Evaluation Context** | [`powerbi_dax_engine_context.webp`](powerbi_dax_engine_context.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Power BI Direct Lake & VertiPaq Engine** | [`powerbi_direct_lake_vertipaq.webp`](powerbi_direct_lake_vertipaq.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Snowflake Architecture & Virtual Warehouses** | [`snowflake_architecture_virtual_warehouses.webp`](snowflake_architecture_virtual_warehouses.webp) | [Snowflake](../../sql/snowflake/README.md) · [Virtual Warehouse FinOps](../../sql/snowflake/virtual_warehouse_finops.md) |
| **Snowflake Snowpipe, Dynamic Tables & Apache Iceberg** | [`snowflake_snowpipe_dynamic_tables_iceberg.webp`](snowflake_snowpipe_dynamic_tables_iceberg.webp) | [Snowflake](../../sql/snowflake/README.md) · [Snowpipe & Dynamic Tables](../../sql/snowflake/snowpipe_dynamic_tables_vs_lakeflow.md) |
| **Snowflake Snowpark, FinOps & Horizon Governance** | [`snowflake_snowpark_finops_governance.webp`](snowflake_snowpark_finops_governance.webp) | [Snowflake](../../sql/snowflake/README.md) · [Snowpark + dbt Lab](../../sql/snowflake/labs/snowpark_dbt_lab/README.md) |

---

## 4. Data System Design, Open Table Formats & Orchestration (11)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Delta Lake vs. Apache Iceberg** | [`delta_lake_vs_iceberg_architecture.webp`](delta_lake_vs_iceberg_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Apache Iceberg Open Table Format** | [`apache_iceberg_open_table_format.webp`](apache_iceberg_open_table_format.webp) | [System Design](../../data-system-design/README.md) |
| **Open Table Formats Lakehouse Comparison** | [`open_table_formats_lakehouse_architecture.webp`](open_table_formats_lakehouse_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Open File Formats & Storage Layout** | [`open_file_formats_storage_architecture.webp`](open_file_formats_storage_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Data Ingestion Strategy Matrix** | [`data_ingestion_strategy_matrix_architecture.webp`](data_ingestion_strategy_matrix_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Data Mesh Enterprise Architecture** | [`data_mesh_enterprise_architecture.webp`](data_mesh_enterprise_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Data Quality WAP & Quarantine Pattern** | [`data_quality_wap_quarantine_architecture.webp`](data_quality_wap_quarantine_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Orchestration & Backfill Lifecycle** | [`orchestration_backfill_lifecycle_architecture.webp`](orchestration_backfill_lifecycle_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Apache Airflow Architecture** | [`apache_airflow_architecture.webp`](apache_airflow_architecture.webp) | [DataOps CI/CD](../../dataops-cicd/README.md) |
| **Distributed Systems Resilience** | [`distributed_systems_resilience_architecture.webp`](distributed_systems_resilience_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **OLTP vs. EDW vs. Data Lake vs. Lakehouse** | [`oltp_vs_edw_lake_lakehouse_architecture.webp`](oltp_vs_edw_lake_lakehouse_architecture.webp) | [System Design](../../data-system-design/README.md) · [SQL](../../sql/README.md) |

---

## 5. Real-Time Streaming, Kafka, Flink & CDC (5)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Apache Flink Stateful Streaming & Checkpointing** | [`flink_stateful_streaming_architecture.webp`](flink_stateful_streaming_architecture.webp) | [Streaming](../../data-system-design/streaming/README.md) |
| **Apache Kafka Event Streaming Pipeline** | [`kafka_event_streaming_pipeline.webp`](kafka_event_streaming_pipeline.webp) | [Streaming](../../data-system-design/streaming/README.md) |
| **Debezium Log-Based CDC Lakehouse Pipeline** | [`cdc_debezium_lakehouse_pipeline.webp`](cdc_debezium_lakehouse_pipeline.webp) | [Streaming](../../data-system-design/streaming/README.md) |
| **Spark Structured Streaming State Store** | [`spark_streaming_state_store.webp`](spark_streaming_state_store.webp) | [PySpark](../../pyspark/README.md) · [Streaming](../../data-system-design/streaming/README.md) |
| **Streaming DLQ & Poison-Pill Recovery** | [`streaming_dlq_recovery_flow_architecture.webp`](streaming_dlq_recovery_flow_architecture.webp) | [Streaming](../../data-system-design/streaming/README.md) |

---

## 6. DevOps, DevSecOps, Ansible, Cloud Security & Azure/Fabric (26)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Git Internals & Automated Bisect Workflow** | [`git_internals_bisect_workflow.webp`](git_internals_bisect_workflow.webp) | [DataOps CI/CD](../../dataops-cicd/banking-core-infrastructure/coding/README.md) |
| **Git Worktrees & Safe Branching Strategy** | [`git_worktrees_branching_strategy.webp`](git_worktrees_branching_strategy.webp) | [DataOps CI/CD](../../dataops-cicd/banking-core-infrastructure/coding/README.md) |
| **dbt Mesh, Microbatch & Data Contracts** | [`dbt_mesh_microbatch_contracts.webp`](dbt_mesh_microbatch_contracts.webp) | [dbt Handbook](../../sql/dbt/README.md) |
| **Data Contracts & Safe Schema Evolution** | [`data_contracts_schema_evolution.webp`](data_contracts_schema_evolution.webp) | [DataOps CI/CD](../../dataops-cicd/README.md) |
| **5-Step Beginner-to-Prod DataOps & DevSecOps Lifecycle** | [`beginner_to_prod_dataops_lifecycle.webp`](beginner_to_prod_dataops_lifecycle.webp) | [DataOps CI/CD](../../dataops-cicd/README.md) |
| **Enterprise DevSecOps Quality Gates Pipeline** | [`enterprise_devsecops_scanner_pipeline.webp`](enterprise_devsecops_scanner_pipeline.webp) | [DataOps CI/CD](../../dataops-cicd/modules/11_enterprise_devsecops_and_security_gates/README.md) |
| **4-Layer Secret Scanning & Incident Lifecycle** | [`secret_scanning_defense_in_depth.webp`](secret_scanning_defense_in_depth.webp) | [DataOps CI/CD](../../dataops-cicd/modules/11_enterprise_devsecops_and_security_gates/README.md) |
| **Ansible, Packer & Terraform Automation** | [`ansible_data_platform_automation_architecture.webp`](ansible_data_platform_automation_architecture.webp) | [DataOps CI/CD](../../dataops-cicd/modules/15_ansible_configuration_management_and_automation/README.md) |
| **Zero-Trust Lakehouse Security Architecture** | [`zero_trust_lakehouse_security_architecture.webp`](zero_trust_lakehouse_security_architecture.webp) | [Security](../../dataops-cicd/security/README.md) |
| **Lakehouse Access & Masking Lifecycle** | [`lakehouse_access_masking_lifecycle_architecture.webp`](lakehouse_access_masking_lifecycle_architecture.webp) | [Security](../../dataops-cicd/security/README.md) |
| **Lakehouse BCDR & Cross-Region Failover** | [`lakehouse_bcdr_failover_architecture.webp`](lakehouse_bcdr_failover_architecture.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Azure Data Factory (ADF) Hybrid Architecture** | [`adf_hybrid_architecture.webp`](adf_hybrid_architecture.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **ADF Infrastructure, Networking & Zero-Trust Security** | [`adf_infra_networking_security.webp`](adf_infra_networking_security.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **ADF Configuration, Git Integration & CI/CD Promotion** | [`adf_config_cicd_deployment.webp`](adf_config_cicd_deployment.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **ADF Core Features, Trigger Types & Design Patterns** | [`adf_features_patterns_matrix.webp`](adf_features_patterns_matrix.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **ADF Metadata-Driven Logical Execution Flow** | [`adf_logical_execution_flow.webp`](adf_logical_execution_flow.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **ADF Known Blockers, Hard Service Limits & Triage** | [`adf_known_blockers_service_limits.webp`](adf_known_blockers_service_limits.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **ADF Performance Tuning, Settings & Recommendations** | [`adf_performance_tuning_settings.webp`](adf_performance_tuning_settings.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [ADF Production Story](../../production-chronicles/01_adf_production_story.md) |
| **Microsoft Fabric OneLake Architecture** | [`fabric_onelake_architecture.webp`](fabric_onelake_architecture.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Fabric OneLake & Direct Lake Architecture** | [`fabric_onelake_direct_lake_architecture.webp`](fabric_onelake_direct_lake_architecture.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Microsoft Purview Governance Catalog** | [`purview_governance_catalog.webp`](purview_governance_catalog.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Enterprise Edge Architecture** | [`enterprise_edge_architecture.webp`](enterprise_edge_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Governed Agentic RAG Pipeline** | [`governed_agentic_rag_pipeline_architecture.webp`](governed_agentic_rag_pipeline_architecture.webp) | [Databricks](../../databricks/README.md) |
| **RAG & Vector Search Data Pipeline** | [`rag_vector_search_data_pipeline.webp`](rag_vector_search_data_pipeline.webp) | [Databricks](../../databricks/README.md) |
| **ADLS Gen2 Hierarchical Namespace & Storage Architecture** | [`adls_gen2_hns_storage_architecture.webp`](adls_gen2_hns_storage_architecture.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **ADLS Gen2 Throughput, Throttling & Zero-Trust Security** | [`adls_gen2_throughput_throttling_security.webp`](adls_gen2_throughput_throttling_security.webp) | [Azure Reference](../../databricks/azure-reference/README.md) · [Security](../../dataops-cicd/security/README.md) |

---

## 7. Python Full-Stack Data Engineering & Banking Platform (10)

| Diagram | File | Related Track |
| :--- | :--- | :--- |
| **Banking Data Engineering & Intelligence Platform** | [`python_fullstack_flagship_architecture.webp`](python_fullstack_flagship_architecture.webp) | [Python Full-Stack](../../python-fullstack-engineering/flagship-platform/README.md) |
| **FastAPI Idempotent API & Double-Entry Decimal Ledger** | [`fastapi_idempotent_double_entry_ledger.webp`](fastapi_idempotent_double_entry_ledger.webp) | [Python Full-Stack](../../python-fullstack-engineering/curriculum/05_backend_engineering/README.md) |
| **Python Concurrency: GIL, AsyncIO & Native Engines** | [`python_concurrency_gil_asyncio_execution.webp`](python_concurrency_gil_asyncio_execution.webp) | [Python Full-Stack](../../python-fullstack-engineering/curriculum/03_advanced_python/README.md) |
| **Governed Banking AI Assistant & Human-in-the-Loop** | [`governed_banking_ai_hitl_architecture.webp`](governed_banking_ai_hitl_architecture.webp) | [Python Full-Stack](../../python-fullstack-engineering/governance/README.md) |
| **Apache Airflow: Deferrable Operators & Triggerer Loop** | [`airflow_deferrable_operators_architecture.webp`](airflow_deferrable_operators_architecture.webp) | [System Design](../../data-system-design/README.md) |
| **Power BI Direct Lake vs VertiPaq & DirectQuery** | [`powerbi_direct_lake_vertipaq_architecture.webp`](powerbi_direct_lake_vertipaq_architecture.webp) | [Fabric & Power BI Guide](../../databricks/azure-reference/docs/fabric_powerbi_cicd_and_rls_guide.md) |
| **Microsoft Fabric: OneLake & CU Bursting / Smoothing** | [`fabric_onelake_cu_smoothing_architecture.webp`](fabric_onelake_cu_smoothing_architecture.webp) | [Fabric & Power BI Guide](../../databricks/azure-reference/docs/fabric_powerbi_cicd_and_rls_guide.md) |
| **Lakehouse Zero Trust IaC: Terraform, Bicep & OIDC** | [`terraform_bicep_lakehouse_zero_trust.webp`](terraform_bicep_lakehouse_zero_trust.webp) | [IaC Starter](../../dataops-cicd/exercises/terraform_lakehouse_starter/README.md) |
| **Cloud BCDR Resilience: Tier 0 to Tier 3 RPO / RTO Matrix** | [`bcdr_active_passive_rpo_rto_tiers.webp`](bcdr_active_passive_rpo_rto_tiers.webp) | [System Design](../../data-system-design/README.md) |
| **Unity Catalog: RBAC, Row/Column Masking & Lineage** | [`unity_catalog_rls_cls_lineage.webp`](unity_catalog_rls_cls_lineage.webp) | [Databricks](../../databricks/README.md) |
| **Enterprise Data Warehouse & Data Marts Topology** | [`enterprise_warehouse_and_data_marts_topology.webp`](enterprise_warehouse_and_data_marts_topology.webp) | [SQL](../../sql/README.md) · [Databricks](../../databricks/README.md) |
| **AI Unstructured Ingestion, Chunking & Hybrid Search** | [`ai_unstructured_chunking_hybrid_search.webp`](ai_unstructured_chunking_hybrid_search.webp) | [Databricks](../../databricks/README.md) |
| **LLM Gateways, Guardrails, Evals & Observability** | [`llm_evals_guardrails_observability.webp`](llm_evals_guardrails_observability.webp) | [Security](../../dataops-cicd/security/README.md) · [Databricks](../../databricks/README.md) |
| **MLOps Lifecycle: Feature Store, Registry & Drift** | [`mlops_feature_store_drift_lifecycle.webp`](mlops_feature_store_drift_lifecycle.webp) | [Databricks](../../databricks/README.md) |
| **Databricks Serverless SQL Warehouse (DBSQL) Internals** | [`databricks_serverless_sql_warehouse_dbsql.webp`](databricks_serverless_sql_warehouse_dbsql.webp) | [Databricks](../../databricks/README.md) |
| **Databricks Lakeflow, Metric Views & AI/BI Genie** | [`databricks_lakeflow_genie_metric_views.webp`](databricks_lakeflow_genie_metric_views.webp) | [Databricks](../../databricks/README.md) |
| **Microsoft Fabric: Eventstream, Eventhouse & Mirroring** | [`fabric_realtime_eventstream_mirroring.webp`](fabric_realtime_eventstream_mirroring.webp) | [Azure Reference](../../databricks/azure-reference/README.md) |
| **Databricks System Tables: FinOps & Observability** | [`databricks_system_tables_finops_observability.webp`](databricks_system_tables_finops_observability.webp) | [Databricks](../../databricks/README.md) |
| **Modern OLAP Engines: DuckDB vs. ClickHouse vs. Trino** | [`duckdb_clickhouse_trino_olap_engines.webp`](duckdb_clickhouse_trino_olap_engines.webp) | [SQL](../../sql/README.md) · [System Design](../../data-system-design/README.md) |
