# enterprise-banking-risk-alm-lakehouse whiteboards

[Full ecosystem catalog](https://github.com/santoshjammi29/moderndataengineer/blob/main/docs/whiteboard_diagrams/README.md)

## Diagrams

- [Databricks Medallion Lakehouse Architecture](#databricks-medallion-pipeline)
- [Enterprise Edge Architecture: Data, Edge & Client Flow](#enterprise-edge-client-architecture)
- [Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](#lakehouse-bcdr-failover)
- [Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](#data-quality-wap-quarantine)
- [Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](#lakehouse-access-masking-lifecycle)
- [How Delta Lake Works Under the Hood](#delta-lake-under-the-hood)
- [Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](#lakehouse-acid-concurrency)
- [Data Vault 2.0 Architecture & Lakehouse Modeling](#data-vault-enterprise-architecture)

<a id="databricks-medallion-pipeline"></a>
### Databricks Medallion Lakehouse Architecture
**Multi-Hop Refinement: Bronze (Raw Append), Silver (Cleaned/Enriched), and Gold (Business Marts)**

**Tags:** `Databricks` · `Medallion` · `Bronze` · `Silver` · `Gold` · `Delta Lake` · `Auto Loader` · `Liquid Clustering` · `Data Quality` · `Multi-Hop` · [📖 Official Docs](https://docs.databricks.com/en/lakehouse/medallion.html)

![Databricks Medallion Lakehouse Architecture](../../../../../assets/whiteboards/databricks_medallion_architecture.webp)

**Overview:** Foundational architectural pattern of modern enterprise lakehouses. Visualizes the multi-hop refinement pipeline progressing from raw ingestion (Bronze) through standardized, cleansed, deduplicated enterprise views (Silver) to business-level dimensional star schemas and aggregated data marts (Gold). Integrates Databricks Auto Loader, streaming checkpoints, Delta ACID transactions, and Liquid Clustering.

**Key Architecture Points:**
- Bronze Layer (Raw Ingestion): Immutable, append-only history of raw source data preserved in original fidelity. Utilizes Auto Loader (`cloudFiles`) with schema-on-read inference to ingest files without data loss.
- Silver Layer (Enterprise Standardized): Validated, cleansed, filtered, and deduplicated data. Schemas are standardized, data types cast, surrogate keys generated, and referential integrity validated.
- Gold Layer (Business Aggregated): Curated dimensional star schemas, aggregated business metrics, and feature tables optimized for high-concurrency analytical queries and executive dashboards.
- Streaming Multi-Hop Propagation: Changes flow continuously between layers using Structured Streaming with `availableNow=true` triggers, combining streaming semantics with cost-effective batch compute schedules.
- Schema Evolution Guardrails: Bronze embraces schema evolution (`mergeSchema=true`) to absorb unexpected source changes; Silver and Gold enforce strict schema enforcement to protect downstream consumers.
- Automated Storage Hygiene: Scheduled maintenance runs `OPTIMIZE` and `VACUUM` across each hop, ensuring optimal Parquet file sizing and pruning unneeded historical Delta logs.
- Liquid Clustering in Gold: Gold fact tables utilize Liquid Clustering (`CLUSTER BY`) on high-cardinality query filter dimensions, replacing rigid legacy Hive partitioning.

> **Architect Note:** The Medallion pattern represents a progression of structure, quality, and governance, NOT simply three storage directories. Architects must enforce clear data consumption policies: end-user BI tools and data analysts must ONLY access the Gold layer. Direct access to Bronze and Silver must be restricted to data engineering pipelines and ML data scientists to prevent un-cleansed data leaks and maintain strict metric governance across business domains.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes data tiering policies, retention lifecycles per layer, and access control governance; defines compute allocation strategies (serverless vs dedicated clusters) across pipeline stages.
- **Senior Data Engineer:** Architects streaming checkpoint strategies and watermark thresholds; implements idempotency mechanisms to guarantee replayability; tunes cluster memory and shuffle configurations across heavy Silver-to-Gold joins.
- **Data Engineer:** Authors daily ETL/ELT notebooks and Delta Live Tables pipelines; configures Auto Loader file notification queues; sets up automated schema drift alerting.
- **Data Steward:** Restricts user permissions by layer via Unity Catalog; enforces PII masking in Silver; reviews data quality validation metrics and compliance audit logs.
- **Business Analyst:** Connects Power BI, Tableau, and SQL clients directly to Gold layer dimensional marts; relies on certified business metrics without worrying about raw schema idiosyncrasies.

</details>

**Under-the-Hood Technical Mechanisms:**
- Auto Loader cloud notification queue (SQS / Event Grid) incremental file discovery
- Delta Lake atomic commit protocol per hop with ACID snapshot isolation
- Structured Streaming RocksDB state store checkpointing and watermarking
- Liquid Clustering Hilbert space-filling curve file restructuring in Gold
- Schema inference and rescue data column handling (`_rescued_data`)

**Production Failure Modes & Incident Triage:**
- Bronze Layer Small File Explosion: Ingesting high-frequency streaming events without compaction; enable Auto-Compact (`spark.databricks.delta.autoCompact.enabled=true`) and run `OPTIMIZE`.
- Silver Deduplication Memory Spill: Deduplication window without watermark forces executor state store into memory spill; define an explicit `withWatermark()` on event timestamp before deduplication.
- Gold Schema Drift Incident: Upstream schema alteration breaks Gold mart; use schema enforcement (`mergeSchema=false`) in Gold and route unexpected columns to dead-letter review.

**Governance & Regulatory Compliance:**
- Unity Catalog 3-level namespace RBAC isolating access across raw, cleansed, and curated schemas
- GDPR / CCPA right-to-be-forgotten executed by cascading deletes from Gold back to Silver/Bronze with VACUUM
- Automated lineage tracing data provenance from source files all the way to final Gold dashboard metrics
- Data retention policies: 90 days in Bronze, 2 years in Silver, indefinite in Gold

[Back to diagrams](#diagrams)

<a id="enterprise-edge-client-architecture"></a>
### Enterprise Edge Architecture: Data, Edge & Client Flow
**IoT Edge Gateways, MQTT/OPC-UA Telemetry, Cloud Ingestion Hubs, and Offline Client Sync**

**Tags:** `Edge Computing` · `IoT Hub` · `MQTT` · `OPC-UA` · `Event Hubs` · `Edge Gateway` · `Stream Processing` · `Offline Sync` · `WebSockets` · [📖 Official Docs](https://learn.microsoft.com/en-us/azure/iot-edge/about-iot-edge)

![Enterprise Edge Architecture: Data, Edge & Client Flow](../../../../../assets/whiteboards/enterprise_edge_architecture.webp)

**Overview:** Comprehensive edge-to-cloud architecture detailing IoT device telemetry ingestion, industrial protocol translation (OPC-UA, MQTT, Modbus), local edge filtering and buffering on edge gateways (Azure IoT Edge, AWS Greengrass), secure cloud streaming ingestion (IoT Hub, Event Hubs, Kafka), real-time lakehouse stream processing, and low-latency bidirectional client synchronization (WebSockets, PWA offline caches).

**Key Architecture Points:**
- Industrial Protocol Translation: Edge gateways bridge legacy industrial factory floor protocols (OPC-UA, Modbus, CAN-bus) to standardized, lightweight cloud telemetry protocols (MQTT over TLS).
- Edge Filtering & Pre-Processing: On-premise gateways execute containerized stream processing microservices, filtering raw sensor noise and calculating local moving averages before transmission.
- Store-and-Forward Buffering: Persistent local disk queues (RocksDB / local SQLite) buffer telemetry records during network outages, seamlessly replaying buffered data once WAN connectivity restores.
- Cloud Ingestion Scalability: Cloud ingestion brokers (Azure IoT Hub, AWS IoT Core) manage millions of concurrent device connections with per-device authentication and device twin metadata sync.
- Bidirectional Command and Control: Supports cloud-to-device remote method invocation and configuration updates with cryptographic validation.
- Real-Time Stream Processing: Lakehouse streaming engines ingest raw telemetry, deduplicate late-arriving packets, and enrich streams with master dimensional data.
- Client Presentation & Sync: Delivers real-time dashboards to web and mobile clients via WebSockets and Progressive Web App (PWA) offline IndexedDB storage.

> **Architect Note:** Industrial and edge data architectures must be designed for network unreliability and intermittent connectivity. Edge gateways must possess local compute and storage (SQLite, RocksDB) capable of buffering days of telemetry during WAN disconnects. Architects must enforce edge data minimization: compute local aggregates, filter out high-frequency sensor noise at the edge, and transmit only state changes and anomalies to the cloud, reducing cellular and egress bandwidth costs by up to 80%.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs edge-to-cloud networking, bandwidth budget models, device provisioning protocols, and disaster recovery strategies for remote manufacturing/field facilities.
- **Senior Data Engineer:** Implements edge container microservices; tunes MQTT keep-alive and QoS delivery levels; handles out-of-order event time reconciliation and clock drift across edge devices.
- **Data Engineer:** Builds cloud streaming ingestion pipelines consuming IoT Hub endpoints; writes stateful streaming window aggregations in Spark/Flink; maintains edge device telemetry schemas.
- **Data Steward:** Manages device certificates, mutual TLS (mTLS) identities, and hardware security module (HSM) keys; enforces data residency rules on telemetry captured across global edge nodes.
- **Business Analyst:** Monitors Overall Equipment Effectiveness (OEE) metrics, machine downtime alerts, and predictive maintenance indicators on real-time operational dashboards.

</details>

**Under-the-Hood Technical Mechanisms:**
- MQTT QoS 1 (At Least Once) protocol with persistent session client IDs
- Edge local RocksDB buffer queue with automated disk space threshold eviction
- Device Twin state synchronization and desired/reported property JSON merging
- Cloud Ingestion partition hashing preserving device-level message sequencing
- WebSocket bidirectional streaming pushing sub-second updates to front-end clients

**Production Failure Modes & Incident Triage:**
- Edge Gateway Disk Full during WAN Outage: Network severed for multiple days causes local buffer queue to exhaust gateway SSD storage; implement circular buffer rollover policies and prioritize critical alarm telemetry over high-frequency raw sensor data.
- Sensor Clock Drift causing Invalid Windowing: Edge device RTC battery failure causes timestamps to drift into the past, causing streaming watermarks to drop valid events; synchronize edge gateways using local NTP servers and validate device timestamps against gateway ingress time.
- Device Certificate Expiration: Mass expiration of X.509 device certificates locks thousands of edge gateways out of IoT Hub; implement automated EST (Enrollment over Secure Transport) certificate auto-renewal.

**Governance & Regulatory Compliance:**
- Mutual TLS (mTLS) authentication with hardware-backed TPM (Trusted Platform Module) chips
- Zero-trust network architecture segmenting industrial OT networks from corporate IT and cloud WAN
- Tamper-evident audit logging for all remote cloud-to-device firmware updates and control commands
- Strict compliance with industrial safety standards (IEC 62443 / ISO 27001)

[Back to diagrams](#diagrams)

<a id="lakehouse-bcdr-failover"></a>
### Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention
**Cross-Region Storage Replication, Catalog Metadata Sync, RPO/RTO SLAs & Split-Brain Fencing**

**Tags:** `Disaster Recovery` · `BCDR` · `High Availability` · `Failover` · `Cross-Region` · `Replication` · `Split-Brain` · `RPO` · `RTO` · `Delta Deep Clone` · `Unity Catalog` · [📖 Official Docs](https://docs.databricks.com/en/admin/disaster-recovery.html)

![Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](../../../../../assets/whiteboards/lakehouse_bcdr_failover_architecture.webp)

**Overview:** Enterprise disaster recovery (BCDR) and business continuity architecture for cloud lakehouse platforms. Outlines active-passive and active-active topologies across geographic regions (e.g. East US to West US), covering asynchronous storage replication (Azure GRS, AWS S3 CRR), catalog metadata synchronization (Delta Deep Clone, Unity Catalog federation), strict RPO/RTO bounds, DNS health routing, and quorum fencing to prevent disastrous split-brain dual writes.

**Key Architecture Points:**
- Formal RPO & RTO Service Level Objectives: Defines target Recovery Point Objective (RPO < 15 minutes) and Recovery Time Objective (RTO < 1 hour) based on tier-1 business criticality.
- Dual-Plane Replication Architecture: Combines continuous asynchronous object storage replication (AWS CRR / Azure GRS) with orchestrated catalog metadata sync (Delta Deep Clone).
- Global Traffic Management: Employs health-checked DNS and global routers (Azure Front Door, Route 53) to automatically reroute client SQL and BI queries to the active region.
- Quorum Fencing & Split-Brain Prevention: Enforces automated IAM write revocation on the primary storage account before promoting the secondary region to prevent competing concurrent writes.
- Pre-Warmed Secondary Compute: Maintains minimal serverless compute pools and standby clusters in the secondary region to guarantee rapid compute provisioning during failover.
- Automated Catalog Synchronization: Continuously replicates Unity Catalog metastore definitions, access control privileges, and storage credentials across regions.
- Graceful Post-Outage Failback Protocol: Orchestrates reverse synchronization of newly ingested secondary data back to the primary region before re-establishing primary status.

> **Architect Note:** Designing lakehouse disaster recovery requires a clear separation between storage recovery and compute failover. Cloud object storage replication (e.g., AWS S3 Cross-Region Replication or Azure GRS) provides data persistence, but storage replication alone does not constitute a working lakehouse. The catalog metadata (Delta transaction logs, table definitions, and permission grants) must remain synchronized. Furthermore, during a regional outage, architects must enforce strict write fencing on the failing primary region before promoting the secondary region to avoid split-brain divergence that cannot be programmatically reconciled.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise BCDR strategy; negotiates RPO/RTO agreements with executive stakeholders; designs cross-region network topologies, failover runbooks, and annual disaster recovery simulations.
- **Senior Data Engineer:** Implements automated cross-region Delta Deep Clone pipelines; scripts infrastructure failover via Terraform; tunes storage replication lifecycle rules and latency monitors.
- **Data Engineer:** Configures pipeline parameterization to support dynamic region switching; tests pipeline idempotency in DR environments; validates data integrity post-failover.
- **Data Steward:** Verifies that secondary region security policies, catalog permissions, and data classifications mirror the primary region exactly; audits DR compliance records.
- **Business Analyst:** Experiences minimal disruption during regional cloud outages; understands disaster recovery SLA expectations and temporary read-only mode states.

</details>

**Under-the-Hood Technical Mechanisms:**
- Asynchronous block-level cloud object storage replication (AWS S3 CRR with RTC / Azure Geo-Redundant Storage)
- Orchestrated incremental Delta Deep Clone (`CREATE OR REPLACE TABLE dr.table DEEP CLONE prod.table`)
- Route 53 / Azure Front Door health-check probe monitoring primary Lakehouse SQL warehouse availability
- IAM Policy fencing via cloud API revoking `s3:PutObject` / `Microsoft.Storage/write` permissions during cutover
- Unity Catalog cross-region metastore replication and service principal credential synchronization

**Production Failure Modes & Incident Triage:**
- Split-Brain Dual Writes: Incomplete network partition allows ingestion pipelines to write to both regions simultaneously; trigger immediate IAM write lock on primary and run reconciliation diff scripts.
- Replication Lag Exceeding RPO: High write volume causes storage replication lag to exceed 15-minute SLA; increase replication bandwidth allocation and switch high-priority tables to prioritized CRR.
- Stale DR Catalog Metadata: Secondary storage has newer files than the secondary catalog metadata reflects; execute `MSCK REPAIR TABLE` and run sync notebooks to reconcile catalog transaction logs.

**Governance & Regulatory Compliance:**
- Meets regulatory disaster recovery testing mandates (e.g. FFIEC, HIPAA, SOX, and DORA in the EU)
- Continuous cross-region encryption maintaining customer-managed keys (CMEK) parity in both regions
- Documented and certified annual DR failover drills with executive sign-off and audit documentation
- Geographic data sovereignty compliance verifying replication stays within approved national borders

[Back to diagrams](#diagrams)

<a id="data-quality-wap-quarantine"></a>
### Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow
**Data Contracts, Automated Validation Gates, Zero-Downtime Fast-Forwarding & Quarantine**

**Tags:** `Data Quality` · `Write-Audit-Publish` · `WAP Pattern` · `Data Contracts` · `Circuit Breaker` · `Quarantine` · `Great Expectations` · `Soda Core` · `Delta Lake` · `Apache Iceberg` · `Observability` · [📖 Official Docs](https://docs.delta.io/latest/delta-constraints.html)

![Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](../../../../../assets/whiteboards/data_quality_wap_quarantine_architecture.webp)

**Overview:** Production architecture for zero-downtime data quality enforcement using the Write-Audit-Publish (WAP) pattern and automated quarantine circuit breakers. New data is written into an isolated staging branch or partition, audited against formal Data Contracts using automated assertion engines (Great Expectations, Soda, Delta Constraints), and only published to downstream production consumers via zero-copy atomic fast-forwarding if all quality gates pass.

**Key Architecture Points:**
- Zero-Downtime Write-Audit-Publish: Decouples physical write operations from business data publication using Iceberg table branches or Delta transaction staging commits.
- Enforceable Data Contracts: Formal YAML-defined data contracts specifying strict schema types, nullability rules, valid value ranges, and foreign key referential integrity.
- Automated Multi-Layer Quality Gates: Executes row-level constraint checks, table-level statistical aggregations, and historical distribution anomaly drift detection.
- Zero-Copy Atomic Fast-Forward: Upon 100% audit validation success, production branch pointer updates atomically via metadata commit, making data live in milliseconds.
- Circuit Breaker & Quarantine Divert: When validation fails, circuit breaker prevents the publish step, alerts DataOps teams, and routes bad records to a quarantined triage table.
- Automated Drift & Anomaly Alerting: Uses statistical baselines (Z-score, IQR) to detect unexpected volume spikes, missing categories, or sudden column distribution shifts.
- Quality Scorecards & Lineage Integration: Publishes quality audit results and test pass/fail metrics directly to enterprise data catalogs (Unity Catalog, Microsoft Purview).

> **Architect Note:** The traditional anti-pattern of 'write directly to production, then run quality tests' inevitably leaks corrupt or malformed data to executive dashboards before pipelines can be stopped. The Write-Audit-Publish (WAP) pattern solves this by treating table commits like Git branches: writes land in an isolated staging snapshot or table branch. If audits pass, the production branch pointer fast-forwards instantly with zero data movement; if audits fail, the staging branch is purged or quarantined, and production consumers continue querying the pristine prior snapshot without disruption.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise Data Contract specifications; determines SLA impact thresholds for WAP branching; mandates quality gate compliance for all Silver and Gold data tier publications.
- **Senior Data Engineer:** Implements WAP branching logic via Spark/Iceberg APIs or dbt pre-publish hooks; configures automated test runners and circuit breaker trip handlers.
- **Data Engineer:** Authors specific quality assertion tests (completeness, freshness, uniqueness); triages quarantined data records; fixes underlying ETL pipeline parsing errors.
- **Data Steward:** Reviews Data Contract compliance dashboards; monitors enterprise data quality health scores; resolves data governance discrepancies with source domain owners.
- **Business Analyst:** Enjoys 100% confidence in production reporting data, guaranteed free of partial loads, unexpected nulls, or duplicate keys; views quality audit certification badges on BI models.

</details>

**Under-the-Hood Technical Mechanisms:**
- Apache Iceberg / Delta Lake branch isolation (`CREATE BRANCH audit_branch_20261112`)
- Assertion evaluation engine executing SQL-based statistical checks against the isolated branch
- Metadata fast-forwarding via Iceberg `fastForwardBranch` or Delta catalog pointer update
- Automated transaction rollback and tombstone cleanup upon audit check assertion failure
- Webhook event dispatching to Slack / Microsoft Teams / PagerDuty with failure context payloads

**Production Failure Modes & Incident Triage:**
- Staging Branch Accumulation: Audit failures leave abandoned staging branches consuming storage; schedule automated cleanup jobs to drop unpromoted branches older than 48 hours.
- Overly Strict Validation False-Positive: Sudden business surge (e.g., Black Friday) triggers volume anomaly alerts, halting pipeline; adjust dynamic threshold bands to accommodate seasonal spikes.
- Long-Running Audit Check Delay: Complex statistical checks delay publication past morning SLA; optimize validation SQL by running checks on column summary statistics rather than full table scans.

**Governance & Regulatory Compliance:**
- 100% verifiable Data Contract compliance records attached to every published production snapshot
- Tamper-evident audit trail capturing who authored, tested, and published each data release
- Quarantine tables isolated with restricted access permissions to prevent unauthorized viewing of bad data
- Regulatory compliance with BCBS 239 and SOX financial reporting data accuracy mandates

[Back to diagrams](#diagrams)

<a id="lakehouse-access-masking-lifecycle"></a>
### Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement
**Role-Based & Attribute-Based Access Control (RBAC/ABAC), Row Filters & Column Masking Rules**

**Tags:** `Access Control` · `Dynamic Masking` · `Row-Level Security` · `RLS` · `Column-Level Security` · `CLS` · `ABAC` · `RBAC` · `Unity Catalog` · `Microsoft Purview` · `Data Security` · `PII` · [📖 Official Docs](https://docs.databricks.com/en/data-governance/unity-catalog/row-column-filters.html)

![Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](../../../../../assets/whiteboards/lakehouse_access_masking_lifecycle_architecture.webp)

**Overview:** Comprehensive security architecture for fine-grained data governance across enterprise lakehouses. Demonstrates how unified catalogs (Unity Catalog, Microsoft Purview) enforce Role-Based (RBAC) and Attribute-Based (ABAC) Access Control. Illustrates dynamic column masking (e.g. hashing SSNs or credit cards based on user group membership) and dynamic row-level security (RLS) filters applied at query runtime without duplicating physical data.

**Key Architecture Points:**
- Single-Copy Governed Lakehouse: Eliminates duplicate physical tables by dynamically transforming query plans to filter rows and mask sensitive columns at runtime.
- Dynamic Column Masking (CLS): Obfuscates sensitive fields (e.g. `CASE WHEN is_member('HR_Admin') THEN ssn ELSE 'XXX-XX-' || RIGHT(ssn, 4) END`) transparently during query compilation.
- Dynamic Row-Level Security (RLS): Injects row filter predicates (e.g. `WHERE region = current_user_region()`) into Catalyst query plans to restrict rows by user authorization.
- Attribute-Based Access Control (ABAC): Dynamically applies governance policies based on tag inheritance (e.g., all columns tagged `PII.Confidential` automatically receive hashing masks).
- Enterprise Identity Integration: Natively integrates with Microsoft Entra ID and Okta SAML tokens to resolve user identity, tenant attributes, and security group memberships.
- Zero-Transcode Performance: Push-down predicate optimization ensures row filters are evaluated directly at the Parquet scan level, maintaining sub-second query response times.
- Centralized Audit Lineage: Logs every query, user session, applied mask, and data access event into tamper-evident system audit tables (`system.access.audit`).

> **Architect Note:** Creating separate physical tables or sanitized database views for different regional or permission-tiered user groups is an expensive anti-pattern that leads to massive data duplication, high ETL compute costs, and inevitable permission drift. The gold standard is Single-Copy Governed Storage: persist one canonical Gold Delta table and enforce fine-grained access control dynamically at query compilation time using centralized catalog UDFs for row filtering and column masking based on the caller's Entra ID/Okta group context.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs enterprise zero-trust security framework; selects RBAC vs. ABAC policy models; establishes global data classification taxonomies (Public, Internal, Confidential, Restricted).
- **Senior Data Engineer:** Authors centralized row-filter and column-masking SQL UDFs; benchmarks query latency with active filters; ensures filter predicates push down cleanly into Parquet readers.
- **Data Engineer:** Attaches masking policies and row filters to target Gold tables and views; verifies masking logic in test environments; maps database objects to Unity Catalog tags.
- **Data Steward:** Monitors PII discovery scan results; applies governance classification tags to sensitive columns; reviews user access audit logs to verify compliance with GDPR and HIPAA.
- **Business Analyst:** Executes standard BI and SQL queries against authorized tables without needing special views; sees properly redacted or regionally scoped data according to their assigned role.

</details>

**Under-the-Hood Technical Mechanisms:**
- Catalyst Optimizer plan rewrites injecting UDF expressions into the logical query tree prior to physical planning
- Entra ID / Okta SAML OAuth2 token resolution via `is_account_group_member()` and `current_user()` functions
- Tag-based policy inheritance propagating column masks from semantic catalog models to physical Delta tables
- Pushdown predicate evaluation at the storage scan layer filtering row groups prior to decompression
- Continuous system audit table streaming capturing every data access attempt and credential context

**Production Failure Modes & Incident Triage:**
- Catastrophic Query Slowdown on Complex RLS: Inefficient row-filter UDF causes full table scans; optimize filter UDF to avoid cross-table subqueries and ensure filter keys align with table clustering keys.
- Access Denied on Valid User: User cannot view expected rows post-reorganization; verify user's Entra ID group membership sync and check role assignment in Unity Catalog / Purview.
- Masking Bypass in BI DirectQuery: DirectQuery report shows raw values due to cached credentials; enforce credential delegation and ensure semantic model uses user identity rather than fixed service principal.

**Governance & Regulatory Compliance:**
- Full compliance with GDPR Right to Privacy and HIPAA Safe Harbor de-identification rules
- Dynamic data pseudonymization protecting customer PII while enabling aggregate analytical modeling
- Tamper-evident audit logging in `system.access.audit` satisfying SOC 2 and ISO 27001 access control audits
- Automated periodic access review (PAR) workflows to certify privilege grants every 90 days

[Back to diagrams](#diagrams)

<a id="delta-lake-under-the-hood"></a>
### How Delta Lake Works Under the Hood
**Transaction Log Protocol (_delta_log/), Checkpoint Parquet Files, State Replay, and OCC**

**Tags:** `Delta Lake` · `Storage Engine` · `_delta_log` · `ACID` · `Optimistic Concurrency Control` · `Checkpoints` · `Parquet` · `Atomic Commits` · `Time Travel` · `Log Compaction` · [📖 Official Docs](https://docs.delta.io/latest/delta-intro.html)

![How Delta Lake Works Under the Hood](../../../../../assets/whiteboards/delta_lake_mechanism.webp)

**Overview:** Deep under-the-hood architectural dissection of Delta Lake's ACID transaction protocol. Details the physical organization of the `_delta_log/` directory, monotonic JSON commit files (`000000.json`), checkpoint Parquet files (`000010.checkpoint.parquet`), log state reconstruction algorithms, cloud storage atomic commit primitives (`putIfAbsent`), Optimistic Concurrency Control (OCC), and metadata compaction.

**Key Architecture Points:**
- The _delta_log Directory: Immutable, append-only directory containing sequential JSON commits recording every state mutation (AddFile, RemoveFile, CommitInfo, SetTransaction).
- Atomic Commit Protocol: Commits rely on storage atomic primitives (Azure ADLS Gen2 atomic rename, S3 conditional `PutObject`/DynamoDB lock) to write `00000N.json` monotonically without write collisions.
- Checkpoint Parquet Files: Every 10 commits, the engine writes an aggregated snapshot checkpoint (`000010.checkpoint.parquet`) containing the complete consolidated table state, accelerating table load times.
- The _last_checkpoint Pointer: A lightweight JSON file pointing directly to the latest checkpoint file, allowing readers to avoid scanning thousands of historical JSON commits.
- Snapshot State Reconstruction: To read a table, the engine reads the latest checkpoint Parquet file and replays only the few subsequent JSON commits, building an in-memory view of active data files.
- Optimistic Concurrency Control (OCC): Assumes concurrent transactions will not conflict; checks file-level intersection between read sets and write sets before committing, retrying automatically on non-conflicting appends.
- Time Travel Mechanics: Readers can query exact historical states (`TIMESTAMP AS OF` or `VERSION AS OF`) by replaying the transaction log up to that specific commit version, enabling reliable auditability and rollback.

> **Architect Note:** Delta Lake brings transactional ACID guarantees to commodity cloud object storage. Crucially, object stores (S3, ADLS, GCS) lack multi-file transactional locking. Delta solves this by treating the transaction log as the single source of truth: data files in the directory that are not referenced by the latest log snapshot are considered non-existent. Architects must ensure automated checkpointing and periodic log cleanup (`delta.logRetentionDuration`) are maintained to prevent slow query planning caused by thousands of un-compacted JSON log files.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise data storage standards; evaluates ACID transaction durability guarantees across AWS S3 and Azure ADLS; designs multi-engine write concurrency rules.
- **Senior Data Engineer:** Analyzes Delta log internals using `_delta_log/*.json` inspection; tunes checkpoint intervals and log retention properties (`delta.logRetentionDuration`, `delta.deletedFileRetentionDuration`); troubleshoots concurrent append conflicts.
- **Data Engineer:** Executes time travel queries for point-in-time analysis and data rollback; runs `DESCRIBE HISTORY` to audit table changes; schedules routine table maintenance tasks.
- **Data Steward:** Leverages immutable transaction logs to provide tamper-evident compliance audit trails for financial regulators; verifies GDPR physical data deletion following `VACUUM`.
- **Business Analyst:** Queries historical snapshots to generate exact reproducible month-end financial reports without being affected by ongoing ETL pipeline updates.

</details>

**Under-the-Hood Technical Mechanisms:**
- Monotonic commit sequence ID generation with cloud storage atomic write primitives
- State reconstruction algorithm reconciling AddFile and RemoveFile actions into active file arrays
- Optimistic Concurrency Control (OCC) conflict detection algorithm
- Checkpoint Parquet file consolidation and CRC32 integrity validation
- Tombstone metadata lifecycle management governing file physical deletion

**Production Failure Modes & Incident Triage:**
- Slow Query Planning Time (Metadata Latency): Reading table takes 30+ seconds before execution starts; table has thousands of uncheckpointed JSON commits; run a dummy append or checkpoint write to compact the transaction log.
- ConcurrentAppendException: Multiple streaming or batch jobs commit simultaneously to the same table; configure `spark.databricks.delta.concurrency.maxRetryCommitAttempts` or partition target table to eliminate conflict overlap.
- Corrupt Table State / Missing Files: Third-party process directly deleted Parquet files from object storage bypassing Delta log; run `FSCK REPAIR TABLE` to reconcile the transaction log with physical storage.

**Governance & Regulatory Compliance:**
- 100% immutable, tamper-evident audit history of all write, update, and delete actions
- Cryptographic CRC checksums verifying metadata integrity on every commit
- Complete point-in-time reproducible auditability for SOX and financial reporting
- Compliance with GDPR right-to-be-forgotten verified by checking RemoveFile tombstone expiration

[Back to diagrams](#diagrams)

<a id="lakehouse-acid-concurrency"></a>
### Lakehouse ACID Concurrency & Write Conflict Resolution Matrix
**Optimistic Concurrency Control (OCC), Conflict Scenarios, and Serializable vs WriteSerializable Isolation**

**Tags:** `ACID` · `Concurrency Control` · `Optimistic Concurrency Control` · `OCC` · `Write Conflicts` · `Serializable` · `WriteSerializable` · `Delta Lake` · `Isolation Levels` · [📖 Official Docs](https://docs.delta.io/latest/concurrency-control.html)

![Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](../../../../../assets/whiteboards/lakehouse_acid_concurrency.webp)

**Overview:** Exhaustive technical breakdown of Lakehouse ACID concurrency control and write conflict arbitration. Details the Optimistic Concurrency Control (OCC) conflict detection algorithm, conflict matrices across concurrent write operations (Append vs Append, Append vs Update, Update vs Delete, Concurrent Compaction), and the critical distinctions between WriteSerializable and Serializable isolation levels.

**Key Architecture Points:**
- Optimistic Concurrency Control (OCC) Flow: 1) Record Start Snapshot -> 2) Perform In-Memory Computations -> 3) Attempt Atomic Commit -> 4) Check for Conflicts -> 5) Retry on Non-Conflicting Changes.
- Conflict Detection Matrix: Concurrently appending data never conflicts with another concurrent append; an UPDATE or DELETE conflicting with files modified by another transaction triggers a `ConcurrentAppendException` or `ConcurrentModificationException`.
- WriteSerializable vs Serializable Isolation: WriteSerializable (default) allows readers to see concurrent appends and permits concurrent non-overlapping updates; Serializable enforces strict serial ordering, failing any transaction that reads data modified concurrently.
- Non-Blocking Maintenance (OPTIMIZE): Background compaction jobs rewrite physical files but preserve logical data content; modern Delta engines resolve concurrent appends against compaction automatically without failure.
- File-Level Conflict Checking: Delta checks whether the specific physical files read or modified by transaction A overlap with the files added or removed by concurrent transaction B.
- Deletion Vectors Eliminate Conflicts: By writing small deletion bitmap files instead of rewriting base Parquet files, Deletion Vectors drastically reduce file-level write conflicts during concurrent updates.
- Retry Mechanisms: Failed transactions automatically reload the latest snapshot and re-attempt commit up to `delta.maxRetryCommitAttempts` (default 10) before bubbling errors to the user.

> **Architect Note:** High-throughput data platforms frequently execute concurrent writes: streaming micro-batches appending raw data while scheduled batch jobs execute updates, deletes, and compactions. Optimistic Concurrency Control assumes writes will succeed without locking, verifying at commit time that no data files were modified concurrently. Architects must design write operations to avoid file-level conflict intersections by partitioning write targets, utilizing Deletion Vectors, and selecting the appropriate isolation level.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise transactional isolation level standards (WriteSerializable vs Serializable); designs ingestion topologies to isolate streaming writers from batch mutation jobs.
- **Senior Data Engineer:** Investigates `ConcurrentAppendException` stack traces; tunes retry attempt parameters; designs partition schemes to eliminate file-level conflict overlap across concurrent pipelines.
- **Data Engineer:** Structures pipelines to handle idempotent retries gracefully; leverages Deletion Vectors to avoid write locks during concurrent CDC merges.
- **Data Steward:** Verifies that transactional isolation guarantees prevent dirty reads, non-repeatable reads, and phantom records in certified financial reporting tables.
- **Business Analyst:** Never experiences dirty reads or incomplete report calculations during active background data loading.

</details>

**Under-the-Hood Technical Mechanisms:**
- Read snapshot version pinning and commit timestamp validation
- File set intersection evaluation (`AddFile` / `RemoveFile` overlap algorithms)
- Cloud object storage conditional write primitives (`putIfAbsent`) preventing split-brain commits
- Automatic commit conflict retry loop with exponential backoff
- Logical data equivalence checks during concurrent compaction reconciliations

**Production Failure Modes & Incident Triage:**
- Chronic ConcurrentAppendException in Streaming Jobs: High-frequency streaming micro-batches colliding with concurrent batch jobs; increase streaming batch interval or partition the target table by date.
- ConcurrentModificationException during Simultaneous MERGE: Two ETL jobs updating identical customer records concurrently; serialize the merge jobs or use an intermediate staging table to deduplicate updates.
- Metadata Commit Timeout / S3 Lock Contention: High volume of concurrent writers overwhelming storage metadata committer; implement a messaging queue to serialize write requests to the target table.

**Governance & Regulatory Compliance:**
- Strict compliance with ACID transaction durability and isolation standards
- Tamper-evident transaction commit histories recording every commit attempt and conflict resolution
- Prevention of data corruption and partial data writes under all network failure conditions
- Auditability of all concurrent mutation events stored in transaction logs

[Back to diagrams](#diagrams)

<a id="data-vault-enterprise-architecture"></a>
### Data Vault 2.0 Architecture & Lakehouse Modeling
**Hubs, Links, Satellites: Scalable Raw Vault, Business Vault, and Information Marts**

**Tags:** `Data Vault 2.0` · `Hubs` · `Links` · `Satellites` · `Raw Vault` · `Business Vault` · `Information Marts` · `Hash Keys` · `PIT Tables` · `Bridge Tables` · [📖 Official Docs](https://datavaultalliance.com/)

![Data Vault 2.0 Architecture & Lakehouse Modeling](../../../../../assets/whiteboards/data_vault_enterprise_architecture.webp)

**Overview:** Comprehensive reference architecture of Data Vault 2.0 designed for modern enterprise lakehouses. Details the 3 core structural components: Hubs (core business concepts), Links (relationships and transactions), and Satellites (descriptive context and historical tracking). Explores the complete journey from Raw Vault ingestion through Business Vault enrichment (Point-in-Time PIT tables, Bridge tables) to consumer-facing Information Marts (star schemas).

**Key Architecture Points:**
- The 3 Core Structural Components: Hubs (unique business keys), Links (unit of work relationships/transactions between Hubs), and Satellites (temporal descriptive attributes).
- Zero Business Rules in Raw Vault: Raw Vault captures raw data exactly as emitted by source systems, maintaining 100% auditability and source system fidelity.
- Deterministic Hash Keys: Primary and foreign keys are generated using deterministic cryptographic hashes (SHA-256) of business keys, enabling fully parallel ingestion without database sequence locks.
- HashDiff Attribute Change Detection: Satellites compute a cryptographic hash of all descriptive attributes (`HashDiff`); new satellite records are inserted only when the HashDiff changes.
- Business Vault Layer: Applies enterprise business logic, calculations, and deduplication rules; includes Point-in-Time (PIT) snapshot tables and Bridge tables to optimize join performance.
- Information Marts (Consumer Layer): Star schemas and dimensional views generated directly from the Business Vault, providing business users with familiar, fast reporting structures.
- 100% Auditability & Lineage: Every table includes `LoadDate` and `RecordSource` metadata columns, establishing complete legal traceability from source database to executive report.

> **Architect Note:** Data Vault 2.0 solves the agile dilemma of traditional data warehousing: how to absorb constant source system changes without breaking existing downstream pipelines. By decoupling business keys (Hubs), relationships (Links), and context (Satellites), Data Vault allows engineers to ingest new source systems in parallel with zero dependency bottlenecks. However, raw Data Vault tables are NOT designed for direct end-user reporting. Architects must mandate an Information Mart layer (star schemas) powered by Point-in-Time (PIT) tables to provide sub-second analytical performance.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs enterprise Data Vault standards; selects hashing algorithms; defines integration boundaries across dozens of disparate enterprise source systems; designs PIT table refresh strategies.
- **Senior Data Engineer:** Authors automated Data Vault code generation macros (using dbtvault / AutomateDV); optimizes HashDiff calculations; tunes multi-satellite joins in Point-in-Time tables.
- **Data Engineer:** Builds parallel ingestion pipelines loading Hubs, Links, and Satellites simultaneously; manages schema evolution when new source attributes are introduced by creating new Satellites.
- **Data Steward:** Relies on the 100% auditable Raw Vault ledger to trace every historical data attribute back to its exact source system, timestamp, and load batch.
- **Business Analyst:** Queries business-friendly Information Marts without needing to navigate the complex multi-table joins of the underlying Raw Vault.

</details>

**Under-the-Hood Technical Mechanisms:**
- Deterministic SHA-256 hash key generation over concatenated business keys
- HashDiff delta detection algorithm identifying modified satellite records
- Point-in-Time (PIT) snapshot table construction resolving historical effective dates
- Bridge table optimization pre-joining complex multi-link relationship structures
- Parallel ingestion orchestration loading Hubs and Links concurrently

**Production Failure Modes & Incident Triage:**
- High Join Overhead in BI Queries: Analysts attempting to write queries directly against Raw Vault, joining 15 Satellites; enforce Information Mart layer and build Point-in-Time (PIT) tables to pre-resolve temporal joins.
- Hash Collision Hazard: Using legacy MD5 or short hashes with billions of records; mandate SHA-256 with standard string normalization (`TRIM(UPPER(key))`) to eliminate collision risks.
- Storage Explosion from Rapid Satellite Inserts: Source system sends frequent updates with unchanged data; verify HashDiff logic excludes volatile timestamps and system metadata columns.

**Governance & Regulatory Compliance:**
- 100% immutable, non-destructive audit history of all enterprise source system data
- Complete legal traceability backed by mandatory LoadDate and RecordSource metadata
- Compliance with strict financial and banking regulations (BCBS 239, Basel III)
- Auditable right-to-be-forgotten deletion workflows managed via specialized GDPR satellite masking

[Back to diagrams](#diagrams)

### Enterprise Banking Risk, ALM & BCBS 239 Lakehouse

*Core Ledger Ingestion, Medallion Risk Data Mart, IFRS 9 ECL & IRRBB Monte Carlo Simulations*

![Enterprise Banking Risk, ALM & BCBS 239 Lakehouse](../../../../../assets/whiteboards/banking_risk_alm_bcbs239_architecture.webp)
