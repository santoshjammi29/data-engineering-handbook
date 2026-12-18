# Study plans and interview preparation

> Moved from the root README. Start from the [root README](../README.md).

## Tech interview preparation hub

Use this structured progression to prepare for **Data Engineer**, **Senior/Staff Lakehouse Architect**, **Platform/DataOps Engineer**, or **Streaming Architect** interviews:

1. **Rapid Cross-Track Review (All 10 Domains in One Place):** Start with **[`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)** — 90 Staff/Principal-level questions (`TP-DBX-01` → `TP-PY-010`) with concise architecture defense talking points (plus 105 dedicated Python Full-Stack talking points in [`python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](../python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)).
2. **Role-Tiered Deep Dives:** Every core track contains a 4-tier interview ladder (`01_junior` → `02_mid` → `03_senior` → `04_staff_principal`) plus a **50-question active-recall Flashcards Deck (`05_flashcards_deck_50.md`)**.
3. **System Design Whiteboarding:** Work through the 20 pillars and 10 playbooks in [`data-system-design/interview-preparation/README.md`](../data-system-design/interview-preparation/README.md) alongside the [74 Visual Whiteboards Gallery](../assets/whiteboards/README.md).
4. **DevSecOps & Production Incident Defense:** Practice the 20 real-world scenarios in [`dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md`](../dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) (Fortify/SonarQube/Secret Scanners, Ansible/Terraform, WIF recovery, SQL DACPAC rollback, `SEV-1` triage).

---


## Structured Study & Interview Plans

### Path A — 7-Day Intensive Tech Interview Sprint
- **Day 1 (SQL & Modeling):** Read `TP-SQL-01..08` + `TP-DBT-01..08` in [Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · Review [SQL Query Engine](../assets/whiteboards/sql_server_query_engine_optimization.webp) & [SCD Types](../assets/whiteboards/scd_types_lakehouse.webp).
- **Day 2 (PySpark & Tuning):** Read `TP-SPK-01..10` · Review [AQE](../assets/whiteboards/spark_aqe_architecture_diagram.webp), [Memory & Spill](../assets/whiteboards/spark_memory_management_spill_diagram.webp), and [Join Decision Tree](../assets/whiteboards/spark_join_decision_tree.webp).
- **Day 3 (Databricks & Azure/Fabric):** Read `TP-DBX-01..10` + `TP-AZ-01..08` · Review [Unity Catalog](../assets/whiteboards/unity_catalog_architecture.webp), [DLT](../assets/whiteboards/databricks_dlt_pipeline.webp), and [Direct Lake](../assets/whiteboards/powerbi_direct_lake_vertipaq.webp).
- **Day 4 (System Design & Open Formats):** Read `TP-DSD-01..10` · Review [Delta vs Iceberg](../assets/whiteboards/delta_lake_vs_iceberg_architecture.webp), [WAP](../assets/whiteboards/data_quality_wap_quarantine_architecture.webp), and [Backfill Lifecycle](../assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp).
- **Day 5 (Streaming & CDC):** Read `TP-STR-01..08` · Review [Flink Streaming](../assets/whiteboards/flink_stateful_streaming_architecture.webp), [Debezium CDC](../assets/whiteboards/cdc_debezium_lakehouse_pipeline.webp), and [DLQ Recovery](../assets/whiteboards/streaming_dlq_recovery_flow_architecture.webp).
- **Day 6 (DevOps, DevSecOps, Ansible & Security):** Read `TP-OPS-01..10` + `TP-SEC-01..08` + [20 DevSecOps Scenarios](../dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) · Review [DevSecOps Pipeline](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp), [Secret Scanning](../assets/whiteboards/secret_scanning_defense_in_depth.webp), and [Ansible Automation](../assets/whiteboards/ansible_data_platform_automation_architecture.webp).
- **Day 7 (Mock Whiteboarding & Flashcards):** Run 2 timed system design mocks from [`data-system-design/interview-preparation/`](../data-system-design/interview-preparation/README.md) + rapid-fire flashcards from your target tracks.
- **Cross-Tool Lifecycle Synthesis:** Read [**Production Chronicles**](../production-chronicles/README.md) (`00` Spine + `01`–`07` FinScale stories) to trace end-to-end operational seams and `SEV-1` incident recovery across ADF, SSMS/T-SQL, Databricks, Azure DevOps, Power BI, Fabric, and Synapse.

### Path B — Full Curriculum Mastery Order
1. **Python & Core Engineering Foundations:** [`python-fullstack-engineering/`](../python-fullstack-engineering/README.md) (Levels 00–05) → [`sql/`](../sql/README.md) → [`pyspark/`](../pyspark/README.md) → [`pyspark/experiments/`](../pyspark/experiments/README.md)
2. **Production Lakehouse & Cloud:** [`databricks/`](../databricks/README.md) → [`databricks/azure-reference/`](../databricks/azure-reference/README.md) → [`sql/dbt/`](../sql/dbt/README.md) → [`python-fullstack-engineering/curriculum/06_data_engineering/`](../python-fullstack-engineering/curriculum/06_data_engineering/README.md)
3. **Distributed Systems & Real-Time:** [`data-system-design/`](../data-system-design/README.md) → [`data-system-design/streaming/`](../data-system-design/streaming/README.md)
4. **Enterprise Delivery, Banking Controls & Interviews:** [`dataops-cicd/`](../dataops-cicd/README.md) → [`dataops-cicd/security/`](../dataops-cicd/security/README.md) → [`python-fullstack-engineering/flagship-platform/`](../python-fullstack-engineering/flagship-platform/README.md) → [`databricks/projects/blueprints/`](../databricks/projects/blueprints/README.md) → [`data-system-design/interview-preparation/`](../data-system-design/interview-preparation/README.md)

---

