# Master Interview & Architecture Talking Points (90 Staff / Principal Questions)

> **Scope**: Cross-track index of **90 production-grade Staff & Principal interview questions and architecture talking points** embedded across every sub-track of `data-engineering-handbook` (plus 105 full-stack Python & banking platform talking points in Track 6).  
> Each entry links directly to the full model answer inside its owning track's Staff/Principal interview guide.
>
> **End-to-End Operational Narratives**: Looking for connected lifecycle stories across tool seams rather than rapid-recall Q&A? Read [**Production Lifecycle Chronicles**](production-chronicles/README.md) — tracing the FinScale platform across ADF, SSMS/T-SQL, Databricks, Azure DevOps YAML, Power BI, Fabric, and Synapse (Config → Dev → Test → CI/CD → Security → Tuning → `SEV-1` War Stories).

---

## Coverage Map Across All 10 Sub-Tracks

| # | Track / Sub-Repo | Questions | IDs | Canonical Guide |
|---:|---|---:|---|---|
| 1 | **Databricks & Lakehouse** | 10 | `TP-DBX-01` – `TP-DBX-10` | [`databricks/interview/04_staff_and_principal_lakehouse_architect.md`](databricks/interview/04_staff_and_principal_lakehouse_architect.md) |
| 2 | **Azure Data & Cloud Reference** | 8 | `TP-AZ-01` – `TP-AZ-08` | [`databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md`](databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md) |
| 3 | **PySpark & Distributed Compute** | 10 | `TP-SPK-01` – `TP-SPK-10` | [`pyspark/interview/04_staff_and_principal_spark_architect.md`](pyspark/interview/04_staff_and_principal_spark_architect.md) |
| 4 | **SQL, RDBMS Internals & Analytical Engines** | 8 | `TP-SQL-01` – `TP-SQL-08` | [`sql/interview/04_staff_and_lakehouse_architect.md`](sql/interview/04_staff_and_lakehouse_architect.md) |
| 5 | **dbt & Analytics Engineering** | 8 | `TP-DBT-01` – `TP-DBT-08` | [`sql/dbt/interview/04_staff_principal_data_architect.md`](sql/dbt/interview/04_staff_principal_data_architect.md) |
| 6 | **Data System Design & Lakehouse Architecture** | 10 | `TP-DSD-01` – `TP-DSD-10` | [`data-system-design/interview/04_distinguished_enterprise_architect.md`](data-system-design/interview/04_distinguished_enterprise_architect.md) |
| 7 | **Streaming, Kafka, Flink & CDC** | 8 | `TP-STR-01` – `TP-STR-08` | [`data-system-design/streaming/interview/04_staff_principal_streaming_architect.md`](data-system-design/streaming/interview/04_staff_principal_streaming_architect.md) |
| 8 | **DevOps, DevSecOps, Ansible & CI/CD** | 10 | `TP-OPS-01` – `TP-OPS-10` | [`dataops-cicd/interview/04_staff_data_platform_architect.md`](dataops-cicd/interview/04_staff_data_platform_architect.md) |
| 9 | **Cloud, Lakehouse & Supply-Chain Security** | 8 | `TP-SEC-01` – `TP-SEC-08` | [`dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md`](dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md) |
| 10 | **Python Full-Stack Data Eng & Banking Platforms** | 10 *(+95 more in track)* | `TP-PY-001` – `TP-PY-010` | [`python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) |
| | **Total** | **90** | | **All 10 Sub-Tracks Covered** |

---

## 1. Databricks & Lakehouse (`Q1`–`Q10`)
Full answers: [`databricks/interview/04_staff_and_principal_lakehouse_architect.md`](databricks/interview/04_staff_and_principal_lakehouse_architect.md)

1. **`TP-DBX-01`**: When should you choose Liquid Clustering over Hive Partitioning + Z-ORDER?
2. **`TP-DBX-02`**: How do Deletion Vectors (DVs) change `MERGE`, `UPDATE`, and `DELETE` performance—and what is the hidden operational trade-off?
3. **`TP-DBX-03`**: How do you design multi-workspace Unity Catalog governance with strict `DEV` / `UAT` / `PROD` isolation?
4. **`TP-DBX-04`**: How do you decide between Lakeflow Declarative Pipelines (DLT) and Databricks Jobs + PySpark?
5. **`TP-DBX-05`**: How does Delta UniForm enable zero-copy interoperability with Apache Iceberg engines?
6. **`TP-DBX-06`**: How do you prevent runaway Databricks DBU spend across Serverless SQL, Jobs, and All-Purpose Compute?
7. **`TP-DBX-07`**: How do you structure Databricks Asset Bundles (DABs) for regulated `DEV -> UAT -> PROD` promotion?
8. **`TP-DBX-08`**: How do you handle `VACUUM` retention, Time Travel, and GDPR Right-to-be-Forgotten simultaneously?
9. **`TP-DBX-09`**: When should you use Change Data Feed (CDF) vs. Structured Streaming on a Delta table?
10. **`TP-DBX-10`**: How do you architect cross-region Disaster Recovery (DR) for a mission-critical Databricks Lakehouse?

---

## 2. Azure Data & Cloud Reference (`Q11`–`Q18`)
Full answers: [`databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md`](databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md)

11. **`TP-AZ-01`**: How do you design Zero-Trust networking for ADLS Gen2, Azure SQL, and Key Vault without breaking PaaS connectivity?
12. **`TP-AZ-02`**: When do you choose ADF Managed Virtual Network IR vs. Self-Hosted Integration Runtime (SHIR)?
13. **`TP-AZ-03`**: How does Microsoft Fabric Direct Lake mode differ from Import and DirectQuery in Power BI?
14. **`TP-AZ-04`**: When do you use Azure Event Hubs vs. Azure Service Bus vs. Event Grid in a data platform?
15. **`TP-AZ-05`**: Why should every Azure data pipeline migrate from Service Principal Client Secrets to Entra Workload Identity Federation (WIF) & Managed Identities?
16. **`TP-AZ-06`**: How do you govern multi-subscription Azure Data Landing Zones using Azure Policy?
17. **`TP-AZ-07`**: How do you optimize ADLS Gen2 Hierarchical Namespace (HNS) layout and lifecycle costs at petabyte scale?
18. **`TP-AZ-08`**: How do you validate Azure Business Continuity & Disaster Recovery (BCDR) beyond paper architecture?

---

## 3. PySpark & Distributed Compute (`Q19`–`Q28`)
Full answers: [`pyspark/interview/04_staff_and_principal_spark_architect.md`](pyspark/interview/04_staff_and_principal_spark_architect.md)

19. **`TP-SPK-01`**: How does Adaptive Query Execution (AQE) handle data skew and shuffle partition sizing at runtime?
20. **`TP-SPK-02`**: How do you systematically triage an Executor OOM (`Exit Code 137` / `SIGKILL`) vs. Driver OOM?
21. **`TP-SPK-03`**: Why are Python row-at-a-time UDFs a major anti-pattern, and what is your optimization hierarchy?
22. **`TP-SPK-04`**: How do you diagnose and eliminate severe Shuffle Spill (Memory -> Disk)?
23. **`TP-SPK-05`**: When does a Broadcast Hash Join (BHJ) backfire and crash the Driver or Executors?
24. **`TP-SPK-06`**: How do Structured Streaming watermarks and RocksDB state stores prevent unbounded state OOM?
25. **`TP-SPK-07`**: How do you optimize a slow Delta `MERGE INTO` over a multi-terabyte table?
26. **`TP-SPK-08`**: How do you solve the "Small Files Problem" without causing write amplification?
27. **`TP-SPK-09`**: How does Catalyst's Logical -> Physical planning pipeline work, and what do you look for in `df.explain("formatted")`?
28. **`TP-SPK-10`**: What architectural shift does Spark Connect (Spark 3.5+ / 4.0) introduce for enterprise data platforms?

---

## 4. SQL, RDBMS Internals & Analytical Engines (`Q29`–`Q36`)
Full answers: [`sql/interview/04_staff_and_lakehouse_architect.md`](sql/interview/04_staff_and_lakehouse_architect.md)

29. **`TP-SQL-01`**: Why do non-sargable predicates destroy index performance, and how do you rewrite them?
30. **`TP-SQL-02`**: When should you choose B-Tree vs. GIN vs. BRIN vs. Columnstore indexes?
31. **`TP-SQL-03`**: How do you read `EXPLAIN (ANALYZE, BUFFERS)` to find the true bottleneck in a slow SQL query?
32. **`TP-SQL-04`**: How do MVCC, VACUUM, and Isolation Levels (`Read Committed` vs. `Repeatable Read` vs. `Serializable`) affect data pipelines?
33. **`TP-SQL-05`**: Why is PgBouncer (Transaction Pooling) essential for high-concurrency OLTP/analytics workloads, and what breaks under it?
34. **`TP-SQL-06`**: How do you implement zero-downtime schema migrations (`Expand-and-Contract`) on a 100M-row production table?
35. **`TP-SQL-07`**: How do you decide between DuckDB, ClickHouse, PostgreSQL, and a Cloud Lakehouse (Databricks/Snowflake)?
36. **`TP-SQL-08`**: What is the classic pitfall with SQL Window Function frames (`ROWS` vs. `RANGE` vs. `GROUPS`)?

---

## 5. dbt & Analytics Engineering (`Q37`–`Q44`)
Full answers: [`sql/dbt/interview/04_staff_principal_data_architect.md`](sql/dbt/interview/04_staff_principal_data_architect.md)

37. **`TP-DBT-01`**: How do you choose between `merge`, `delete+insert`, `insert_overwrite`, and `microbatch` incremental strategies?
38. **`TP-DBT-02`**: How does dbt Slim CI (`state:modified+ --defer`) cut PR build times and warehouse spend by 80%+?
39. **`TP-DBT-03`**: How do Model Contracts, `groups`, and `access` modifiers enforce Data Mesh boundaries in dbt?
40. **`TP-DBT-04`**: How do you handle late-arriving data in incremental models without running expensive full refreshes every night?
41. **`TP-DBT-05`**: How do you structure a production dbt testing pyramid (Unit Tests vs. Data Tests vs. Source Freshness)?
42. **`TP-DBT-06`**: Why should business KPIs live in a Semantic Layer (MetricFlow / Databricks Metric Views) rather than BI-tool DAX/LookML silos?
43. **`TP-DBT-07`**: How do you optimize dbt warehouse costs across materialization tiers?
44. **`TP-DBT-08`**: How do you implement dbt Snapshots safely for SCD Type 2 without corrupting history?

---

## 6. Data System Design & Lakehouse Architecture (`Q45`–`Q54`)
Full answers: [`data-system-design/interview/04_distinguished_enterprise_architect.md`](data-system-design/interview/04_distinguished_enterprise_architect.md)

45. **`TP-DSD-01`**: How do you decide between Kimball Dimensional Modeling, Data Vault 2.0, and Medallion (Bronze/Silver/Gold)?
46. **`TP-DSD-02`**: How do you compare Delta Lake, Apache Iceberg, and Apache Hudi in an open-table-format architecture review?
47. **`TP-DSD-03`**: Why has Kappa Architecture largely replaced Lambda Architecture—and when is Lambda still justified?
48. **`TP-DSD-04`**: How do you implement Write-Audit-Publish (WAP) and Quarantine patterns to guarantee zero bad data reaches Gold?
49. **`TP-DSD-05`**: How do you design petabyte-scale backfills to be idempotent, resumable, and non-disruptive to live SLAs?
50. **`TP-DSD-06`**: When does Data Mesh succeed vs. turn into a "Data Swamp of Silos"?
51. **`TP-DSD-07`**: How do you handle breaking schema evolution across 100+ downstream consumers?
52. **`TP-DSD-08`**: How do you architect multi-tenant lakehouse isolation and FinOps chargeback?
53. **`TP-DSD-09`**: How do you prevent Reverse ETL from overloading operational OLTP systems or SaaS APIs?
54. **`TP-DSD-10`**: How do you design an immutable lakehouse to satisfy GDPR Right-to-be-Forgotten and regulatory audit retention simultaneously?

---

## 7. Streaming, Kafka, Flink & CDC (`Q55`–`Q62`)
Full answers: [`data-system-design/streaming/interview/04_staff_principal_streaming_architect.md`](data-system-design/streaming/interview/04_staff_principal_streaming_architect.md)

55. **`TP-STR-01`**: How does Kafka KRaft mode eliminate ZooKeeper, and how do you size topic partitions correctly?
56. **`TP-STR-02`**: What is required for true End-to-End Exactly-Once Semantics (EOS) across Kafka -> Flink/Spark -> Sink?
57. **`TP-STR-03`**: How do Flink Checkpoints differ from Savepoints, and how do you prevent checkpoint timeouts under backpressure?
58. **`TP-STR-04`**: How do Event-Time Watermarks handle out-of-order and late-arriving streaming data?
59. **`TP-STR-05`**: Why is log-based CDC (Debezium) superior to query-based polling—and what is its biggest production failure mode?
60. **`TP-STR-06`**: Which Schema Registry compatibility mode should you enforce in production (`BACKWARD`, `FORWARD`, or `FULL`)?
61. **`TP-STR-07`**: How do you diagnose and resolve growing Kafka consumer lag without dropping events?
62. **`TP-STR-08`**: How do you design Dead-Letter Queues (DLQ) and poison-pill replay without halting real-time SLAs?

---

## 8. DevOps, DevSecOps, Ansible & CI/CD (`Q63`–`Q72`)
Full answers: [`dataops-cicd/interview/04_staff_data_platform_architect.md`](dataops-cicd/interview/04_staff_data_platform_architect.md) (plus 20 scenario drills in [`dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md`](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md))

63. **`TP-OPS-01`**: Why is "Build Once, Promote Everywhere" non-negotiable in regulated CI/CD pipelines?
64. **`TP-OPS-02`**: How do you layer SonarQube, OpenText Fortify, Checkmarx One, and Semgrep without killing PR velocity?
65. **`TP-OPS-03`**: How do Gitleaks, TruffleHog, GHAS Push Protection, and `detect-secrets` complement each other?
66. **`TP-OPS-04`**: Where is the exact boundary between Terraform, Packer, and Ansible in a data platform?
67. **`TP-OPS-05`**: How do you manage Ansible secrets at enterprise scale without committing vault files to Git?
68. **`TP-OPS-06`**: How do you enforce Policy-as-Code with Checkov and OPA/Conftest before `terraform apply` or AKS deploy?
69. **`TP-OPS-07`**: How do JFrog Artifactory / Xray, Trivy, CycloneDX SBOM, and Cosign harden the software supply chain?
70. **`TP-OPS-08`**: Why should you never roll back a failed SQL DACPAC deployment by re-publishing an older `.dacpac`?
71. **`TP-OPS-09`**: How do you prevent engineers from bypassing `PROD` controls by editing `azure-pipelines.yml` on a feature branch?
72. **`TP-OPS-10`**: How do you compare Azure DevOps, GitLab CI/CD, GitHub Actions, and legacy Jenkins in enterprise migrations?

---

## 9. Cloud, Lakehouse & Supply-Chain Security (`Q73`–`Q80`)
Full answers: [`dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md`](dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md)

73. **`TP-SEC-01`**: How does Split-Horizon Private DNS prevent data exfiltration over public endpoints in a Zero-Trust Lakehouse?
74. **`TP-SEC-02`**: Why is Keyless OIDC / Workload Identity Federation mathematically safer than rotated static secrets?
75. **`TP-SEC-03`**: How does Envelope Encryption with HSM-backed Customer-Managed Keys (CMK) work in cloud storage and Key Vault?
76. **`TP-SEC-04`**: How do you enforce Unity Catalog Row-Level Security (RLS) and Dynamic Column Masking without duplicating tables?
77. **`TP-SEC-05`**: What is the mandatory < 15-minute incident response when a live credential is pushed to Git?
78. **`TP-SEC-06`**: How do SLSA Provenance, CycloneDX SBOM, and Sigstore Cosign defend against software supply-chain attacks?
79. **`TP-SEC-07`**: How do you secure Python/PySpark data pipelines against dependency confusion, Pickle RCE, and SQL injection?
80. **`TP-SEC-08`**: How do you prove continuous compliance for ISO 27001, SOC 2, and DORA without manual screenshot audits?

---

## 10. Python Full-Stack Data Engineering & Banking Platforms (`Q81`–`Q90`)
Full 105-point guide: [`python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · Distinguished Q&A: [`python-fullstack-engineering/interview/05_distinguished_architect.md`](python-fullstack-engineering/interview/05_distinguished_architect.md)

81. **`TP-PY-001`**: Why is IEEE-754 binary `float` prohibited in banking ledgers, and how do `Decimal` + `ROUND_HALF_EVEN` + integer minor units prevent silent reconciliation drift?
82. **`TP-PY-002`**: When does CPython's GIL bottleneck a data platform, and how do you choose between `asyncio`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, and Rust/C++ native engines (Polars/DuckDB)?
83. **`TP-PY-003`**: When should an enterprise platform choose a Python-first frontend (Streamlit/Dash/NiceGUI/Reflex) vs. a dedicated React/TypeScript SPA?
84. **`TP-PY-004`**: How do you guarantee repeat-safe financial mutations in FastAPI using durable `Idempotency-Key` storage and payload hashing?
85. **`TP-PY-005`**: How do you enforce both RBAC and Object-Level Authorization (BOLA defense) plus Maker-Checker four-eyes approval (`maker_id != checker_id`) in Python APIs?
86. **`TP-PY-006`**: How do you choose between Pure Python, Pandas, Polars, DuckDB, and PySpark across 10 MB, 10 GB, and 10 TB banking workloads?
87. **`TP-PY-007`**: How do you expose an analytical SQL and Python workspace to internal analysts without creating Remote Code Execution (RCE) or data-exfiltration vulnerabilities?
88. **`TP-PY-008`**: How do you design a tamper-evident hash-chained audit trail with correlation IDs that satisfies BCBS 239 and DORA evidentiary expectations?
89. **`TP-PY-009`**: Why start a regulated Banking Data Engineering Platform as a Modular Monolith before extracting microservices, and what metrics justify extraction?
90. **`TP-PY-010`**: How do you architect a Governed AI Engineering Assistant with PII redaction, prompt-injection defense, read-only tool allowlists, and human-in-the-loop approvals?
