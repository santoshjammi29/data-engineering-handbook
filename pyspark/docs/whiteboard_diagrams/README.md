# pyspark-handbook whiteboards

Explore the visual learning atlas for [PySpark](https://moderndataengineer.uk/explore/visual-atlas/pyspark) · [Spark memory](https://moderndataengineer.uk/explore/visual-atlas/spark-memory) · [Spark optimization](https://moderndataengineer.uk/explore/visual-atlas/spark-optimization).


[Full ecosystem catalog](https://github.com/santoshjammi29/moderndataengineer/blob/main/docs/whiteboard_diagrams/README.md)

## Diagrams

- [Real-Time Event Streaming & Kafka Architecture](#kafka-event-streaming-pipeline)
- [Databricks Compute: Catalyst Optimizer, AQE & Photon](#spark-catalyst-photon-engine)
- [Apache Spark Memory Architecture & Shuffle Mechanics](#spark-shuffle-memory-execution)
- [Apache Spark Data Skew Remediation & AQE Optimization](#spark-data-skew-aqe-optimization)
- [Apache Spark Join Strategy Selection Decision Tree](#spark-join-decision-tree)
- [Apache Spark Adaptive Query Execution (AQE) Architecture](#spark-aqe-dynamic-optimization)
- [Apache Spark Memory Management & Shuffle Spilling Mechanics](#spark-memory-management-spill)
- [Spark Structured Streaming State Store & Watermarking Mechanics](#spark-streaming-state-store)
- [Databricks Photon Native C++ Engine vs. Classic Spark JVM](#photon-engine-vs-jvm)

<a id="kafka-event-streaming-pipeline"></a>
### Real-Time Event Streaming & Kafka Architecture
**Distributed Broker Clusters, KRaft Consensus, Partitioning, and Consumer Rebalance Protocols**

**Tags:** `Apache Kafka` · `Event Streaming` · `KRaft` · `Partitions` · `Consumer Groups` · `Zero-Copy` · `Page Cache` · `Exactly-Once` · `Producer Idempotence` · [📖 Official Docs](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html)

![Real-Time Event Streaming & Kafka Architecture](../../../assets/whiteboards/kafka_event_streaming_pipeline.webp)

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

<a id="spark-catalyst-photon-engine"></a>
### Databricks Compute: Catalyst Optimizer, AQE & Photon
**4-Phase Catalyst Compilation, Whole-Stage CodeGen, and Native C++ Vectorized Photon Execution**

**Tags:** `Apache Spark` · `Catalyst Optimizer` · `Photon` · `AQE` · `Whole-Stage CodeGen` · `Physical Plan` · `Logical Plan` · `Janino` · `SIMD` · `C++ Engine` · [📖 Official Docs](https://docs.databricks.com/en/runtime/photon.html)

![Databricks Compute: Catalyst Optimizer, AQE & Photon](../../../assets/whiteboards/catalyst_photon_engine.webp)

**Overview:** Comprehensive architectural blueprint of modern distributed query execution in Apache Spark and Databricks. Dissects the 4 phases of the Catalyst Optimizer (Analysis, Logical Optimization, Physical Planning, Code Generation) alongside Databricks Photon, the native C++ vectorized execution engine that bypasses the JVM entirely with SIMD instructions, hardware cache locality, and runtime adaptive tuning.

**Key Architecture Points:**
- 4 Phases of Catalyst: 1) Analysis (resolves attributes via Catalog) -> 2) Logical Optimization (predicate pushdown, projection pruning, constant folding) -> 3) Physical Planning (generates physical execution alternatives via CBO) -> 4) Code Generation (compiles query into bytecode).
- Rule-Based Optimization (RBO): Employs pattern matching over Abstract Syntax Trees (ASTs) to push filters down to storage layers and prune unreferenced columns before scanning.
- Cost-Based Optimization (CBO): Utilizes table statistics (row counts, column histograms) to select optimal physical operators (e.g. Broadcast Hash Join vs Sort Merge Join).
- Whole-Stage Code Generation: Collapses entire query pipelines across multiple operators into a single Java function compiled via Janino, eliminating virtual method invocations.
- Photon Native C++ Engine: Vectorized execution engine written from scratch in C++; processes data in column-oriented batches of 1024 values using hardware SIMD (AVX-512) register instructions.
- Zero JVM Garbage Collection Overhead: Photon manages execution memory explicitly using off-heap native memory allocators, eliminating JVM stop-the-world GC pauses.
- Seamless Operator Fallback: Query stages containing non-supported expressions (e.g. legacy Python UDFs) automatically and transparently fall back to standard JVM Spark execution.

> **Architect Note:** Understanding the boundary between Catalyst and Photon is critical for compute cost optimization. Catalyst performs logical query optimization, rule-based pushdowns, and cost-based join selection on the JVM. However, physical execution on CPU cores is handed over to Photon: a native C++ engine that replaces Janino Whole-Stage Code Generation with vectorized processing. Architects should deploy Photon for SQL warehouses and heavy ELT joins where CPU vectorization offsets the higher DBU rate, while sticking to standard runtimes for lightweight streaming.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Evaluates compute cost/performance trade-offs of enabling Photon across enterprise workloads; sizes cluster architectures to balance CPU clock speed with memory bandwidth.
- **Senior Data Engineer:** Analyzes `explain(extended)` execution plans; identifies Whole-Stage CodeGen 64KB bytecode compilation failures; eliminates non-sargable query patterns that block Catalyst pushdowns.
- **Data Engineer:** Authors declarative DataFrame and SQL queries; monitors query execution stages in Spark UI; utilizes join hints (`/*+ BROADCAST */`) when CBO statistics are absent.
- **Data Steward:** Verifies that Catalyst query plan optimization preserves row-level security filters and data masking UDFs without unintended bypasses.
- **Business Analyst:** Experiences instant, sub-second query performance on complex multi-table analytical joins in Databricks SQL.

</details>

**Under-the-Hood Technical Mechanisms:**
- Catalyst Tree transformation rules and TreeNode pattern matching
- Janino runtime Java bytecode compiler emitting optimized JVM loop code
- Photon vectorized columnar batch processing pipeline (1024 elements per vector)
- AVX-512 SIMD register execution accelerating aggregation and filter instructions
- Adaptive execution stage materialization and dynamic runtime plan rewriting

**Production Failure Modes & Incident Triage:**
- Catalyst Planning Timeout on Massive Queries: Complex queries with hundreds of UNIONs or nested joins exceed Catalyst optimization time limits; break queries into intermediate staging tables or materialize temporary views.
- Whole-Stage CodeGen Fallback to Interpreted Mode: Generated Java code exceeds JVM 64KB method bytecode limit (`64KB bytecode limit exceeded`); simplify complex CASE/WHEN statements or enable Photon.
- Unexpected Photon Fallback to JVM: Query uses unsupported third-party Java UDF or custom RDD operations; replace custom UDFs with native Spark SQL built-in functions to retain Photon acceleration.

**Governance & Regulatory Compliance:**
- Security filter rules automatically injected into Catalyst logical plans before optimization
- Consistent query semantics guaranteed across both JVM and Photon execution engines
- Comprehensive audit records of query execution plans captured in system tables
- Resource governance preventing single rogue queries from monopolizing cluster CPU resources

[Back to diagrams](#diagrams)

<a id="spark-shuffle-memory-execution"></a>
### Apache Spark Memory Architecture & Shuffle Mechanics
**JVM Heap Layout, Execution vs Storage Dynamic Borrowing, SortShuffleWriter, and Spilling**

**Tags:** `Apache Spark` · `Memory Management` · `Shuffle` · `JVM Heap` · `Off-Heap` · `SortShuffleWriter` · `Spill` · `Tungsten` · `Netty` · `Executor Tuning` · [📖 Official Docs](https://spark.apache.org/docs/latest/tuning.html#memory-management-overview)

![Apache Spark Memory Architecture & Shuffle Mechanics](../../../assets/whiteboards/spark_shuffle_memory_execution.webp)

**Overview:** Exhaustive technical dissection of Apache Spark executor memory architecture and distributed shuffle mechanics. Details the JVM heap allocation (Reserved Memory 300MB, User Memory 25%, Spark Memory 75% dynamically shared between Execution and Storage), off-heap Tungsten memory, the complete shuffle lifecycle (Map Output Tracker, SortShuffleWriter, Netty network transport, ShuffleBlockFetcherIterator), and memory spilling triage.

**Key Architecture Points:**
- Executor Memory Heap Layout: Total Memory = Reserved Memory (fixed 300MB) + User Memory ((Heap - 300MB) * 0.25) + Spark Memory ((Heap - 300MB) * 0.75).
- Dynamic Execution & Storage Borrowing: Execution memory (joins, shuffles, aggregations) and Storage memory (cached DataFrames) dynamically borrow space from one another; Execution can evict Storage, but Storage cannot evict active Execution.
- Off-Heap Memory Architecture: Allocates memory outside the JVM heap (`spark.memory.offHeap.enabled=true`), bypassing JVM Garbage Collection entirely and eliminating GC pause overhead.
- SortShuffleWriter Mechanics: Map tasks buffer records in memory, sort them by partition and key, and spill compressed sorted files to local disk when memory buffers saturate.
- Index & Data File Generation: Spilled shuffle files are merged into a single consolidated data file accompanied by an `.index` file recording byte offsets for every partition.
- Asynchronous Netty Transport: Reduce tasks query the MapOutputTracker for block locations and fetch shuffle chunks asynchronously across the network using non-blocking Netty I/O.
- Shuffle Spill Triage: Memory Spill (deserialized in-memory footprint) vs Disk Spill (compressed serialized footprint on disk); excessive disk spill indicates severe memory starvation.

> **Architect Note:** Shuffle is the most expensive operation in distributed computing: it transforms in-memory partitions into serialized disk blocks, routes them across physical network switches, and merges them on downstream reducers. Shuffle bottlenecks represent over 70% of all Spark performance failures. Architects must size executor cores to 4-5 cores per node to balance HDFS/cloud I/O threads against GC pauses, allocate sufficient off-heap memory, and eliminate unnecessary wide transformations through smart data modeling.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Sizes cluster hardware configurations; balances core-to-memory ratios (typically 1 core per 4-8GB RAM); designs network topology to prevent top-of-rack switch saturation during heavy shuffles.
- **Senior Data Engineer:** Tunes shuffle memory parameters (`spark.sql.shuffle.partitions`, `spark.shuffle.file.buffer`, `spark.reducer.maxSizeInFlight`); eliminates shuffle spill in Spark UI; diagnoses ExecutorLost / FetchFailed exceptions.
- **Data Engineer:** Structures DataFrame queries to minimize wide transformations (`groupByKey` -> `reduceByKey`); unpersists cached DataFrames when no longer needed; uses broadcast joins for small lookup tables.
- **Data Steward:** Monitors multi-tenant cluster memory allocations to prevent single domain workloads from exhausting shared executor pools.
- **Business Analyst:** Understands that queries requiring massive cross-table grouping and sorting take longer due to distributed shuffle operations.

</details>

**Under-the-Hood Technical Mechanisms:**
- UnifiedMemoryManager dynamic memory pool boundary arbitration
- Tungsten binary in-memory row representation with 64-bit word pointers
- SortShuffleWriter memory buffer threshold evaluation and LZ4 block compression
- Netty epoll non-blocking event-driven socket network data transfer
- ShuffleBlockFetcherIterator asynchronous chunk pre-fetching and buffering

**Production Failure Modes & Incident Triage:**
- FetchFailedException / ExecutorLostFailure: NodeManager killed executor due to exceeding physical memory limits during shuffle fetch; increase `spark.executor.memoryOverhead` or reduce `spark.sql.shuffle.partitions` size.
- Massive Shuffle Spill (Disk Spill > 50GB): High per-partition data volume saturates execution memory; increase `spark.sql.shuffle.partitions` (e.g. from 200 to 2000) or scale cluster worker nodes.
- Garbage Collection Pause Timeout: Stop-the-world GC pause exceeds heartbeat timeout (default 120s), causing driver to declare executor dead; configure G1GC (`-XX:+UseG1GC`) and allocate off-heap memory.

**Governance & Regulatory Compliance:**
- Cluster policy guardrails enforcing maximum core and memory allocations per developer
- Encryption of all shuffle data in transit using TLS and at rest using local disk encryption
- Audit logging capturing resource usage anomalies and cluster memory saturation
- Compliance with data residency policies by ensuring shuffle disk spill remains within approved local disks

[Back to diagrams](#diagrams)

<a id="spark-data-skew-aqe-optimization"></a>
### Apache Spark Data Skew Remediation & AQE Optimization
**Straggler Task Diagnosis, Salting Techniques, AQE Skew Join Splitting, and Broadcast Switching**

**Tags:** `Apache Spark` · `Data Skew` · `AQE` · `Stragglers` · `Salting` · `Adaptive Query Execution` · `Skew Join` · `Broadcast Join` · `Partition Tuning` · [📖 Official Docs](https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution)

![Apache Spark Data Skew Remediation & AQE Optimization](../../../assets/whiteboards/spark_data_skew_aqe_optimization.webp)

**Overview:** Comprehensive engineering guide to diagnosing and mitigating data skew in Apache Spark distributed jobs. Details the symptoms of data skew (99% completed stage stuck on 1 straggler task, executor OOMs), manual mitigation patterns (Salting with random prefixes and replication), and native Adaptive Query Execution (AQE) automatic skew join detection and partition splitting.

**Key Architecture Points:**
- The Data Skew Phenomenon: Non-uniform data distribution across partitions causes a small number of 'straggler' tasks to process orders of magnitude more data than peer tasks.
- Diagnosis via Spark UI: Identified on the Stages tab when the 75th percentile / Max task duration and shuffle read size diverge wildly (e.g. median 5MB vs max 10GB).
- AQE Automatic Skew Join Splitting: Spark dynamically inspects runtime shuffle partition sizes; if a partition exceeds `skewedPartitionThresholdInBytes` (default 64MB) and `skewedPartitionFactor` (default 5x median), it is automatically split into smaller sub-partitions.
- The Salting Technique: Manual remediation strategy: append a random integer prefix (`0-N`) to the skewed key on the large table, and replicate the matching lookup table keys N times, spreading the skewed key evenly across N partitions.
- Broadcast Join Switching: If one side of the join is small enough, switching to a Broadcast Hash Join (`/*+ BROADCAST */`) bypasses the shuffle entirely, completely eliminating shuffle-based data skew.
- Custom Repartitioning with Expressions: Using `repartition(n, col1, hash(col2))` or composite keys to prevent hash collisions that map multiple dense keys to the same partition.
- Filtering Unassigned/Null Keys: Separating `NULL` or unassigned keys into a separate processing branch, processing them without joins, and `UNION`-ing results back together.

> **Architect Note:** Data skew is the primary killer of distributed query performance. In a 200-partition stage, if a single partition key (e.g. `customer_id = NULL` or a major retailer ID) contains 80% of total rows, 199 tasks finish in seconds while a single executor core grinds for hours on the skewed partition, rendering the entire cluster's parallel compute useless. Architects must enforce automated AQE skew join rules and establish engineering standards for salting skewed join keys.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes enterprise join modeling guidelines; enables global AQE configurations across all cluster policies; audits pipeline SLA breaches caused by data skew.
- **Senior Data Engineer:** Analyzes Spark UI task distribution metrics (Task Timeline, Event Timeline); configures AQE skew thresholds; writes reusable PySpark salting decorator functions.
- **Data Engineer:** Identifies skewed keys using `.groupBy('key').count().orderBy(desc('count'))`; applies join hints; tests salting implementations in development pipelines.
- **Data Steward:** Monitors compute costs and cluster resource waste caused by straggler tasks holding clusters active past schedule.
- **Business Analyst:** Receives scheduled reports on time without random delays caused by single-task cluster bottlenecks.

</details>

**Under-the-Hood Technical Mechanisms:**
- Spark MapStageSubmitted runtime partition statistics inspection
- Dynamic partition splitting algorithm generating sub-partition shuffle chunk descriptors
- Salting hash key multiplication and Cartesian expansion on lookup dimensions
- Adaptive execution physical plan rewriting replacing SortMergeJoin with skewed join stages
- Broadcast exchange memory verification and threshold evaluation

**Production Failure Modes & Incident Triage:**
- Straggler Task Stuck at 99% for 2 Hours: Single task processing millions of skewed records; verify AQE is enabled (`spark.sql.adaptive.enabled=true`, `spark.sql.adaptive.skewJoin.enabled=true`) and lower `skewedPartitionFactor` to 3.
- Executor OOM during Skewed Aggregation: Memory spill exhaustion on executor processing the skewed key; apply salting to the aggregation key (`groupBy(salt, key)`) followed by a secondary aggregation.
- Driver OOM when Broadcasting Lookup Table: Attempting to broadcast a table that exceeds driver memory; increase driver memory or rely on AQE skew join splitting instead of broadcast.

**Governance & Regulatory Compliance:**
- Standardized coding standards preventing anti-pattern Cartesian joins and unhandled skew
- Monitoring compute efficiency to ensure cloud budget commitments are maintained
- Audit trails tracking job runtimes and automated remediation events
- Predictable SLA compliance for regulatory and financial reporting pipelines

[Back to diagrams](#diagrams)

<a id="spark-join-decision-tree"></a>
### Apache Spark Join Strategy Selection Decision Tree
**BHJ, SHJ, SMJ, BNLJ, and CPJ: Decision Flowchart, Memory Budgets, and Sort-Merge Optimization**

**Tags:** `Apache Spark` · `Join Strategies` · `Broadcast Hash Join` · `Sort Merge Join` · `Shuffle Hash Join` · `Cartesian Product` · `Join Decision Tree` · `Tuning` · [📖 Official Docs](https://spark.apache.org/docs/latest/sql-performance-tuning.html#join-strategy-hints)

![Apache Spark Join Strategy Selection Decision Tree](../../../assets/whiteboards/spark_join_decision_tree.webp)

**Overview:** Comprehensive decision tree and engineering guide for distributed join strategy selection in Apache Spark. Compares the 5 distributed join algorithms: 1) Broadcast Hash Join (BHJ), 2) Shuffle Hash Join (SHJ), 3) Sort Merge Join (SMJ), 4) Broadcast Nested Loop Join (BNLJ), and 5) Cartesian Product Join (CPJ). Details the exact decision criteria based on join conditions (equi vs non-equi), table sizes, sortability, memory budgets, and join hints.

**Key Architecture Points:**
- The 5 Join Strategies: Broadcast Hash Join (fastest, no shuffle), Shuffle Hash Join (fast for medium tables, builds hash table), Sort Merge Join (standard workhorse for large tables, highly scalable), Broadcast Nested Loop Join (handles non-equi joins), and Cartesian Product (catastrophic fallback).
- Decision Tree Criterion 1 - Equi-Join vs Non-Equi-Join: If join condition contains equality (`=`), Spark evaluates BHJ, SHJ, and SMJ; if non-equi (`<`, `>`, `!=`), Spark is forced into BNLJ or Cartesian Product.
- Decision Tree Criterion 2 - Table Size Threshold: If one side is smaller than `spark.sql.autoBroadcastJoinThreshold` (or has `/*+ BROADCAST */` hint), Spark selects Broadcast Hash Join.
- Decision Tree Criterion 3 - Sortability & Memory: For large equi-joins, if join keys are sortable, Spark defaults to Sort Merge Join (SMJ); if sorting is disabled and building a hash table fits in memory, Shuffle Hash Join (SHJ) is selected.
- Sort Merge Join Mechanics: 1) Shuffle phase hashes keys across partitions -> 2) Sort phase sorts keys within each partition -> 3) Merge phase scans pointers down both sorted streams, matching keys with minimal memory overhead.
- Shuffle Hash Join Performance Advantage: Avoids expensive disk-sorting when building in-memory hash tables for skewed or unsortable keys, outperforming SMJ when individual partitions fit in memory.
- Cartesian Product Hazard: Cross-joins without join conditions multiply rows ($M \times N$); requires explicit cross-join authorization (`spark.sql.crossJoin.enabled=true`).

> **Architect Note:** Choosing the wrong join strategy can turn a 2-minute pipeline into a 4-hour disaster or an immediate Out-Of-Memory (OOM) crash. Broadcast Hash Join is the fastest join strategy because it eliminates network shuffle entirely by broadcasting the small table to every executor. However, if the broadcast table exceeds driver or executor memory, it crashes the cluster. Architects must establish strict join hint policies and tune `spark.sql.autoBroadcastJoinThreshold` (default 10MB) to optimize cluster stability.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes distributed data modeling patterns (star schemas vs pre-joined tables); sets global broadcast thresholds and cross-join safety guardrails across the platform.
- **Senior Data Engineer:** Analyzes query physical execution plans (`explain()`); evaluates when to force Shuffle Hash Join over Sort Merge Join; resolves BNLJ bottlenecks by rewriting non-equi joins into range lookups.
- **Data Engineer:** Applies join hints (`/*+ BROADCAST(dim) */`, `/*+ MERGE(fact) */`) responsibly; ensures join keys have identical data types to avoid implicit casting that disables broadcast optimization.
- **Data Steward:** Monitors query performance impacts of row-level security join predicates; ensures sensitive lookup tables are broadcast securely.
- **Business Analyst:** Understands that joining massive multi-billion row tables without equality filters causes extreme query slowdowns.

</details>

**Under-the-Hood Technical Mechanisms:**
- Broadcast exchange BitTorrent P2P block distribution across executors
- In-memory hash table construction and probe phase in BHJ and SHJ
- Sort-merge dual-pointer sliding window iteration algorithm
- Cartesian product nested loop execution generating NxM record combinations
- Catalyst Cost-Based Optimizer physical join operator replacement rules

**Production Failure Modes & Incident Triage:**
- Driver OOM on Broadcast Join: Broadcasted table exceeds driver heap memory; verify table size before broadcasting, increase `spark.driver.memory`, or remove broadcast hint to allow Sort Merge Join.
- Cartesian Product Join Triggered Inadvertently: Typo in join condition or non-equi filter causes Spark to default to Cartesian Product; inspect `explain()` for `CartesianProductExec` and fix join predicates.
- Executor Spill during Sort Merge Join: Large unsorted partitions spill to disk during the sort phase; increase `spark.sql.shuffle.partitions` or evaluate Shuffle Hash Join.

**Governance & Regulatory Compliance:**
- Strict platform controls blocking accidental Cartesian product execution in production
- Audit trails tracking query execution plans and join operator selection
- Resource governance preventing memory-intensive join spills from starving peer workloads
- Data protection verification ensuring broadcasted lookup datasets do not expose restricted data

[Back to diagrams](#diagrams)

<a id="spark-aqe-dynamic-optimization"></a>
### Apache Spark Adaptive Query Execution (AQE) Architecture
**Runtime Feedback Loop, Dynamic Shuffle Partition Coalescing, Join Switching, and Skew Splitting**

**Tags:** `Apache Spark` · `AQE` · `Adaptive Query Execution` · `Dynamic Optimization` · `Shuffle Coalescing` · `Join Switching` · `Skew Join` · `Runtime Statistics` · [📖 Official Docs](https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution)

![Apache Spark Adaptive Query Execution (AQE) Architecture](../../../assets/whiteboards/spark_aqe_architecture_diagram.webp)

**Overview:** Deep architectural blueprint of Adaptive Query Execution (AQE) in Apache Spark. Details the runtime feedback loop where query stages are executed incrementally, materializing shuffle partition statistics, and dynamically re-optimizing the remaining physical execution plan. Covers the 3 core AQE optimizations: dynamic shuffle partition coalescing, runtime join strategy switching (SortMergeJoin to BroadcastHashJoin), and dynamic skew join mitigation.

**Key Architecture Points:**
- The Runtime Feedback Loop: Physical plans are divided into query stages (`QueryStageExec`); when upstream stages complete, Spark collects exact runtime partition statistics and dynamically re-optimizes downstream stages.
- Dynamic Shuffle Partition Coalescing: Solves the `spark.sql.shuffle.partitions=200` dilemma: starts with a high partition count and automatically merges small adjacent shuffle partitions into optimal target sizes (default 64MB).
- Dynamic Join Strategy Switching: If filtering in early stages reduces a large table below the broadcast threshold (`autoBroadcastJoinThreshold`), AQE dynamically switches a planned SortMergeJoin to a lightning-fast BroadcastHashJoin at runtime.
- Dynamic Skew Join Remediation: Identifies oversized skewed partitions at runtime and splits them into smaller sub-partitions, reading corresponding partitions from the other table multiple times without data corruption.
- Handling Empty Partitions: Automatically prunes and eliminates empty partitions resulting from selective filters, preventing empty task overhead and scheduling delays.
- Eliminating Manual Tuning: Eliminates the need for data engineers to hardcode partition counts for every job; workloads automatically adapt whether processing 10MB or 10TB of data.
- Photon Native Synergy: AQE coordinates seamlessly with the Databricks Photon engine, passing dynamically coalesced partition boundaries directly to vectorized C++ execution kernels.

> **Architect Note:** Static query optimization in distributed systems suffers from the 'blind planner problem': before execution, Catalyst must guess data sizes after filters and aggregations using stale table statistics. AQE revolutionizes Spark by turning query execution into an adaptive feedback loop: Spark executes a stage, inspects the actual materialized shuffle file sizes on disk, and rewrites the remaining physical plan dynamically. Architects must mandate AQE (`spark.sql.adaptive.enabled=true`) globally across all production clusters.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Establishes global cluster policy templates with AQE enabled; monitors platform-wide compute efficiency improvements; eliminates manual partition tuning standards.
- **Senior Data Engineer:** Tunes AQE threshold parameters (`advisoryPartitionSizeInBytes`, `coalescePartitions.initialPartitionNum`); analyzes AQE runtime physical plan adaptations in Spark UI.
- **Data Engineer:** Focuses on writing business logic without agonizing over manual partition counts; verifies AQE optimizations in Spark UI execution DAGs.
- **Data Steward:** Monitors cost savings and runtime predictability across enterprise pipelines resulting from automated partition coalescing.
- **Business Analyst:** Enjoys consistently fast query execution times regardless of whether querying narrow date ranges or full multi-year histories.

</details>

**Under-the-Hood Technical Mechanisms:**
- QueryStageExec boundary tracking and MapStatus metadata collection
- CustomShuffleReaderExec runtime partition remapping and coalescing algorithm
- AdaptiveSparkPlanExec runtime rule application and physical plan replacement
- Dynamic partition splitting algorithm calculating sub-range byte offsets
- Adaptive join selection interceptor evaluating materialized broadcast byte sizes

**Production Failure Modes & Incident Triage:**
- AQE Disabled Causing Small File Sprawl: Jobs writing data after a shuffle generate hundreds of tiny files; verify `spark.sql.adaptive.enabled=true` and `spark.sql.adaptive.coalescePartitions.enabled=true` are active.
- Cached DataFrames Blocking AQE Adaptations: Pre-caching intermediate DataFrames (`df.cache()`) can prevent AQE from dynamically optimizing downstream stages across cache boundaries; remove unneeded caching.
- Initial Partition Count Too Low: If `coalescePartitions.initialPartitionNum` is lower than data scale requires, AQE cannot increase partition count; set initial partition count high (e.g. 1000-2000) and let AQE coalesce downwards.

**Governance & Regulatory Compliance:**
- Standardized enterprise compute efficiency reducing unneeded cloud carbon footprints and costs
- Predictable, reproducible execution metrics recorded in Spark event logs for SLA compliance
- Auditability of all dynamic plan rewrites captured in query history telemetry
- Platform-wide resilience preventing un-tuned developer queries from destabilizing shared clusters

[Back to diagrams](#diagrams)

<a id="spark-memory-management-spill"></a>
### Apache Spark Memory Management & Shuffle Spilling Mechanics
**Execution vs Storage Dynamic Eviction, Memory Spill vs Disk Spill, and Off-Heap Tungsten Tuning**

**Tags:** `Apache Spark` · `Memory Management` · `Shuffle Spill` · `Disk Spill` · `Memory Spill` · `Tungsten` · `Off-Heap` · `LZ4 Compression` · `Executor Tuning` · `OOM Triage` · [📖 Official Docs](https://spark.apache.org/docs/latest/tuning.html#memory-management-overview)

![Apache Spark Memory Management & Shuffle Spilling Mechanics](../../../assets/whiteboards/spark_memory_management_spill_diagram.webp)

**Overview:** Deep-dive technical investigation into Apache Spark memory management and shuffle spilling mechanics. Explores the internal memory pools (Execution vs Storage), dynamic memory eviction rules, Tungsten off-heap unrolled page allocation, the mathematical difference between Memory Spill and Disk Spill, and step-by-step triage playbooks for eliminating performance-killing disk thrashing and Out-Of-Memory (OOM) errors.

**Key Architecture Points:**
- Memory Pool Dynamics: Execution Memory (sorts, shuffles, joins) and Storage Memory (cached DataFrames) share a single pool; Execution can forcibly evict Storage, but Storage cannot evict active Execution.
- Memory Spill vs Disk Spill: Spill (Memory) represents the deserialized, uncompressed size of data in RAM before spilling; Spill (Disk) represents the compressed, serialized size written to physical disk.
- The Spill Ratio: The ratio of Memory Spill to Disk Spill (typically 3:1 to 8:1) reflects serialization and compression efficiency (LZ4/Snappy).
- AppendOnlyMap & PartitionedAppendOnlyMap: In-memory data structures used during aggregations and shuffles; when memory tracking detects 70% threshold saturation, spilling is triggered.
- Tungsten Off-Heap Memory: Bypasses the JVM garbage collector by allocating memory pages directly via `sun.misc.Unsafe`, storing data in custom 64-bit binary formats without object header overhead.
- Impact of Core Allocation on Memory: Running 8 cores on an executor splits execution memory into 8 competing slices; reducing cores to 4 or 5 doubles the available memory per active task.
- Spill Elimination Levers: 1) Increase `spark.sql.shuffle.partitions` to reduce data per task; 2) Increase executor memory; 3) Lower executor cores; 4) Enable off-heap memory (`spark.memory.offHeap.size`).

> **Architect Note:** Shuffle spilling is the silent killer of Spark pipeline SLAs: when memory buffers fill up, Spark serializes data, compresses it, and writes it to executor local disks, and then reads it back during the reduce phase. This can slow down a stage by 10x to 50x. Architects must monitor 'Spill (Memory)' and 'Spill (Disk)' metrics across enterprise jobs. Eliminating spill requires right-sizing executor cores, increasing shuffle partition counts, and allocating dedicated off-heap memory.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Defines enterprise VM node type standards (memory-optimized vs storage-optimized NVMe SSDs); establishes cluster policy guidelines restricting excessive cores per executor.
- **Senior Data Engineer:** Analyzes stage metrics in Spark UI to diagnose spill root causes; tunes `spark.memory.fraction` and `spark.memory.storageFraction`; configures G1GC and off-heap allocations.
- **Data Engineer:** Monitors daily pipeline runtimes for sudden spill degradation; unpersists unused cached DataFrames; increases shuffle partition counts for growing datasets.
- **Data Steward:** Audits compute resource efficiency; identifies expensive spilled jobs that consume excessive DBU/cloud compute budgets.
- **Business Analyst:** Understands that sudden pipeline delays on high-volume days are often caused by disk spilling during heavy data aggregation stages.

</details>

**Under-the-Hood Technical Mechanisms:**
- MemoryConsumer grant request loop and MemoryManager allocation accounting
- AppendOnlyMap in-memory hash table expansion and spill threshold trigger
- BlockManager disk writer serialization and LZ4 block compression streaming
- Tungsten 64-bit memory address encoding: 32-bit page index + 32-bit byte offset
- Dynamic Storage memory cache eviction protocol triggered by Execution demands

**Production Failure Modes & Incident Triage:**
- Executor Local Disk Full during Massive Spill: High-volume join spills hundreds of gigabytes, exhausting worker local SSD storage; increase shuffle partition count by 5x and eliminate wide join skew.
- Driver OutOfMemoryError during `collect()`: Developer executes `df.collect()` on a multi-million row DataFrame, overwhelming driver heap; replace with `.take(100)` or write results directly to storage.
- Executor Container Killed by YARN/K8s (OOM-killer): Physical memory usage exceeded `spark.executor.memory` + `memoryOverhead`; increase `spark.executor.memoryOverhead` to 15-20% of executor memory.

**Governance & Regulatory Compliance:**
- Encrypted local disk storage protecting spilled shuffle blocks containing sensitive data
- Automated FinOps alerting flagging jobs with high spill-to-execution ratios
- Cluster policy guardrails enforcing memory-to-core ratios across developer environments
- Predictable pipeline execution times ensuring compliance with data delivery SLAs

[Back to diagrams](#diagrams)

<a id="spark-streaming-state-store"></a>
### Spark Structured Streaming State Store & Watermarking Mechanics
**HDFSBackedStateStore vs RocksDB, Stateful Streaming Aggregations, and Watermark State Eviction**

**Tags:** `Spark Streaming` · `Structured Streaming` · `State Store` · `RocksDB` · `Watermarking` · `Stateful Processing` · `Event Time` · `Deduplication` · `Checkpoints` · [📖 Official Docs](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#watermarking)

![Spark Structured Streaming State Store & Watermarking Mechanics](../../../assets/whiteboards/spark_streaming_state_store.webp)

**Overview:** Architectural breakdown of stateful stream processing in Apache Spark Structured Streaming. Compares in-memory JVM heap state storage (HDFSBackedStateStore) against native off-heap embedded key-value storage (RocksDBStateStore). Details stateful stream-stream joins, event-time watermarking (`withWatermark`), late-arriving data handling, state snapshotting to cloud storage checkpoints, and bounded state eviction.

**Key Architecture Points:**
- Stateful Streaming Operations: Required for windowed aggregations (`groupBy(window(ts, '1 hour'))`), stream-stream joins, streaming deduplication (`dropDuplicates`), and arbitrary stateful operations (`transformWithState` in Spark 4.0+, legacy `flatMapGroupsWithState`).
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

<a id="photon-engine-vs-jvm"></a>
### Databricks Photon Native C++ Engine vs. Classic Spark JVM
**Instruction-Level Vectorization, CPU Cache Locality, SIMD Registers, and Zero-GC Memory Management**

**Tags:** `Databricks Photon` · `Classic Spark JVM` · `C++ Engine` · `Vectorized Execution` · `SIMD` · `AVX-512` · `Garbage Collection` · `Tungsten` · `CPU Cache Locality` · [📖 Official Docs](https://docs.databricks.com/en/runtime/photon.html)

![Databricks Photon Native C++ Engine vs. Classic Spark JVM](../../../assets/whiteboards/photon_engine_vs_jvm.webp)

**Overview:** Architectural shootout between the Databricks native C++ Photon execution engine and classic Apache Spark JVM execution. Explores instruction-level vectorization, CPU L1/L2 cache line alignment, SIMD register pipelining, explicit off-heap C++ memory allocation vs JVM Garbage Collection overhead, and operator-level performance benchmarking across analytical SQL, heavy joins, and aggregations.

**Key Architecture Points:**
- Vectorized vs Iterator Execution: Classic Spark evaluates rows using the Volcano iterator model (`next()`) wrapped in Whole-Stage CodeGen; Photon processes column vectors of 1024 values in tightly unrolled C++ loops.
- Hardware SIMD Utilization: Photon leverages modern CPU vector registers (AVX-2, AVX-512) to execute single-instruction arithmetic, filtering, and hashing across multiple data values simultaneously.
- CPU Cache Line Alignment: Data in Photon vector batches is arranged contiguously in memory, fitting perfectly into CPU L1/L2/L3 cache lines and eliminating CPU pipeline stalls caused by cache misses.
- Zero JVM Garbage Collection: Photon manages all execution memory explicitly using custom C++ allocators, completely eliminating JVM stop-the-world GC pauses.
- Elimination of Janino Bytecode Limits: Bypasses the JVM 64KB method bytecode compilation limit that frequently forces classic Spark to drop out of Whole-Stage CodeGen into interpreted mode.
- High-Speed String & Decimal Processing: Replaces inefficient Java UTF-16 string representations and arbitrary-precision BigDecimal objects with custom, memory-aligned C++ string and 128-bit decimal structures.
- Dynamic Operator Fallback: Queries are transparently hybrid: supported operators execute in native Photon C++, while unsupported custom UDFs execute seamlessly in classic JVM Spark.

> **Architect Note:** Classic Spark pushed JVM execution to its theoretical limits using Tungsten binary formats and Janino Whole-Stage CodeGen. However, the JVM remains fundamentally hindered by virtual method dispatches, object boxing, unpredictable Garbage Collection pauses, and inability to exploit modern CPU vector instructions. Photon rewrites the execution layer in native C++, processing 1024 elements per vector batch with zero GC overhead. Architects should deploy Photon for data warehousing, heavy BI, and large ELT transformations where query speedups of 2x-5x easily offset the modest DBU price premium.

<details>
<summary><strong>Multi-Persona Architectural Breakdown (Click to expand)</strong></summary>

- **Enterprise Architect:** Evaluates platform-wide FinOps impact of Photon; designates workloads that benefit from Photon vs standard runtimes; designs cluster policy templates for business units.
- **Senior Data Engineer:** Inspects query DAGs in the Spark UI to verify `PhotonGroupingAgg`, `PhotonHashJoin`, and `PhotonScan` operators are active; profiles query speedups using CPU performance counters.
- **Data Engineer:** Enables Photon with a single toggle in cluster configuration; refactors legacy Python/Java UDFs into native Spark SQL expressions to prevent Photon fallback penalties.
- **Data Steward:** Verifies that Photon enforces identical security filtering, row-level masking, and data precision semantics as the classic JVM runtime.
- **Business Analyst:** Experiences transformative sub-second query response times on complex, multi-join BI dashboards in Databricks SQL.

</details>

**Under-the-Hood Technical Mechanisms:**
- Columnar batch vector processing executing 1024 elements per vector cycle
- Hardware AVX-512 SIMD vector register instruction compilation
- Custom C++ memory allocator utilizing POSIX memalign for CPU cache line alignment
- Dynamic execution bridge marshalling data between C++ Photon and JVM Spark memory
- High-speed native C++ hash table and bloom filter implementations

**Production Failure Modes & Incident Triage:**
- Higher DBU Consumption without Performance Gain: Workload is heavily I/O bound or network bound (e.g. streaming file ingestion without aggregations) where Photon CPU speedups don't offset the DBU cost; disable Photon on pure I/O streaming pipelines.
- Frequent Fallback Transitions: Query contains custom Java/Scala UDFs, forcing data to be constantly serialized between C++ and JVM memory; rewrite UDFs as native Spark SQL functions to keep execution entirely within Photon.
- Memory Allocation Pressure on Small VMs: Photon requires dedicated off-heap native memory; running on VMs with low memory-to-core ratios can cause allocation failures; select VM instances with at least 4GB RAM per core.

**Governance & Regulatory Compliance:**
- Identical mathematical and logical precision guarantees between Photon and classic Spark
- Centralized governance via Unity Catalog enforced transparently by the Photon scan engine
- Audit telemetry recording Photon execution metrics in system billing and query history tables
- Zero plain-text memory leakage ensured through strict memory zeroing protocols

[Back to diagrams](#diagrams)
