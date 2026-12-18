# azure-cheat-sheet whiteboards

[Full ecosystem catalog](https://github.com/santoshjammi29/moderndataengineer/blob/main/docs/whiteboard_diagrams/README.md)

## Diagrams

- [Microsoft Fabric Unified Architecture & OneLake](#fabric-onelake-architecture)
- [Power BI Direct Lake Mode & VertiPaq Semantic Engine](#powerbi-direct-lake-vertipaq)
- [Power BI DAX Engine Mechanics & Context Transition](#powerbi-dax-engine-context)
- [Microsoft Fabric OneLake Shortcuts & Direct Lake Mode](#fabric-onelake-direct-lake-architecture)
- [Azure Data Factory Enterprise Hybrid Ingestion Architecture](#adf-hybrid-integration-runtime)
- [Real-Time Event Streaming & Kafka Architecture](#kafka-event-streaming-pipeline)
- [Enterprise RAG & Vector Data Architecture](#rag-vector-search-data-pipeline)
- [Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](#lakehouse-bcdr-failover)
- [Governed Agentic AI & Enterprise Vector Search Pipeline with ACL Propagation](#governed-agentic-rag-pipeline)
- [Microsoft Purview Enterprise Governance Architecture](#purview-governance-catalog)
- [Spark Structured Streaming State Store & Watermarking Mechanics](#spark-streaming-state-store)

<a id="fabric-onelake-architecture"></a>
### Microsoft Fabric Unified Architecture & OneLake
**Single SaaS Lakehouse with Zero Data Duplication, Multi-Engine Compute, and Cross-Cloud Shortcuts**

**Tags:** `Microsoft Fabric` · `OneLake` · `Delta Lake` · `Direct Lake` · `Shortcuts` · `Synapse Data Warehouse` · `Fabric Spark` · `Purview` · `V-Order` · `Capacity Units` · [📖 Official Docs](https://learn.microsoft.com/en-us/fabric/onelake/onelake-overview)

![Microsoft Fabric Unified Architecture & OneLake](../../../../assets/whiteboards/fabric_onelake_architecture.webp)

**Overview:** Enterprise-grade SaaS data lakehouse unifying disparate storage accounts into a single hierarchical OneLake namespace (onelake.dfs.fabric.microsoft.com). Eliminates physical data silos by providing zero-copy shortcuts to AWS S3, Google Cloud Storage, and ADLS Gen2, while enabling native multi-engine compute (Spark, Synapse DW, Power BI Direct Lake, KQL Eventhouse, and Data Factory) over standardized Delta Parquet with proprietary V-Order read optimization.

**Key Architecture Points:**
- Single Unified Namespace: Exactly one OneLake per Microsoft Entra tenant, exposing an ADLS Gen2-compatible DFS endpoint (https://onelake.dfs.fabric.microsoft.com).
- Zero Data Duplication via Shortcuts: Virtual directory links point to internal workspace folders or external clouds (AWS S3 IAM roles, GCS service accounts, ADLS Gen2) with zero data movement.
- V-Order Parquet Layout: Proprietary write-time sorting algorithm that reorders row groups and dictionary pages to match Power BI VertiPaq's in-memory columnar layout for zero-transcode memory paging.
- Multi-Engine Interoperability: Native Delta transaction log compatibility allows Fabric Spark, T-SQL Synapse Warehouse, KQL Eventhouse, and Power BI Direct Lake to read and write against identical Delta tables.
- Capacity Unit (CU) Smoothing & Throttling: Fabric dynamically smooths bursty compute spikes over 24-hour evaluation cycles; sustained overconsumption triggers HTTP 429 throttling managed via Fabric Capacity Metrics.
- Eventhouse Delta Synchronization: Real-time KQL telemetry availability in OneLake is forward-looking; newly ingested streaming data is materialized as Delta Parquet without retroactively converting historical records.
- Unified Purview Governance: Native bidirectional integration with Microsoft Purview for automated PII discovery, sensitivity labeling, and cross-workspace audit lineage.

> **Architect Note:** OneLake establishes the single tenant data plane: Workspaces function as logical domain containers and RBAC boundaries, while Capacities (F-SKUs) decouple billing and compute pooling from physical storage. Cross-cloud shortcuts virtualize external storage without egress fees during idle states, but multi-hop shortcut chaining (>2 hops) must be strictly forbidden to avoid metadata lease expiration and latency amplification. Capacity smoothing averages burst consumption over a 24-hour window, preventing transient ETL spikes from triggering throttling.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Defines enterprise workspace topology and domain boundaries; determines capacity sizing (F64 vs F128) based on peak concurrent Spark and semantic model workloads; establishes zero-trust network boundaries with Managed Private Endpoints and conditional access policies.
- **Senior Data Engineer:** Tunes Spark delta write configurations to enforce V-Order optimization (`spark.sql.parquet.vorder.enabled=true`); profiles OneLake REST API throughput; optimizes Delta log retention and compaction schedules to keep file counts under 10,000 per table for optimal Direct Lake performance.
- **Data Engineer:** Authors Data Factory copy pipelines and Fabric Spark notebooks; creates and manages OneLake shortcuts linking legacy Azure Blob or S3 buckets into Lakehouse Bronze tables; handles schema evolution during Delta appends.
- **Data Steward:** Maintains data classification and sensitivity labels across OneLake workspaces; reviews Purview Hub lineage graphs to track data movement from operational sources to executive reporting; configures workspace access control roles (Admin, Member, Contributor, Viewer).
- **Business Analyst:** Queries Lakehouse SQL analytics endpoints using familiar T-SQL syntax without spinning up dedicated compute; builds Direct Lake semantic models delivering sub-second interactive dashboard performance without waiting for scheduled data refreshes.

</details>

**Under-the-Hood Technical Mechanisms:**
- OneLake Hierarchical File System (HFS) DFS protocol translation
- V-Order columnar index page restructuring during Parquet file serialization
- Cross-cloud AWS STS AssumedRole credential delegation for S3 shortcuts
- Capacity Unit smoothing and burndown time-window algorithm
- Eventhouse Delta sync daemon materializing KQL shards into standard Delta tables

**Production Failure Modes & Incident Triage:**
- Capacity Throttling (HTTP 429 / Query Rejected): Inspect Fabric Capacity Metrics app to identify rogue runaway Spark notebooks or Cartesian DirectQuery calls; enable autoscale or scale SKU tier.
- Direct Lake Fallback to DirectQuery: Triggered if Delta table exceeds F-SKU memory limits or contains unsupported features (RLS, complex calculated columns, >10k files); run `OPTIMIZE` and push calculated logic upstream into Delta.
- Shortcut Authentication Expiration: Cloud provider credential rotation breaks external shortcut; re-authenticate cloud connection credentials in Fabric Admin Portal and verify IAM trust policies.

**Governance & Regulatory Compliance:**
- Microsoft Purview Hub automated classification and sensitivity label inheritance
- Entra ID Conditional Access and workspace RBAC isolation
- Detailed audit logging captured in Microsoft 365 Unified Audit Log (UAL) and Azure Monitor
- GDPR right-to-be-forgotten executed via Delta ACID DELETE followed by VACUUM with retention overrides

[Back to diagrams](#diagrams)

<a id="powerbi-direct-lake-vertipaq"></a>
### Power BI Direct Lake Mode & VertiPaq Semantic Engine
**Memory-Mapped Delta Parquet vs Legacy Import and DirectQuery Modes**

**Tags:** `Power BI` · `Direct Lake` · `VertiPaq` · `DAX` · `Fabric Semantic Model` · `Delta Parquet` · `Import vs DirectQuery` · `V-Order` · `Framing` · [📖 Official Docs](https://learn.microsoft.com/en-us/power-bi/enterprise/directlake-overview)

![Power BI Direct Lake Mode & VertiPaq Semantic Engine](../../../../assets/whiteboards/powerbi_direct_lake_vertipaq.webp)

**Overview:** Groundbreaking semantic modeling architecture that eliminates the historical trade-off between performance (Import mode) and data freshness (DirectQuery mode). Direct Lake enables the VertiPaq analytics engine to memory-map Delta Parquet columnar chunks directly from OneLake storage into memory on-demand. When combined with V-Order sorted Parquet, it achieves sub-second DAX analytical queries over billions of rows without duplicating data into proprietary Analysis Services model files.

**Key Architecture Points:**
- Zero Data Duplication: Reads Delta Parquet files directly from OneLake without importing or duplicating data into proprietary Power BI .pbix/Analysis Services storage.
- Columnar On-Demand Memory Paging: VertiPaq pages individual column chunks into RAM only when referenced by visual DAX queries, keeping memory footprints strictly proportional to active measures.
- V-Order Acceleration: Delta Parquet files written with V-Order sorting have physical row-group column orders matching VertiPaq in-memory structures, enabling zero-CPU transcoding upon paging.
- Framing Snapshot Isolation: Direct Lake 'frames' a specific Delta table transaction version, ensuring consistent report visuals during concurrent ETL writes until an explicit refresh or automatic sync advances the frame.
- Fallback Circuit Breaker: If memory limits are exceeded, Delta table contains unsupported data types, or row-level security (RLS) is applied at the Lakehouse level, the engine seamlessly falls back to DirectQuery mode.
- Sub-Second Analytical Latency: Delivers equivalent or superior query response times compared to classic in-memory Import mode, while reflecting upstream Delta Lake commits within seconds.

> **Architect Note:** Direct Lake fundamentally transforms enterprise BI economics by eliminating memory-hungry scheduled import refreshes and fragile DirectQuery relational translation layers. However, architects must design semantic models around capacity memory limits: if a query requires paging more columns than the F-SKU memory limit allows, or if table metadata is fragmented, the model silently falls back to DirectQuery, causing sudden query latency degradation. Enforce strict gold-layer star schema modeling with pre-aggregated dimension tables to keep active working sets compact.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes semantic layer standards; sizes Fabric capacity tiers to ensure peak concurrent dashboard usage remains within VertiPaq memory boundaries; establishes fallback monitoring and alert thresholds.
- **Senior Data Engineer:** Profiles DAX queries using DAX Studio and Server Timings; tunes upstream Delta tables using `OPTIMIZE ... VORDER` and sets target file sizes to 500MB-1GB to maximize column chunk paging efficiency.
- **Data Engineer:** Maintains clean, consolidated Delta tables in the Gold lakehouse layer; orchestrates pipeline completion notifications to trigger semantic model framing refresh API calls (`POST /models/{id}/refresh`).
- **Data Steward:** Implements Row-Level Security (RLS) and Object-Level Security (OLS) directly within the Power BI semantic model rather than the SQL endpoint to avoid inadvertent DirectQuery fallbacks.
- **Business Analyst:** Designs rich interactive dashboards with dozens of visuals without fearing slow load times; builds complex DAX measures over massive multi-billion row transaction fact tables with zero refresh lag.

</details>

**Under-the-Hood Technical Mechanisms:**
- VertiPaq memory-mapped column chunk loading via OneLake REST paging
- Delta Log transaction version framing and snapshot lease acquisition
- V-Order dictionary encoding alignment and zero-transcode memory transfer
- DirectQuery fallback routing engine and query translation dispatch
- Fabric Capacity Memory throttling and Least-Recently-Used (LRU) column eviction

**Production Failure Modes & Incident Triage:**
- Silent DirectQuery Fallback: Caused by exceeding capacity memory limits, file count > 10,000, or lakehouse-level RLS; check Fabric Capacity Metrics app, compact small files via `OPTIMIZE`, and verify semantic model configuration.
- Visual Memory Limit Exceeded: High-cardinality columns (e.g. GUIDs, raw timestamps) paged into VertiPaq; remove unneeded high-cardinality keys from semantic model and replace with integer surrogate keys.
- Out-of-Sync Visuals During Active Writes: Long-running framing lease keeps old Delta version active; invoke semantic model refresh API or enable automatic sync in dataset settings.

**Governance & Regulatory Compliance:**
- Model-level Row-Level Security (RLS) and Object-Level Security (OLS) role mappings
- Purview automated lineage tracing from Power BI visual fields down to OneLake Delta columns
- Microsoft Entra ID token pass-through for secured OneLake file access
- Compliance with data residency policies since data remains within OneLake tenant boundaries

[Back to diagrams](#diagrams)

<a id="powerbi-dax-engine-context"></a>
### Power BI DAX Engine Mechanics & Context Transition
**Formula Engine vs Storage Engine (VertiPaq) Mechanics, xmSQL Generation, and Context Transition**

**Tags:** `DAX` · `Power BI` · `VertiPaq` · `Formula Engine` · `Storage Engine` · `Context Transition` · `CALCULATE` · `xmSQL` · `Query Optimization` · [📖 Official Docs](https://learn.microsoft.com/en-us/dax/dax-overview)

![Power BI DAX Engine Mechanics & Context Transition](../../../../assets/whiteboards/powerbi_dax_engine_context.webp)

**Overview:** Architectural breakdown of the dual-engine execution model powering DAX analytical queries: the single-threaded Formula Engine (FE) and the highly parallel, in-memory Storage Engine (SE / VertiPaq). Details the internal transition mechanism where `CALCULATE()` and `CALCULATETABLE()` transform existing Row Contexts into equivalent Filter Contexts, triggering SE xmSQL queries, data cache lookups, and callback evaluations.

**Key Architecture Points:**
- Dual-Engine Architecture: Queries are coordinated by the Formula Engine (FE - single-threaded, executes complex logic, Janino bytecode) and executed by the Storage Engine (SE / VertiPaq - multi-threaded, scans compressed column indexes).
- Context Transition Mechanism: `CALCULATE()` inspects all active Row Contexts (from iteration loops or calculated columns) and converts each current row value into an equivalent Filter Context predicate.
- xmSQL Generation: The Storage Engine translates filter contexts into internal xmSQL queries to scan VertiPaq compressed dictionaries, utilizing SIMD parallelism across multiple CPU cores.
- VertiPaq Data Cache: SE caches query results in an ephemeral cache; identical or subset DAX queries retrieve results directly from memory without re-scanning column partitions.
- Formula Engine Callback Bottleneck: Non-sargable functions or complex conditional logic inside SE scans force the Storage Engine to invoke the Formula Engine row-by-row (CallbackDataID), severely degrading query latency.
- Expanded Tables Concept: Filter Context applied to a table automatically expands across active 1-to-many relationships, filtering related fact and dimension tables along the relationship chain.

> **Architect Note:** High-concurrency enterprise BI solutions depend on shifting computational weight from the single-threaded Formula Engine into the multi-threaded Storage Engine. When measures invoke `CALCULATE` inside large iterative loops (e.g. `SUMX`), Context Transition forces row-by-row filter context evaluation, collapsing parallelism and triggering catastrophic CPU bottlenecks. Enterprise semantic models must replace iterative context transitions with set-based matrix calculations and pre-aggregated dimensional views.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise DAX coding guidelines; designs star schema relationships to prevent ambiguous bi-directional cross-filtering; audits memory and CPU consumption across shared Analysis Services / Fabric capacities.
- **Senior Data Engineer:** Profiles slow report pages using DAX Studio; analyzes Server Timings (FE vs SE duration); eliminates CallbackDataIDs by refactoring complex logic into native SE operations or pushing transformations upstream into the Lakehouse.
- **Data Engineer:** Pre-aggregates high-cardinality transactional attributes and calculates common business metrics in the Gold Delta tables to reduce VertiPaq memory pressure and eliminate expensive runtime DAX computations.
- **Data Steward:** Maintains centralized calculation definitions in master semantic models (certified datasets) to guarantee single-version-of-truth business metrics across all corporate reporting tools.
- **Business Analyst:** Masters the difference between Row Context and Filter Context; writes efficient measures using `CALCULATE`, `KEEPFILTERS`, and time intelligence functions (`DATESYTD`, `SAMEPERIODLASTYEAR`) without triggering unintended filter overrides.

</details>

**Under-the-Hood Technical Mechanisms:**
- Row Context to Filter Context translation matrix via CALCULATE
- xmSQL internal query compilation and execution across VertiPaq partitions
- Storage Engine Data Cache hashing and hit/miss evaluation
- CallbackDataID invocation when SE encounters unsupported expressions
- Expanded table semantic filtering across active one-to-many relationships

**Production Failure Modes & Incident Triage:**
- High Formula Engine Duration (>50% FE time in DAX Studio): Caused by iterating over large tables with nested CALCULATE or complex IF/SWITCH conditions; rewrite using set-based SUMMARIZECOLUMNS or push calculated columns to lakehouse.
- Memory Grant Exhaustion: Heavy visual matrices cross-joining multiple high-cardinality dimensions; introduce TopN filtering, disable 'Show items with no data', and optimize relationship cardinality.
- Incorrect Totals in Matrix Visuals: Measure relies on row context that does not exist at total/subtotal summary rows; rewrite measure using `HASONEVALUE()` or `SELECTEDVALUE()` with explicit aggregation fallbacks.

**Governance & Regulatory Compliance:**
- Centralized metric governance via Certified and Promoted semantic models
- Role-based DAX security filters enforcing tenant and regional data isolation
- Audit logging of DAX query execution times via Azure Log Analytics and Purview Insights
- Prevention of unauthorized data exposure through strict relationship cross-filtering rules

[Back to diagrams](#diagrams)

<a id="fabric-onelake-direct-lake-architecture"></a>
### Microsoft Fabric OneLake Shortcuts & Direct Lake Mode
**Cross-Cloud Zero-Copy Virtualization, ADLS/S3/GCS Integration, and Direct Lake Paging**

**Tags:** `OneLake Shortcuts` · `Direct Lake` · `Cross-Cloud` · `AWS S3` · `Google Cloud Storage` · `ADLS Gen2` · `Storage Virtualization` · `Zero Copy` · `Federation` · [📖 Official Docs](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)

![Microsoft Fabric OneLake Shortcuts & Direct Lake Mode](../../../../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp)

**Overview:** Deep architectural integration between OneLake's cross-cloud storage virtualization (Shortcuts) and Power BI Direct Lake mode. Illustrates how OneLake maps external object stores (Amazon S3, Google Cloud Storage, Azure Data Lake Gen2) into the Fabric unified namespace with zero data egress or duplication, enabling VertiPaq to execute Direct Lake queries directly across federated multi-cloud data lakes.

**Key Architecture Points:**
- Cross-Cloud Virtualization: External S3 buckets and GCS storage buckets appear as native folders inside OneLake workspaces with zero physical data movement.
- Credential Delegation: Leverages AWS IAM roles with Web Identity Federation and Google Cloud Service Account federation for zero-secret, token-based cloud authentication.
- Direct Lake Over Shortcuts: Power BI Direct Lake can query Delta tables physically residing in AWS S3 or ADLS Gen2 via OneLake shortcut pointers with full VertiPaq acceleration.
- Metadata-Only Synchronization: OneLake maintains lightweight metadata pointers and caches Parquet file footers, minimizing cross-cloud REST calls during query planning.
- Egress Cost Optimization: Data is streamed across clouds only when specific column chunks are paged into memory by active queries, eliminating massive bulk data egress fees.
- Multi-Tenant Workspace Boundaries: Shortcuts can cross workspace boundaries internally, allowing domain teams to share curated gold tables without duplicating storage or compute.

> **Architect Note:** Shortcuts provide the ultimate anti-lock-in mechanism for enterprise data platforms, virtualizing external cloud lakes into a single unified analytical plane. However, cross-cloud Direct Lake queries are subject to internet/cloud-interconnect network latencies. For mission-critical dashboards requiring sub-second response times, architects must implement automated cache warming or schedule selective Delta cloning for high-frequency dimensional tables, while leaving multi-terabyte transactional tables virtualized via S3 shortcuts.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Architects multi-cloud enterprise data federation; establishes AWS STS and GCP workload identity federation trust relationships; evaluates cross-cloud network throughput and interconnect bandwidth (ExpressRoute / Direct Connect).
- **Senior Data Engineer:** Monitors cross-cloud network latency and Delta log resolution times; ensures external S3 Delta tables maintain valid transaction checkpoints to avoid thousands of remote JSON log fetches during Direct Lake initialization.
- **Data Engineer:** Configures and manages OneLake shortcuts using the Fabric REST API and PowerShell/Python SDKs; sets up automated health checks to verify external cloud bucket reachability.
- **Data Steward:** Maintains unified governance policies across clouds; ensures Microsoft Purview scans external shortcut targets to apply consistent enterprise classification and data retention rules.
- **Business Analyst:** Builds cross-cloud executive dashboards combining real-time AWS operational telemetry with Azure financial data in a single unified Power BI report with zero manual data stitching.

</details>

**Under-the-Hood Technical Mechanisms:**
- AWS STS AssumeRoleWithWebIdentity token exchange for S3 shortcut mounting
- GCS Workload Identity Federation credential translation
- OneLake metadata lease caching and remote Parquet footer pre-fetching
- Direct Lake remote columnar paging through virtualized DFS endpoints
- Internal workspace shortcut pointer resolution within tenant boundaries

**Production Failure Modes & Incident Triage:**
- Shortcut Access Denied (HTTP 403): External cloud IAM role trust policy expired, deleted, or missing s3:GetObject/s3:ListBucket permissions; re-verify cloud federation trust policy.
- Direct Lake Fallback Due to Remote Latency: Cross-cloud network latency spikes cause metadata fetch timeout; configure Azure ExpressRoute / AWS Direct Connect or replicate latency-sensitive dimensions locally.
- Delta Log Inconsistency: External Spark job writes Delta commits with incompatible reader/writer version; standardize Delta protocol versions across Databricks, EMR, and Fabric.

**Governance & Regulatory Compliance:**
- Cross-cloud audit logging linking OneLake access events to AWS CloudTrail and GCP Cloud Audit Logs
- Microsoft Purview unified data classification across internal and shortcut storage locations
- Strict compliance with regional data residency laws by verifying shortcut targets remain within approved geographic regions
- Zero-trust credential lifecycle management using short-lived OIDC tokens

[Back to diagrams](#diagrams)

<a id="adf-hybrid-integration-runtime"></a>
### Azure Data Factory Enterprise Hybrid Ingestion Architecture
**Control Plane vs Data Plane, Self-Hosted Integration Runtime (SHIR), and Private Endpoints**

**Tags:** `Azure Data Factory` · `SHIR` · `Integration Runtime` · `Hybrid Cloud` · `Private Endpoints` · `Data Management Gateway` · `ExpressRoute` · `Data Integration Units` · [📖 Official Docs](https://learn.microsoft.com/en-us/azure/data-factory/create-self-hosted-integration-runtime)

![Azure Data Factory Enterprise Hybrid Ingestion Architecture](../../../../assets/whiteboards/adf_hybrid_architecture.webp)

**Overview:** Enterprise hybrid data integration topology separating the ADF cloud Control Plane from secure, on-premises/cloud-isolated Data Planes. Focuses on the Self-Hosted Integration Runtime (SHIR) high-availability multi-node clustering, outbound-only HTTPS relay communication over port 443 via Azure Service Bus, Data Integration Unit (DIU) throughput sizing, and Managed Virtual Network private endpoint connectivity.

**Key Architecture Points:**
- Control Plane vs Data Plane Separation: Pipeline definitions, scheduling, and monitoring reside in the ADF cloud management plane; actual data bytes flow exclusively through the Integration Runtime data plane.
- Zero Inbound Firewall Ports: SHIR nodes establish encrypted outbound-only HTTPS connections (port 443) to Azure Service Bus relay endpoints, adhering to strict corporate security policies.
- High-Availability SHIR Clustering: Up to 4 physical or virtual worker nodes can be paired into a single logical SHIR cluster, supporting automatic failover and active-active task load balancing.
- Data Integration Units (DIUs): Configurable compute allocation parameter for cloud copy activities; dynamically allocates CPU and network bandwidth slices to optimize data transfer throughput.
- Managed VNet & Private Endpoints: Cloud-native execution utilizes ADF Managed VNet Integration Runtime, communicating with storage accounts and databases through private IPs, bypassing public internet routes.
- Staged Copy Optimization: High-latency hybrid copy activities utilize intermediate cloud staging (blob/ADLS Gen2) with polybase/bulk insert acceleration to minimize transactional lock times on on-prem databases.

> **Architect Note:** In enterprise environments, data security mandates that zero inbound firewall ports be opened to corporate networks. ADF achieves this via SHIR agent nodes establishing outbound TLS connections to Azure Service Bus relays. Architects must design SHIR clusters with N+1 high availability across separate failure domains, size host VM memory to support concurrent copy buffers, and configure Managed VNet Private Endpoints for cloud data stores (ADLS Gen2, Snowflake, Synapse) to prevent telemetry from traversing public internet backbones.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs hybrid networking architecture (VPN / ExpressRoute); provisions SHIR node clusters across on-prem data centers; approves network security groups (NSGs) and managed private endpoint configurations.
- **Senior Data Engineer:** Tunes Copy Activity performance parameters (DIUs, degree of copy parallelism, batch size); configures staged copy buffers; monitors SHIR host node CPU, memory, and concurrent job slot utilization.
- **Data Engineer:** Builds parameterized ADF pipelines, linked services, and datasets; configures tumbling window and event-based triggers; sets up automated pipeline failure alert notifications.
- **Data Steward:** Enforces authentication standards using Managed Identities and Azure Key Vault linked services, eliminating plain-text credentials in pipeline JSON definitions.
- **Business Analyst:** Tracks operational ingestion schedules to confirm enterprise ERP/CRM data arrives in the lakehouse within agreed business SLA windows.

</details>

**Under-the-Hood Technical Mechanisms:**
- Outbound TLS 1.3 polling over Azure Service Bus relay channels
- SHIR node gossip protocol and active-active task dispatching
- DIU dynamic buffer allocation and TCP window scaling
- Azure Private Link DNS zone resolution and virtual network interface mapping
- Credential encryption at rest on SHIR nodes using DPAPI (Data Protection API)

**Production Failure Modes & Incident Triage:**
- SHIR Node Disconnection / Gateway Offline: Host VM networking interrupted or machine rebooted; verify SHIR service (`diahost.exe`) status, check outbound port 443 connectivity to `*.servicebus.windows.net`, and failover to secondary node.
- Copy Activity Queueing / High Concurrency Starvation: Concurrent pipeline runs exceed SHIR cluster task limits; scale out by adding nodes to cluster or increase `maxConcurrentJobsLimit` per node.
- Throughput Bottleneck / Slow Hybrid Copy: High latency over WAN without staging; enable 'Staged Copy' via ADLS Gen2, increase DIU allocation, and partition source table queries using physical slice columns.

**Governance & Regulatory Compliance:**
- Zero-trust credential storage using Azure Key Vault secrets and system-assigned Managed Identities
- Data in transit encrypted using TLS 1.2+; data at rest encrypted using customer-managed keys (CMK)
- Comprehensive pipeline audit and execution logs forwarded to Azure Log Analytics
- Compliance with data sovereignty mandates by pinning SHIR runtime execution to geographic regions

[Back to diagrams](#diagrams)

<a id="kafka-event-streaming-pipeline"></a>
### Real-Time Event Streaming & Kafka Architecture
**Distributed Broker Clusters, KRaft Consensus, Partitioning, and Consumer Rebalance Protocols**

**Tags:** `Apache Kafka` · `Event Streaming` · `KRaft` · `Partitions` · `Consumer Groups` · `Zero-Copy` · `Page Cache` · `Exactly-Once` · `Producer Idempotence` · [📖 Official Docs](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html)

![Real-Time Event Streaming & Kafka Architecture](../../../../assets/whiteboards/kafka_event_streaming_pipeline.webp)

**Overview:** Production event streaming architecture illustrating high-throughput, fault-tolerant publish-subscribe messaging with Apache Kafka. Details the distributed commit log, KRaft metadata quorum consensus (replacing ZooKeeper), partition leader/follower replication (In-Sync Replicas), OS page-cache memory mechanics, Linux sendfile() zero-copy data transfer, consumer group cooperative sticky rebalance protocols, and end-to-end exactly-once processing (EOS).

**Key Architecture Points:**
- Distributed Commit Log: Topics are partitioned into immutable, ordered sequence of records, providing horizontal scale-out and sequential disk I/O performance.
- KRaft Quorum Consensus: Native Raft metadata protocol eliminates external ZooKeeper dependencies, enabling sub-second controller failovers and millions of partitions per cluster.
- Zero-Copy Data Transfer: Utilizes Linux OS page cache and the `sendfile()` system call to bypass user-space memory copying, streaming network packets directly from disk cache to NIC buffers.
- In-Sync Replicas (ISR) & Quorum Writes: Partition leaders replicate records to followers; `min.insync.replicas` and `acks=all` guarantee zero data loss during broker crashes.
- Consumer Group Parallelism: Partitions are exclusively assigned across consumers within a consumer group; consumer count cannot exceed partition count for a single group.
- Cooperative Sticky Rebalance: Incremental rebalancing avoids 'stop-the-world' consumer freezes by revoking and reassigning only the specific partitions migrating between consumer instances.
- Compacted Topics: Log compaction retains only the latest record value per key, enabling Kafka to serve as an immutable state-store changelog for downstream materialized views.

> **Architect Note:** Kafka is a distributed append-only commit log, not a simple message queue. Architectural throughput is fundamentally governed by partition count and consumer group parallelism. Architects must plan partition sizing based on target throughput (1 MB/sec per partition rule of thumb) and disk retention policies. Producer idempotence (`acks=all`, `enable.idempotence=true`) must be standardized to prevent duplicate records during network transient retries, and schema registries must be mandated to prevent poison pill messages from breaking downstream consumers.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Sizes Kafka cluster infrastructure (broker count, disk IOPS, network NIC bandwidth); defines multi-datacenter disaster recovery and replication topologies (MirrorMaker 2); establishes enterprise schema governance policies.
- **Senior Data Engineer:** Tunes producer batching (`linger.ms`, `batch.size`, `compression.type=zstd`); configures consumer socket buffers (`fetch.min.bytes`, `max.poll.interval.ms`); monitors consumer group lag using Burrow or Prometheus metrics.
- **Data Engineer:** Builds Kafka producers and consumers using Java/Python or Kafka Connect; integrates Schema Registry (Avro/Protobuf/JSON Schema) for strict contract validation; handles dead-letter queues (DLQ) for malformed payloads.
- **Data Steward:** Governs topic schema evolution rules (BACKWARD, FORWARD, FULL); audits message payloads for sensitive PII data; enforces topic access control lists (ACLs) using mTLS and SASL/SCRAM.
- **Business Analyst:** Monitors business event freshness and real-time transaction processing velocity on executive operational monitoring dashboards.

</details>

**Under-the-Hood Technical Mechanisms:**
- OS Page Cache write-through and sendfile() DMA zero-copy kernel transfer
- KRaft metadata replication state machine and leader election quorum
- Partition leader/follower fetch replica protocol and High Watermark advancement
- CooperativeStickyAssignor incremental rebalance protocol
- Two-phase commit transactional coordinator protocol for Exactly-Once Semantics (EOS)

**Production Failure Modes & Incident Triage:**
- Consumer Group Lag Spike / Processing Starvation: Slow processing per record or downstream database lock; scale consumer instances up to partition count, increase `max.poll.interval.ms`, or optimize batch write sizes.
- Stop-the-World Consumer Rebalance Storms: Consumer heartbeat timeout due to lengthy task processing; switch to Cooperative Sticky Rebalance and tune `max.poll.records` down to match processing speeds.
- Poison Pill Message Crashing Consumers: Deserialization exception kills consumer loop; implement a robust ErrorHandler with Dead Letter Topic (DLT) routing to skip malformed payloads without halting partition progress.

**Governance & Regulatory Compliance:**
- Schema Registry schema validation preventing unapproved breaking schema changes
- Fine-grained ACLs and SASL/SCRAM / mTLS authentication per topic
- End-to-end payload encryption in transit (TLS) and at rest (LUKS / EBS encryption)
- Data retention and log compaction policies enforcing compliance with data minimization laws

[Back to diagrams](#diagrams)

<a id="rag-vector-search-data-pipeline"></a>
### Enterprise RAG & Vector Data Architecture
**Document Ingestion, Chunking Strategies, Vector Indexing (HNSW), Hybrid Search, and LLM Reranking**

**Tags:** `RAG` · `Vector Search` · `Generative AI` · `HNSW` · `Embeddings` · `Hybrid Search` · `BM25` · `LLM` · `Reranker` · `Databricks Vector Search` · [📖 Official Docs](https://docs.databricks.com/en/generative-ai/vector-search.html)

![Enterprise RAG & Vector Data Architecture](../../../../assets/whiteboards/rag_vector_search_data_pipeline.webp)

**Overview:** Production Retrieval-Augmented Generation (RAG) and vector search ingestion pipeline for enterprise knowledge systems. Illustrates multi-modal document ingestion (PDFs, docs, tickets), semantic text chunking, embedding generation (BGE, OpenAI, GTE), vector database indexing using Hierarchical Navigable Small World (HNSW) graphs, hybrid retrieval (dense vector semantic search + sparse BM25 keyword search), reciprocal rank fusion (RRF), cross-encoder reranking, and MLflow evaluation.

**Key Architecture Points:**
- Unstructured Document Ingestion: Ingestion of enterprise documents (PDFs, Word docs, confluence pages, tickets) with layout-aware parsing and metadata extraction.
- Semantic Chunking Strategies: Intelligent text splitting (recursive character, markdown header, semantic boundary) with sliding window overlap (10-20%) to preserve contextual integrity.
- High-Dimensional Embedding Pipeline: Text chunks transformed into dense numerical vectors using state-of-the-art embedding models executed via scalable Spark UDFs or native AI functions.
- HNSW Graph Indexing: Hierarchical Navigable Small World index structures provide logarithmic vector search latency over millions of vectors with high recall accuracy.
- Delta-to-Vector Streaming Sync: Native Delta Lake integration automatically tracks table commits, incrementally updating the vector search index with zero manual synchronization pipelines.
- Hybrid Search & Reciprocal Rank Fusion (RRF): Blends dense vector semantic retrieval with sparse BM25 lexical keyword matching, combining conceptual relevance with exact keyword precision.
- Cross-Encoder Reranking: High-accuracy secondary scoring stage re-evaluates candidate chunks against the user query, filtering out noise before passing context to the LLM.

> **Architect Note:** Enterprise RAG architectures fail most frequently at retrieval accuracy, not LLM generation. Architects must prioritize the data engineering pipeline feeding the vector store: semantic chunking with overlapping context boundaries, embedding caching, and hybrid search. Relying solely on vector similarity misses exact keyword matches (e.g. part numbers, error codes, legal clauses); combining dense vector search with sparse BM25 keyword search via Reciprocal Rank Fusion improves retrieval relevance by over 35%.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs secure enterprise GenAI reference architectures; selects vector database and embedding models; enforces data security and tenant isolation boundaries; manages LLM token cost budgets.
- **Senior Data Engineer:** Tunes HNSW index parameters (`M`, `efConstruction`, `efSearch`); optimizes Spark embedding generation jobs using GPU clusters; designs custom chunking and metadata extraction algorithms.
- **Data Engineer:** Builds and maintains automated document ingestion pipelines; configures Delta Sync Vector Search endpoints; monitors embedding pipeline throughput and failure alerts.
- **Data Steward:** Ensures proprietary, confidential, and PII-bearing documents are filtered or masked prior to embedding; verifies vector index access controls mirror source document security permissions.
- **Business Analyst:** Interacts with internal enterprise knowledge assistants; evaluates response accuracy and factual grounding; provides feedback to fine-tune retrieval prompt engineering.

</details>

**Under-the-Hood Technical Mechanisms:**
- HNSW multi-layer graph construction with cosine/dot-product distance metrics
- Delta Change Data Feed (CDF) incremental vector index synchronization
- Reciprocal Rank Fusion (RRF) score aggregation algorithm: $RRF(d) = \sum_{m \in M} \frac{1}{60 + r_m(d)}$
- Cross-encoder transformer attention scoring for candidate chunk reranking
- MLflow automated LLM evaluation metrics (groundedness, relevance, toxicity)

**Production Failure Modes & Incident Triage:**
- Context Truncation / Chunk Boundary Split: Important answers split across two chunks causing LLM to miss the complete context; implement sliding window overlap (150 tokens) and header-preserving markdown splitters.
- Vector Index Synchronization Lag: Changes committed to the source Delta table not appearing in vector search results; inspect Vector Search endpoint status and verify Delta Change Data Feed is enabled on the source table.
- Keyword Precision Miss in Dense Search: Search for specific product code ('SN-90210') returns irrelevant semantic matches; implement hybrid search combining BM25 keyword matching with vector embeddings.

**Governance & Regulatory Compliance:**
- Document-level access control lists (ACLs) preserved and filtered during vector retrieval
- Automatic PII detection and redaction using Azure AI Language or Presidio before vectorization
- MLflow tracking logging all user prompts, retrieved chunks, and model responses for compliance auditing
- Zero data retention agreements ensuring corporate data is never used to train public foundation models

[Back to diagrams](#diagrams)

<a id="lakehouse-bcdr-failover"></a>
### Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention
**Cross-Region Storage Replication, Catalog Metadata Sync, RPO/RTO SLAs & Split-Brain Fencing**

**Tags:** `Disaster Recovery` · `BCDR` · `High Availability` · `Failover` · `Cross-Region` · `Replication` · `Split-Brain` · `RPO` · `RTO` · `Delta Deep Clone` · `Unity Catalog` · [📖 Official Docs](https://docs.databricks.com/en/admin/disaster-recovery.html)

![Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](../../../../assets/whiteboards/lakehouse_bcdr_failover_architecture.webp)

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

<a id="governed-agentic-rag-pipeline"></a>
### Governed Agentic AI & Enterprise Vector Search Pipeline with ACL Propagation
**Document Parsing, Semantic Chunking, Vector Embeddings, Hybrid Search & Preserving ACL Security**

**Tags:** `Agentic AI` · `RAG` · `Vector Search` · `ACL Propagation` · `Governance` · `Hybrid Search` · `Embeddings` · `Unity Catalog` · `LLM` · `Enterprise AI` · `MLflow` · [📖 Official Docs](https://docs.databricks.com/en/generative-ai/vector-search.html)

![Governed Agentic AI & Enterprise Vector Search Pipeline with ACL Propagation](../../../../assets/whiteboards/governed_agentic_rag_pipeline_architecture.webp)

**Overview:** Production-grade, enterprise-governed Retrieval-Augmented Generation (RAG) and Agentic AI architecture. Ingests unstructured documents (PDFs, contracts, internal wikis) and structured Delta tables, applies semantic chunking and dense vector embedding, preserves source Access Control Lists (ACLs) directly on vector metadata, and executes hybrid search (dense semantic + BM25 sparse keyword) with strict pre-retrieval security filtering so LLM agents never leak unauthorized data.

**Key Architecture Points:**
- End-to-End ACL Security Propagation: Ingests documents with source permission tags (Entra ID groups, user SID) and embeds them as searchable metadata attributes on vector records.
- Pre-Retrieval Security Filtering: Evaluates user authorization at query runtime, filtering out unauthorized chunks before semantic similarity ranking and prompt assembly.
- Hybrid Search Architecture: Combines dense semantic vector retrieval (approximate nearest neighbor / HNSW) with sparse lexical search (BM25 keyword match) for maximum recall.
- Two-Stage Reranking Pipeline: Uses cross-encoder rerankers to rescore top-K candidate chunks, ensuring only the most contextually relevant passages reach the LLM prompt window.
- Agentic Tool Execution & Grounding: Autonomous AI agents utilize structured Lakehouse tools (SQL query execution, catalog lookups) alongside unstructured vector search.
- Verifiable Citation & Provenance: Generates grounded LLM answers accompanied by exact source document links, page numbers, and cryptographic chunk hashes for compliance auditability.
- MLflow Observability & Evaluation: Traces every agent step, retrieved context, token latency, and evaluation metric (faithfulness, hallucination, answer relevance) via MLflow Tracing.

> **Architect Note:** The single greatest security failure in enterprise GenAI implementations is 'security stripping during chunking': parsing a confidential HR document, storing its text chunks in an ungoverned vector database, and allowing any employee to query it via an enterprise LLM chatbot. In a governed architecture, every chunk must inherit the source document's Entra ID/Okta security ACLs. The retrieval engine must perform pre-query filtering—pruning chunks the asking user is not authorized to read BEFORE feeding context to the LLM—guaranteeing zero data leakage.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Defines enterprise AI architecture and governance boundaries; selects embedding and foundation models; establishes RAG security standards, token budgets, and LLM evaluation benchmarks.
- **Senior Data Engineer:** Builds scalable document ingestion and chunking pipelines using Spark; configures vector index synchronization pipelines (Delta Sync); implements hybrid search and reranking services.
- **Data Engineer:** Maintains document landing zones and vector search sync jobs; monitors embedding generation throughput; handles document schema changes and OCR ingestion pipelines.
- **Data Steward:** Audits vector search indexes to confirm that confidential documents maintain proper classification tags; reviews hallucination logs and verifies citation provenance.
- **Business Analyst:** Interacts with enterprise AI chatbots to retrieve rapid, accurate answers grounded in verified corporate data; verifies answers against linked source document citations.

</details>

**Under-the-Hood Technical Mechanisms:**
- Semantic chunking with sliding token windows (512 tokens with 10% overlap) preserving paragraph integrity
- Vector embedding generation via state-of-the-art models (`text-embedding-3-large`, BGE-large) emitting 1536/3072-dim vectors
- Databricks Vector Search / Azure AI Search Delta Sync continuously indexing new and modified documents
- Pre-retrieval metadata filter injection (`WHERE array_intersect(acl_groups, :user_groups) != []`)
- Cross-encoder deep reranking model re-scoring candidate chunks based on query-passage relevance

**Production Failure Modes & Incident Triage:**
- Unauthorized Data Leakage in LLM Response: LLM cites confidential executive salary; inspect vector search query to confirm pre-retrieval ACL filtering was not bypassed by an unauthenticated service account.
- Hallucination Caused by Low Retrieval Quality: LLM produces fictitious answers; evaluate retrieval recall metrics, tune chunk size from 1024 down to 512 tokens, and enable hybrid BM25 + dense search.
- Vector Index Synchronization Lag: Newly uploaded legal contracts do not appear in search results; verify Delta Sync trigger schedule and inspect vector index sync pipeline error logs.

**Governance & Regulatory Compliance:**
- Preserves existing enterprise identity access control (Entra ID, Okta) across all AI query workflows
- 100% citation provenance guaranteeing every LLM assertion is traceable to an authorized source document
- Comprehensive MLflow tracing recording prompt text, retrieved contexts, and model outputs for audit review
- Guardrail validation preventing prompt injection attacks, toxic content generation, and PII leakage

[Back to diagrams](#diagrams)

<a id="purview-governance-catalog"></a>
### Microsoft Purview Enterprise Governance Architecture
**Unified Multi-Cloud Data Map, Automated Scanning, Business Glossary, and End-to-End Lineage**

**Tags:** `Microsoft Purview` · `Data Governance` · `Data Map` · `Data Lineage` · `Data Catalog` · `Business Glossary` · `Automated Scanning` · `Classification` · `Sensitivity Labels` · [📖 Official Docs](https://learn.microsoft.com/en-us/purview/purview)

![Microsoft Purview Enterprise Governance Architecture](../../../../assets/whiteboards/purview_governance_catalog.webp)

**Overview:** Enterprise multi-cloud governance and metadata management architecture using Microsoft Purview. Illustrates the centralized Data Map powered by an Apache Atlas graph engine, automated metadata and schema scanning across heterogeneous environments (Azure, AWS, SAP, on-prem SQL, Fabric, Power BI), enterprise business glossary mapping, automated PII classification rules, sensitivity labeling, and end-to-end data lineage visualization.

**Key Architecture Points:**
- Unified Multi-Cloud Data Map: Elastic graph metadata database built on Apache Atlas, scaling to millions of enterprise data assets across Azure, AWS, Google Cloud, and on-premises.
- Automated Ingestion Scanners: Scheduled, serverless metadata scanners extract schema definitions, data types, physical storage paths, and statistical distributions with zero impact on operational workloads.
- Built-in & Custom Classification: Over 200 out-of-the-box regex and dictionary classification rules detect PII (passport numbers, SSNs, credit cards, medical IDs) plus custom enterprise classification patterns.
- Enterprise Business Glossary: Hierarchical taxonomy of business terms (e.g. 'Customer Churn', 'Net ARR') linked directly to physical assets, bridging the gap between business terminology and technical schemas.
- End-to-End Automated Lineage: Visual lineage graphs automatically constructed by ingesting execution metadata from Azure Data Factory, Synapse pipelines, Databricks, Fabric, and Power BI datasets.
- Sensitivity Label Inheritance: Direct integration with Microsoft Information Protection ensures sensitivity labels applied at the storage or lakehouse layer automatically cascade into downstream Power BI visuals.
- Data Estate Insights & Quality: Executive dashboards reporting on asset curation health, classification coverage, sensitive data distribution, and compliance posture.

> **Architect Note:** Enterprise data estates span multiple clouds, legacy on-prem databases, and SaaS platforms. Microsoft Purview serves as the macro metadata control plane. Architects must configure Purview scanning through private endpoints within virtual networks to scan isolated data stores securely without opening public firewalls. Mandate integration with Microsoft 365 Purview Information Protection to synchronize sensitivity labels (e.g. 'Highly Confidential') automatically from source databases through Fabric Lakehouses into Power BI reports.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Designs enterprise metadata architecture across hybrid multi-cloud systems; configures private scanning endpoints and managed identity credentials; integrates Purview with corporate security SIEMs.
- **Senior Data Engineer:** Configures automated scanning schedules and scan rule sets; registers custom asset types and manually publishes pipeline lineage via the Apache Atlas REST API.
- **Data Engineer:** Ensures data pipeline tasks (ADF, Spark) publish lineage to Purview; annotates datasets with meaningful technical descriptions and metadata tags.
- **Data Steward:** Curates business glossary definitions and maps them to technical assets; manages data access approval workflows; audits classification results and investigates unclassified sensitive data.
- **Business Analyst:** Searches the Purview Data Catalog to discover certified, trusted data assets; views business glossary definitions to understand the exact calculation rules behind executive report metrics.

</details>

**Under-the-Hood Technical Mechanisms:**
- Apache Atlas graph metadata repository and entity relationship engine
- Serverless scanning engine executing within managed VNet private endpoints
- Kafka/Event Hubs streaming integration for real-time lineage event publishing
- Sensitivity label synchronization with Microsoft 365 Compliance Center
- Apache Atlas REST API v2 for custom asset, relationship, and lineage registration

**Production Failure Modes & Incident Triage:**
- Scanning Authentication Failure (HTTP 403 / Access Denied): Purview Managed Identity lacks `Storage Blob Data Reader` role on target storage account; assign proper RBAC role and verify network firewall allows Purview trusted service bypass.
- Missing Lineage from Spark / Databricks Jobs: Spark job not configured with OpenLineage / Purview connector; install the Purview Spark lineage agent and configure `spark.extraListeners` in cluster configuration.
- Asset Duplication in Catalog: Same physical asset scanned via both storage account endpoint and lakehouse shortcut; configure unified root collection hierarchy and deduplicate asset registration.

**Governance & Regulatory Compliance:**
- Comprehensive compliance mapping for GDPR, HIPAA, CCPA, and Basel III regulations
- End-to-end data provenance tracking supporting financial and regulatory audit requirements
- Automated data access workflow governance requiring steward approval before granting access
- Data minimization and retention tracking highlighting orphaned data assets past their retention limits

[Back to diagrams](#diagrams)

<a id="spark-streaming-state-store"></a>
### Spark Structured Streaming State Store & Watermarking Mechanics
**HDFSBackedStateStore vs RocksDB, Stateful Streaming Aggregations, and Watermark State Eviction**

**Tags:** `Spark Streaming` · `Structured Streaming` · `State Store` · `RocksDB` · `Watermarking` · `Stateful Processing` · `Event Time` · `Deduplication` · `Checkpoints` · [📖 Official Docs](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#watermarking)

![Spark Structured Streaming State Store & Watermarking Mechanics](../../../../assets/whiteboards/spark_streaming_state_store.webp)

**Overview:** Architectural breakdown of stateful stream processing in Apache Spark Structured Streaming. Compares in-memory JVM heap state storage (HDFSBackedStateStore) against native off-heap embedded key-value storage (RocksDBStateStore). Details stateful stream-stream joins, event-time watermarking (`withWatermark`), late-arriving data handling, state snapshotting to cloud storage checkpoints, and bounded state eviction.

**Key Architecture Points:**
- Stateful Streaming Operations: Required for windowed aggregations (`groupBy(window(ts, '1 hour'))`), stream-stream joins, streaming deduplication (`dropDuplicates`), and arbitrary stateful operations (`flatMapGroupsWithState`).
- HDFSBackedStateStore (Default): Stores state rows directly on the JVM heap in Java HashMaps; checkpoints state to delta files on cloud storage; limited by JVM heap size and vulnerable to massive GC pauses.
- RocksDBStateStore Provider: Native C++ embedded Log-Structured Merge (LSM) key-value store; keeps active working state in off-heap memory and local SSDs, scaling to tens of millions of keys per node.
- Event-Time Watermarking: Declares an allowed lateness threshold (`withWatermark('timestamp', '2 hours')`); tells the engine when historical time windows can be finalized and evicted from state memory.
- Bounded State Growth: Without an explicit watermark, state accumulates indefinitely, guaranteeing an eventual cluster Out-Of-Memory crash.
- Asynchronous State Snapshotting: RocksDB flushes immutable SST files and uploads state snapshot deltas asynchronously to the cloud storage checkpoint directory without blocking micro-batch execution.
- Stream-Stream Join Mechanics: Buffers unmatched rows from stream A and stream B in the state store until either a matching record arrives or the watermark window expires.

> **Architect Note:** Stateful stream processing creates persistent state that must survive executor crashes and grow predictably over time. Relying on default JVM-based HDFSBackedStateStore for multi-day window aggregations or stream-stream joins leads to catastrophic JVM Garbage Collection pauses and OOM crashes as state sizes exceed heap limits. Architects must standardize on RocksDBStateStore (`spark.sql.streaming.stateStore.providerClass = RocksDBStateStoreProvider`) for all production stateful streaming workloads.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise streaming architecture standards; mandates RocksDB state provider adoption; sizes checkpoint storage and disaster recovery failover regions.
- **Senior Data Engineer:** Tunes RocksDB memory configurations (`writeBufferSize`, `maxWriteBufferNumber`, `blockCacheSize`); diagnoses state store memory leaks; monitors watermark advancement metrics in streaming query listeners.
- **Data Engineer:** Authors stateful streaming pipelines; defines appropriate watermark delays balancing data lateness against memory consumption; manages streaming checkpoint lifecycles.
- **Data Steward:** Verifies that state store retention limits comply with regulatory data minimization mandates and GDPR erasure timelines.
- **Business Analyst:** Understands the trade-off between report latency and data completeness: longer watermark delays capture late-arriving mobile events but delay final reporting metrics.

</details>

**Under-the-Hood Technical Mechanisms:**
- RocksDB Log-Structured Merge-Tree (LSM) memtable write buffer and SST file compaction
- RocksDBStateStoreProvider asynchronous checkpoint upload daemon
- Event-time watermark calculation based on max event time observed minus delay threshold
- Streaming query execution plan stateful operator injection (`StateStoreSaveExec` / `StateStoreRestoreExec`)
- Stream-stream join symmetric hash state matching algorithm

**Production Failure Modes & Incident Triage:**
- State Store OOM Crash after Days of Execution: Missing or overly generous watermark causes state to grow unbounded until executor disk/memory exhausts; define strict `withWatermark()` and monitor `numRowsTotal` in streaming metrics.
- Late Data Dropped Silently: Mobile clients transmit telemetry hours after occurrence, but watermark delay is set too short (e.g. 10 minutes); analyze event-time distribution and increase watermark delay to match business realities.
- Checkpoint Incompatibility after Code Change: Modifying stateful transformation logic (e.g. changing schema or join keys) breaks existing state checkpoint deserialization; deploy new streaming pipeline version with a clean checkpoint directory.

**Governance & Regulatory Compliance:**
- Enforced data minimization via automated watermark state eviction
- Encrypted checkpoint storage protecting persistent state data at rest
- Complete auditability of streaming pipeline progress via structured event listeners
- Disaster recovery resilience ensuring zero data loss through continuous checkpoint replication

[Back to diagrams](#diagrams)
