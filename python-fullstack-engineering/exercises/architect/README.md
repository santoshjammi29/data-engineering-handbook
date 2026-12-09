# Architect Tier Exercises (35 Hands-On Problems)

> **Navigation:** [Exercises Home](../README.md) · [Corresponding Solutions](../../solutions/architect/README.md) · [Track Home](../../README.md)

Stub module: [`exercises_architect.py`](exercises_architect.py) · Solution module: [`solutions_architect.py`](../../solutions/architect/solutions_architect.py)

| # | Exercise | Summary | Solution |
| ---: | :--- | :--- | :--- |
| 1 | `ex_arc_001` | Select active-active vs. active-passive multi-region DR topology based on RPO and replication lag. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 2 | `ex_arc_002` | Enforce sovereign data-residency routing policy (e.g., EU->eu-west, IN->in-central). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 3 | `ex_arc_003` | Audit Data Mesh domain products for required SLA, owner, and schema contract metadata. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 4 | `ex_arc_004` | Model Medallion (Bronze/Silver/Gold) storage footprint and monthly ADLS/S3 cost. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 5 | `ex_arc_005` | Recommend compute engine (DUCKDB_SINGLE_NODE, POLARS_WORKER, SPARK_PHOTON) by data volume and SLA. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 6 | `ex_arc_006` | Size Kafka topic partitions and disk footprint for peak payment throughput. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 7 | `ex_arc_007` | Compute composite end-to-end SLA availability for serial vs. parallel redundant services. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 8 | `ex_arc_008` | Validate Medallion layer dependency direction (Bronze -> Silver -> Gold, zero backward edges). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 9 | `ex_arc_009` | Evaluate Unity Catalog / ABAC column-masking & row-filter access decisions. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 10 | `ex_arc_010` | Track Strangler Fig legacy core-banking migration progress percentage. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 11 | `ex_arc_011` | Evaluate shadow-mode parity between legacy and new settlement engines before cutover. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 12 | `ex_arc_012` | Assign tenants to isolation tiers (DEDICATED_CELL vs. POOLED_RLS) based on regulatory tier and volume. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 13 | `ex_arc_013` | Validate CQRS eventual consistency lag between write-side sequence and read-side projection. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 14 | `ex_arc_014` | Compute regulatory framework coverage percentage per standard (BCBS-239, DORA, PCI-DSS). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 15 | `ex_arc_015` | Identify FinOps cost optimization candidates (idle clusters or >30% over-provisioned compute). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 16 | `ex_arc_016` | Perform consumer-driven contract impact analysis before deprecating API fields. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 17 | `ex_arc_017` | Route a key to a storage node using deterministic rendezvous (HRW) hashing. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 18 | `ex_arc_018` | Prioritize STRIDE threat model entries by risk score = likelihood * impact descending. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 19 | `ex_arc_019` | Select governed LLM routing tier (LOCAL_SMALL vs. CLOUD_FRONTIER) enforcing PII boundary. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 20 | `ex_arc_020` | Recommend Delta Liquid Clustering keys vs. Partitioning based on table size and cardinality. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 21 | `ex_arc_021` | Audit KMS encryption key rotation compliance across environments. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 22 | `ex_arc_022` | Evaluate multi-tier API latency SLO compliance across Gold/Silver/Bronze services. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 23 | `ex_arc_023` | Compute immutable audit-log Merkle checkpoint manifest for regulatory submission. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 24 | `ex_arc_024` | Identify single points of failure (high fan-in nodes referenced by >= 3 downstream services). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 25 | `ex_arc_025` | Select ingestion architecture (STREAMING_KAFKA, MICROBATCH_AUTOLOADER, SCHEDULED_BATCH) by freshness SLA. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 26 | `ex_arc_026` | Compute FinOps chargeback variance and trigger alert if spend exceeds 90% of budget. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 27 | `ex_arc_027` | Validate Zero-Trust network segmentation ensuring private endpoints and no public DB ingress. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 28 | `ex_arc_028` | Audit event schema version compatibility between producers and consumers (major version must match). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 29 | `ex_arc_029` | Recommend database scaling pattern (READ_REPLICAS, SHARDING, SINGLE_PRIMARY) from read/write QPS. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 30 | `ex_arc_030` | Compute overall platform operational resilience score (0-100) from golden signals. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 31 | `ex_arc_031` | Validate AI Model Risk Management (SR 11-7) governance gate before production promotion. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 32 | `ex_arc_032` | Trace upstream BCBS-239 regulatory report lineage back to all source tables. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 33 | `ex_arc_033` | Evaluate ROI of high-availability architecture upgrade against expected outage loss. | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 34 | `ex_arc_034` | Identify eligible low-risk maintenance windows (`traffic_pct < 15` and `no_settlement_cutoff`). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
| 35 | `ex_arc_035` | Evaluate Well-Architected Banking Platform readiness across 6 pillars (each 0-100). | [`solutions_architect.py`](../../solutions/architect/solutions_architect.py) |
