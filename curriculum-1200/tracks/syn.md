# Azure Synapse Analytics

> Track ID: `syn` · Source reference: `Azure_Synapse_Analytics_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`syn-01` Service boundaries](#syn-01-service-boundaries)
- [`syn-02` MPP execution](#syn-02-mpp-execution)
- [`syn-03` Distribution design](#syn-03-distribution-design)
- [`syn-04` Physical storage](#syn-04-physical-storage)
- [`syn-05` Warehouse modelling](#syn-05-warehouse-modelling)
- [`syn-06` Fast ingestion](#syn-06-fast-ingestion)
- [`syn-07` CTAS and publishing](#syn-07-ctas-and-publishing)
- [`syn-08` Partition management](#syn-08-partition-management)
- [`syn-09` Statistics and tuning](#syn-09-statistics-and-tuning)
- [`syn-10` Workload management](#syn-10-workload-management)
- [`syn-11` Incident diagnosis](#syn-11-incident-diagnosis)
- [`syn-12` Serverless file access](#syn-12-serverless-file-access)
- [`syn-13` Serverless scan economics](#syn-13-serverless-scan-economics)
- [`syn-14` External tables and exports](#syn-14-external-tables-and-exports)
- [`syn-15` Semi-structured lake data](#syn-15-semi-structured-lake-data)
- [`syn-16` Synapse Spark notebooks](#syn-16-synapse-spark-notebooks)
- [`syn-17` Integration pipelines](#syn-17-integration-pipelines)
- [`syn-18` Identity and network](#syn-18-identity-and-network)
- [`syn-19` Cost and capacity](#syn-19-cost-and-capacity)
- [`syn-20` Recovery and reconciliation](#syn-20-recovery-and-reconciliation)

## syn-01 — Service boundaries

### Concepts

#### syn-001 (#1): Workspace

Administrative container connecting SQL, Spark and integration resources. *(p. 3)*

```bash
az synapse workspace show -n lab -g rg
```

#### syn-002 (#2): Dedicated pool

Provisioned distributed warehouse with persistent internal tables. *(p. 3)*

```bash
az synapse sql pool list -g rg --workspace-name lab
```

#### syn-003 (#3): Serverless endpoint

On-demand SQL service reads files through a distinct hostname. *(p. 3)*

```text
lab-ondemand.sql.azuresynapse.net
```

#### syn-004 (#4): Dedicated endpoint

Connects a client to a provisioned pool database. *(p. 3)*

```text
lab.sql.azuresynapse.net
```

#### syn-005 (#5): Spark pool

Managed compute for distributed notebooks and transformations. *(p. 3)*

```bash
az synapse spark pool list -g rg --workspace-name lab
```

#### syn-006 (#6): Database context

Identifies the selected database before executing scripts. *(p. 3)*

```sql
SELECT DB_NAME()
```

#### syn-007 (#7): Effective user

Shows the current database principal. *(p. 3)*

```sql
SELECT USER_NAME()
```

#### syn-008 (#8): Schema boundary

Groups warehouse objects under a common namespace. *(p. 3)*

```sql
CREATE SCHEMA stage
```

#### syn-009 (#9): Lake address

ABFS URI identifies a container and storage account. *(p. 3)*

```text
abfss://raw@store.dfs.core.windows.net/pay
```

#### syn-010 (#10): Object inventory

Lists visible tables for discovery. *(p. 3)*

```sql
SELECT name FROM sys.tables
```

### Interview Drills

- **`syn-01-q1` (p. 3):** Which engine should handle occasional Parquet queries?
  - **Answer:** Start with serverless SQL. Compare repeated scan costs with loading curated data into dedicated compute.
- **`syn-01-q2` (p. 3):** When would you choose Spark over SQL?
  - **Answer:** Complex nested transformations or custom distributed libraries can justify Spark compute.

### Advanced Case: Mixed engine consistency

- **Symptom:** A lake report and warehouse disagree during ingestion.
- **Diagnostic Check:** Compare the source snapshot IDs and successful publication times before comparing sums.
- **Decision & Trade-off:** Expose a common published batch watermark across engines. Delay consumers that require aligned snapshots.
- **Acceptance Test:** Both surfaces return identical currency totals for the same published batch.

## syn-02 — MPP execution

Projects: [`project-11`](../projects-and-labs.md#project-11)

### Concepts

#### syn-011 (#11): Control node

Coordinates SQL requests and assembles distributed results. *(p. 4)*

```sql
SELECT request_id,status FROM sys.dm_pdw_exec_requests
```

#### syn-012 (#12): Compute nodes

Run distributed steps on slices of warehouse data. *(p. 4)*

```sql
SELECT * FROM sys.dm_pdw_nodes
```

#### syn-013 (#13): Distribution

A dedicated pool divides table data among 60 logical distributions. *(p. 4)*

```sql
SELECT * FROM sys.pdw_distributions
```

#### syn-014 (#14): Physical mapping

Connects one logical table to its internal physical name. *(p. 4)*

```sql
SELECT * FROM sys.pdw_table_mappings
```

#### syn-015 (#15): Node tables

Expose physical copies and distribution placement. *(p. 4)*

```sql
SELECT * FROM sys.pdw_nodes_tables
```

#### syn-016 (#16): Distributed plan

EXPLAIN shows proposed data motion before running a query. *(p. 4)*

```sql
EXPLAIN SELECT acct,SUM(amt) FROM pay GROUP BY acct
```

#### syn-017 (#17): Request steps

Individual operations reveal where distributed time is spent. *(p. 4)*

```sql
SELECT * FROM sys.dm_pdw_request_steps WHERE request_id='QID1'
```

#### syn-018 (#18): SQL workers

Show per-distribution execution of a SQL step. *(p. 4)*

```sql
SELECT * FROM sys.dm_pdw_sql_requests
```

#### syn-019 (#19): Data movement

DMS workers report distributed transfers. *(p. 4)*

```sql
SELECT * FROM sys.dm_pdw_dms_workers
```

#### syn-020 (#20): Request label

Attaches a searchable workload tag to a query. *(p. 4)*

```sql
SELECT COUNT(*) FROM pay OPTION(LABEL='count_pay')
```

### Interview Drills

- **`syn-02-q1` (p. 4):** Why can a small result take minutes?
  - **Answer:** Large intermediate shuffles or scans can precede a tiny final aggregation. Inspect request steps.
- **`syn-02-q2` (p. 4):** Does scaling change the distribution count?
  - **Answer:** A dedicated pool still uses 60 distributions. Scaling changes the resources serving them.

### Advanced Case: Movement amplification

- **Symptom:** A small result transfers far more bytes than the final output.
- **Diagnostic Check:** Use request steps to locate the first large move and inspect its projected fields.
- **Decision & Trade-off:** Filter and aggregate before redistribution when grain allows. Preserve keys required by later joins.
- **Acceptance Test:** Moved bytes fall while grouped totals and distinct entity counts stay stable.

## syn-03 — Distribution design

Projects: [`project-03`](../projects-and-labs.md#project-03) · Verified Labs: [`lab-05`](../projects-and-labs.md#lab-05)

### Concepts

#### syn-021 (#21): Hash placement

Routes equal keys to the same distribution. *(p. 5)*

```sql
WITH (DISTRIBUTION=HASH(acct))
```

#### syn-022 (#22): Round robin

Spreads rows without preserving business-key locality. *(p. 5)*

```sql
WITH (DISTRIBUTION=ROUND_ROBIN)
```

#### syn-023 (#23): Replication

Caches full small table copies on compute nodes. *(p. 5)*

```sql
WITH (DISTRIBUTION=REPLICATE)
```

#### syn-024 (#24): Policy discovery

Reports the distribution strategy of each table. *(p. 5)*

```sql
SELECT * FROM sys.pdw_table_distribution_properties
```

#### syn-025 (#25): Distribution key

Identifies which column participates in hash routing. *(p. 5)*

```sql
SELECT * FROM sys.pdw_column_distribution_properties
```

#### syn-026 (#26): Local join

Matching hash keys allow co-located comparisons. *(p. 5)*

```sql
SELECT p.id FROM pay p JOIN accounts a ON p.acct=a.acct
```

#### syn-027 (#27): Local aggregate

Grouping by the hash key can avoid redistribution. *(p. 5)*

```sql
SELECT acct,SUM(amt) FROM pay GROUP BY acct
```

#### syn-028 (#28): Low cardinality

Few key values constrain the number of active distributions. *(p. 5)*

```sql
SELECT COUNT(DISTINCT region) FROM pay
```

#### syn-029 (#29): Null hotspot

Null keys under a single-column hash can concentrate work. *(p. 5)*

```sql
SELECT COUNT(*) FROM pay WHERE acct IS NULL
```

#### syn-030 (#30): Replicated cache

Tracks whether a replicated table needs cache rebuilding. *(p. 5)*

```sql
SELECT * FROM sys.pdw_replicated_table_cache_state
```

### Interview Drills

- **`syn-03-q1` (p. 5):** Why can hash distribution still shuffle a join?
  - **Answer:** Both large inputs need compatible distribution columns and matching join keys with compatible types.
- **`syn-03-q2` (p. 5):** Should you distribute on a date?
  - **Answer:** A single-day load can concentrate on one distribution. Consider a high-cardinality join key.

### Advanced Case: Conditional skew

- **Symptom:** Overall distribution looks balanced but one day's query stalls.
- **Diagnostic Check:** Compare per-distribution row counts after the actual date filter, not just the entire table.
- **Decision & Trade-off:** Select a high-cardinality routing key common in important joins. Test full and incremental windows separately.
- **Acceptance Test:** Maximum worker time improves without introducing a more expensive shuffle elsewhere.

## syn-04 — Physical storage

### Concepts

#### syn-031 (#31): Heap

Unordered storage avoids maintaining a clustered structure during staging. *(p. 6)*

```sql
WITH (DISTRIBUTION=ROUND_ROBIN,HEAP)
```

#### syn-032 (#32): Clustered columnstore

Compressed segments favor broad analytical scans. *(p. 6)*

```sql
WITH (CLUSTERED COLUMNSTORE INDEX)
```

#### syn-033 (#33): Clustered rowstore

Orders leaf data by a selected key. *(p. 6)*

```sql
WITH (CLUSTERED INDEX(id))
```

#### syn-034 (#34): Secondary index

Adds an alternate lookup path with write overhead. *(p. 6)*

```sql
CREATE INDEX ix ON pay(acct)
```

#### syn-035 (#35): Ordered columnstore

Sorts selected columns during index construction to improve elimination. *(p. 6)*

```sql
WITH (CLUSTERED COLUMNSTORE INDEX ORDER(daykey))
```

#### syn-036 (#36): Index inventory

Identifies physical structures for a table. *(p. 6)*

```sql
SELECT type_desc FROM sys.indexes WHERE object_id=OBJECT_ID('pay')
```

#### syn-037 (#37): Rowgroup state

Exposes open, closed and compressed groups per node. *(p. 6)*

```sql
SELECT * FROM sys.pdw_nodes_column_store_row_groups
```

#### syn-038 (#38): Page footprint

Partition statistics expose used pages and local row totals. *(p. 6)*

```sql
SELECT * FROM sys.dm_pdw_nodes_db_partition_stats
```

#### syn-039 (#39): Space breakdown

Shows distribution-level reserved and used storage. *(p. 6)*

```sql
DBCC PDW_SHOWSPACEUSED('dbo.pay')
```

#### syn-040 (#40): Index rebuild

Reconstructs a structure to improve degraded layout. *(p. 6)*

```sql
ALTER INDEX ALL ON pay REBUILD
```

### Interview Drills

- **`syn-04-q1` (p. 6):** Why are tiny dimension tables poor columnstore candidates?
  - **Answer:** Each distribution receives too few rows to compress well. Compare a small replicated rowstore.
- **`syn-04-q2` (p. 6):** Why would a reporting scan need many reads?
  - **Answer:** Check compressed rowgroup density, segment pruning and whether the query projects unnecessary fields.

### Advanced Case: Rowgroup trimming

- **Symptom:** A columnstore scan spends too much time reading tiny groups.
- **Diagnostic Check:** Group compressed rowgroup sizes by distribution and partition after ingestion.
- **Decision & Trade-off:** Combine small incoming batches in staging, then load fewer larger batches. Keep freshness within its service objective.
- **Acceptance Test:** Compare compressed group density, load duration and physical reads under identical filters.

## syn-05 — Warehouse modelling

### Concepts

#### syn-041 (#41): Fact grain

Defines the business event represented by one row. *(p. 7)*

```sql
SELECT id FROM pay GROUP BY id HAVING COUNT(*)>1
```

#### syn-042 (#42): Dimension key

A stable surrogate joins facts to an entity version. *(p. 7)*

```sql
SELECT p.id,a.sk FROM pay p JOIN dim a ON p.sk=a.sk
```

#### syn-043 (#43): Conformed dimension

Multiple fact tables use a shared entity definition. *(p. 7)*

```sql
SELECT sk FROM sales INTERSECT SELECT sk FROM returns
```

#### syn-044 (#44): Degenerate dimension

An operational identifier stays directly in a fact. *(p. 7)*

```sql
SELECT order_no,SUM(amt) FROM pay GROUP BY order_no
```

#### syn-045 (#45): Additive measure

Sums across compatible groups and time periods. *(p. 7)*

```sql
SELECT SUM(amt) FROM pay
```

#### syn-046 (#46): Snapshot measure

A balance is meaningful at a chosen instant. *(p. 7)*

```sql
SELECT SUM(bal) FROM balances WHERE daykey=20250131
```

#### syn-047 (#47): Weighted rate

Divides combined numerators by combined denominators. *(p. 7)*

```sql
SELECT SUM(amt)*1.0/NULLIF(SUM(qty),0) FROM sales
```

#### syn-048 (#48): Historical match

Half-open validity periods select the applicable version. *(p. 7)*

```sql
ON p.acct=d.acct AND p.ts>=d.starts AND p.ts<d.ends
```

#### syn-049 (#49): Orphan fact

A missing dimension match requires remediation. *(p. 7)*

```sql
SELECT p.id FROM pay p LEFT JOIN dim d ON p.sk=d.sk WHERE d.sk IS NULL
```

#### syn-050 (#50): Unenforced uniqueness

Dedicated metadata can assert uniqueness without validating rows. *(p. 7)*

```sql
PRIMARY KEY NONCLUSTERED NOT ENFORCED
```

### Interview Drills

- **`syn-05-q1` (p. 7):** Why does a report double-count payments?
  - **Answer:** Verify one row per fact key and exactly one matching dimension version for each event.
- **`syn-05-q2` (p. 7):** Can you trust an unenforced primary key?
  - **Answer:** Validate uniqueness before declaring it and after each load. Incorrect metadata can affect query results.

### Advanced Case: Late dimensions

- **Symptom:** An inner join hides transactions because a dimension arrives late.
- **Diagnostic Check:** Anti-join fact keys to valid dimension versions and compare unmatched value by business date.
- **Decision & Trade-off:** Use a controlled unknown member and schedule deterministic rekeying after the dimension arrives.
- **Acceptance Test:** Fact count and monetary total remain constant before and after rekeying.

## syn-06 — Fast ingestion

### Concepts

#### syn-051 (#51): COPY target

Loads external files into an existing dedicated table. *(p. 8)*

```sql
COPY INTO stage.pay FROM 'https://store.blob.core.windows.net/raw/pay/' WITH (FILE_TYPE='PARQUET')
```

#### syn-052 (#52): CSV format

Chooses a delimited input parser. *(p. 8)*

```sql
WITH (FILE_TYPE='CSV')
```

#### syn-053 (#53): Header skip

Starts import at the second record. *(p. 8)*

```sql
FIRSTROW=2
```

#### syn-054 (#54): Delimiter

Separates fields in a non-comma source. *(p. 8)*

```sql
FIELDTERMINATOR=';'
```

#### syn-055 (#55): Quote escape

Defines the character enclosing delimited text. *(p. 8)*

```sql
FIELDQUOTE='"'
```

#### syn-056 (#56): Managed credential

Uses workspace identity for authorized storage access. *(p. 8)*

```sql
CREDENTIAL=(IDENTITY='Managed Identity')
```

#### syn-057 (#57): Reject threshold

Bounds tolerated malformed input during a supported load. *(p. 8)*

```sql
MAXERRORS=0
```

#### syn-058 (#58): Bulk stage

Creates a minimally structured distributed landing table. *(p. 8)*

```sql
CREATE TABLE stage.pay(id bigint,amt decimal(18,2)) WITH(DISTRIBUTION=ROUND_ROBIN,HEAP)
```

#### syn-059 (#59): Batch reconciliation

Compares landed counts and control sums with the manifest. *(p. 8)*

```sql
SELECT COUNT_BIG(*),SUM(amt) FROM stage.pay
```

#### syn-060 (#60): Typed promotion

Inserts validated fields into the final grain. *(p. 8)*

```sql
INSERT dbo.pay(id,amt) SELECT id,amt FROM stage.pay WHERE id IS NOT NULL
```

### Interview Drills

- **`syn-06-q1` (p. 8):** Why load into a heap first?
  - **Answer:** A cheap landing step isolates source parsing from redistribution, validation and final compression.
- **`syn-06-q2` (p. 8):** Why split a large source file?
  - **Answer:** Multiple balanced files enable parallel reads. Too many tiny files create overhead.

### Advanced Case: Reject accountability

- **Symptom:** A nightly bulk load completes below the expected row count.
- **Diagnostic Check:** Compare file manifest counts with staged, rejected and skipped input rows.
- **Decision & Trade-off:** Preserve failed records by source location and reason. Block publishing when unexplained differences remain.
- **Acceptance Test:** Every input row is accounted for once and corrected rejects replay without duplication.

## syn-07 — CTAS and publishing

Projects: [`project-04`](../projects-and-labs.md#project-04)

### Concepts

#### syn-061 (#61): CTAS

Creates and fills a new table in parallel. *(p. 9)*

```sql
CREATE TABLE copy1 WITH(DISTRIBUTION=HASH(id)) AS SELECT * FROM pay
```

#### syn-062 (#62): Redistribution

Rebuilds a table with a better routing key. *(p. 9)*

```sql
CREATE TABLE by_acct WITH(DISTRIBUTION=HASH(acct)) AS SELECT * FROM pay
```

#### syn-063 (#63): Type enforcement

An explicit conversion stabilizes output precision. *(p. 9)*

```sql
SELECT CAST(amt AS decimal(19,4)) AS amt FROM pay
```

#### syn-064 (#64): Nullability control

ISNULL can supply a deterministic replacement in a projection. *(p. 9)*

```sql
SELECT ISNULL(amt,0) AS amt FROM pay
```

#### syn-065 (#65): Deduplicating rewrite

Ranks versions so a replacement can select one winner. *(p. 9)*

```sql
ROW_NUMBER() OVER(PARTITION BY id ORDER BY rev DESC,seq DESC)
```

#### syn-066 (#66): Schema comparison

Checks output field definitions after transformation. *(p. 9)*

```sql
SELECT COLUMN_NAME,DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='copy1'
```

#### syn-067 (#67): Parity check

Finds missing projected records before cutover. *(p. 9)*

```sql
SELECT id FROM pay EXCEPT SELECT id FROM copy1
```

#### syn-068 (#68): Object rename

Changes a physical name in a coordinated release. *(p. 9)*

```sql
RENAME OBJECT dbo.copy1 TO pay_v2
```

#### syn-069 (#69): Stable view

Lets consumers keep the same object while the base changes. *(p. 9)*

```sql
ALTER VIEW dbo.current_pay AS SELECT id, amt FROM dbo.pay_v2
```

#### syn-070 (#70): Permission replay

Restores reader access to a newly published interface. *(p. 9)*

```sql
GRANT SELECT ON OBJECT::dbo.current_pay TO analysts
```

### Interview Drills

- **`syn-07-q1` (p. 9):** Why did a CTAS migration change precision?
  - **Answer:** The query projection determines output types. Cast explicitly and verify metadata before switching consumers.
- **`syn-07-q2` (p. 9):** How do you switch consumers safely?
  - **Answer:** Reconcile both directions, preserve access and switch a stable view under change control.

### Advanced Case: Metadata-preserving cutover

- **Symptom:** A new CTAS table has correct rows but dashboards fail.
- **Diagnostic Check:** Compare grant lists, data types, nullability and dependent object references before swapping.
- **Decision & Trade-off:** Publish through a stable view and pregrant access to approved principals. Retain the prior backing table until acceptance.
- **Acceptance Test:** Exercise the view using the reporting identity and demonstrate a backward switch.

## syn-08 — Partition management

### Concepts

#### syn-071 (#71): Range partition

Divides rows by an ordered column inside each distribution. *(p. 10)*

```sql
PARTITION(daykey RANGE RIGHT FOR VALUES(20250201))
```

#### syn-072 (#72): Right boundary

Assigns the exact boundary to the newer interval. *(p. 10)*

```sql
WHERE daykey>=20250201
```

#### syn-073 (#73): Closed upper bound

RANGE LEFT includes the boundary in the previous interval. *(p. 10)*

```sql
PARTITION(daykey RANGE LEFT FOR VALUES(20250131))
```

#### syn-074 (#74): Elimination

Direct bounds allow unnecessary partitions to be skipped. *(p. 10)*

```sql
WHERE daykey>=20250101 AND daykey<20250201
```

#### syn-075 (#75): Partition inventory

Lists partition numbers per index. *(p. 10)*

```sql
SELECT partition_number FROM sys.partitions WHERE object_id=OBJECT_ID('pay')
```

#### syn-076 (#76): Boundary metadata

Shows configured boundary values. *(p. 10)*

```sql
SELECT * FROM sys.partition_range_values
```

#### syn-077 (#77): Future split

Introduces a new boundary, preferably in an empty range. *(p. 10)*

```sql
ALTER TABLE pay SPLIT RANGE(20250301)
```

#### syn-078 (#78): Partition switch

Transfers compatible data to an empty matching target. *(p. 10)*

```sql
ALTER TABLE pay SWITCH PARTITION 2 TO archive PARTITION 2
```

#### syn-079 (#79): Boundary merge

Combines adjacent ranges after old data has moved. *(p. 10)*

```sql
ALTER TABLE pay MERGE RANGE(20250201)
```

#### syn-080 (#80): Row budget

Estimates average rows per partition per distribution. *(p. 10)*

```sql
SELECT 600000000.0/60/12
```

### Interview Drills

- **`syn-08-q1` (p. 10):** Why avoid daily partitions on a modest fact table?
  - **Answer:** Each partition is further split across distributions. Sparse rowgroups reduce compression.
- **`syn-08-q2` (p. 10):** Can you switch unrelated tables?
  - **Answer:** Check column types, distribution policy, indexes and boundary alignment before any switch.

### Advanced Case: Empty-boundary planning

- **Symptom:** A monthly partition split unexpectedly moves large volumes.
- **Diagnostic Check:** Check row counts adjacent to the proposed boundary and index layout.
- **Decision & Trade-off:** Pre-create future boundaries while empty. Schedule a controlled rewrite for already occupied incompatible ranges.
- **Acceptance Test:** Verify first and last records around midnight and monitor step duration.

## syn-09 — Statistics and tuning

Projects: [`project-11`](../projects-and-labs.md#project-11)

### Concepts

#### syn-081 (#81): Statistics inventory

Locates optimizer summaries for an object. *(p. 11)*

```sql
SELECT name FROM sys.stats WHERE object_id=OBJECT_ID('pay')
```

#### syn-082 (#82): Single-column statistic

Captures the distribution of a predicate key. *(p. 11)*

```sql
CREATE STATISTICS s_acct ON pay(acct)
```

#### syn-083 (#83): Full scan

Uses all rows when computing a statistic at added cost. *(p. 11)*

```sql
UPDATE STATISTICS pay s_acct WITH FULLSCAN
```

#### syn-084 (#84): Sampled refresh

Estimates a distribution from part of the table. *(p. 11)*

```sql
UPDATE STATISTICS pay s_acct WITH SAMPLE 20 PERCENT
```

#### syn-085 (#85): Histogram

Shows value steps and frequency estimates. *(p. 11)*

```sql
DBCC SHOW_STATISTICS('pay','s_acct')
```

#### syn-086 (#86): Selective projection

Reduces data carried through exchanges. *(p. 11)*

```sql
SELECT id,amt FROM pay
```

#### syn-087 (#87): Early reduction

Aggregates many source events before later joins. *(p. 11)*

```sql
SELECT acct,SUM(amt) total FROM pay GROUP BY acct
```

#### syn-088 (#88): Materialized view

Maintains a reusable physical aggregation. *(p. 11)*

```sql
CREATE MATERIALIZED VIEW mv WITH(DISTRIBUTION=HASH(acct)) AS SELECT acct, COUNT_BIG(*) n FROM pay GROUP BY acct
```

#### syn-089 (#89): Result cache

Allows eligible repeated results to be reused. *(p. 11)*

```sql
SET RESULT_SET_CACHING ON
```

#### syn-090 (#90): Cache diagnostics

Reports hit status for completed requests. *(p. 11)*

```sql
SELECT request_id,result_cache_hit FROM sys.dm_pdw_exec_requests
```

### Interview Drills

- **`syn-09-q1` (p. 11):** A large load changed join order. What should you check?
  - **Answer:** Check freshness of join-column statistics and compare movement estimates with actual steps.
- **`syn-09-q2` (p. 11):** Will refreshing statistics always help?
  - **Answer:** A bad distribution key still requires movement. Compare plans and actual transferred rows.

### Advanced Case: Stale dimension estimates

- **Symptom:** A changed dimension is still broadcast as if tiny.
- **Diagnostic Check:** Compare estimated cardinality with current counts and the last statistics refresh.
- **Decision & Trade-off:** Refresh targeted statistics and recompile a representative request before changing physical layout.
- **Acceptance Test:** Movement choice improves across both ordinary and month-end workloads.

## syn-10 — Workload management

### Concepts

#### syn-091 (#91): Resource class

A role controls resource allocation for eligible requests. *(p. 12)*

```sql
EXEC sp_addrolemember 'mediumrc','loader'
```

#### syn-092 (#92): Workload group

Defines resource bounds and minimum request grant. *(p. 12)*

```sql
CREATE WORKLOAD GROUP etl WITH(MIN_PERCENTAGE_RESOURCE=0, CAP_PERCENTAGE_RESOURCE=100, REQUEST_MIN_RESOURCE_GRANT_PERCENT=10)
```

#### syn-093 (#93): Classifier

Routes matching principals into a group. *(p. 12)*

```sql
CREATE WORKLOAD CLASSIFIER c WITH(WORKLOAD_GROUP='etl',MEMBERNAME='loader')
```

#### syn-094 (#94): Importance

Prioritizes waiting requests without creating capacity. *(p. 12)*

```sql
OPTION(IMPORTANCE=HIGH)
```

#### syn-095 (#95): Group catalogue

Shows configured group policies. *(p. 12)*

```sql
SELECT * FROM sys.workload_management_workload_groups
```

#### syn-096 (#96): Classifier catalogue

Lists active routing definitions. *(p. 12)*

```sql
SELECT * FROM sys.workload_management_workload_classifiers
```

#### syn-097 (#97): Group statistics

Reports workload activity and resource usage. *(p. 12)*

```sql
SELECT * FROM sys.dm_workload_management_workload_groups_stats
```

#### syn-098 (#98): Queue delay

Time between submission and execution start. *(p. 12)*

```sql
SELECT DATEDIFF(ms,submit_time, start_time) FROM sys.dm_pdw_exec_requests
```

#### syn-099 (#99): Resource waits

Identifies requests waiting for warehouse resources. *(p. 12)*

```sql
SELECT * FROM sys.dm_pdw_resource_waits
```

#### syn-100 (#100): Concurrency pressure

Counts requests by their current lifecycle state. *(p. 12)*

```sql
SELECT status,COUNT(*) FROM sys.dm_pdw_exec_requests GROUP BY status
```

### Interview Drills

- **`syn-10-q1` (p. 12):** Should you raise memory for all users?
  - **Answer:** More memory per request can lower concurrency. Reserve capacity for important workloads and measure queue time.
- **`syn-10-q2` (p. 12):** How do you isolate competing workloads?
  - **Answer:** Classify ingestion and BI separately. Test minimum allocations alongside concurrent query demand.

### Advanced Case: Queue starvation

- **Symptom:** Loads meet their duration target but user reports wait indefinitely.
- **Diagnostic Check:** Separate submit-to-start from start-to-finish time by workload group.
- **Decision & Trade-off:** Cap expensive background requests and reserve a measured interactive share. Avoid guarantees that strand idle capacity.
- **Acceptance Test:** Simultaneous workloads meet queue and execution budgets.

## syn-11 — Incident diagnosis

Projects: [`project-07`](../projects-and-labs.md#project-07)

### Concepts

#### syn-101 (#101): Active requests

Locates currently executing requests. *(p. 13)*

```sql
SELECT * FROM sys.dm_pdw_exec_requests WHERE status='Running'
```

#### syn-102 (#102): Session ownership

Maps a request to its connection and login. *(p. 13)*

```sql
SELECT * FROM sys.dm_pdw_exec_sessions
```

#### syn-103 (#103): Wait detail

Reports pending waits and related objects. *(p. 13)*

```sql
SELECT * FROM sys.dm_pdw_waits
```

#### syn-104 (#104): Error history

Surfaces distributed error records for correlation. *(p. 13)*

```sql
SELECT * FROM sys.dm_pdw_errors
```

#### syn-105 (#105): Slowest step

Ranks operations by observed duration. *(p. 13)*

```sql
SELECT TOP 5 operation_type, total_elapsed_time FROM sys.dm_pdw_request_steps ORDER BY 2 DESC
```

#### syn-106 (#106): Shuffle step

Moves rows to different owners for a join or grouping. *(p. 13)*

```sql
WHERE operation_type='ShuffleMoveOperation'
```

#### syn-107 (#107): Broadcast step

Copies an intermediate dataset across compute nodes. *(p. 13)*

```sql
WHERE operation_type='BroadcastMoveOperation'
```

#### syn-108 (#108): Transfer imbalance

Compares transferred rows across workers. *(p. 13)*

```sql
SELECT distribution_id,rows_processed FROM sys.dm_pdw_dms_workers WHERE request_id='QID1'
```

#### syn-109 (#109): Local plan

Displays a running SQL plan by distribution and SPID. *(p. 13)*

```sql
DBCC PDW_SHOWEXECUTIONPLAN(1,55)
```

#### syn-110 (#110): Label search

Finds historical requests belonging to one workflow. *(p. 13)*

```sql
SELECT * FROM sys.dm_pdw_exec_requests WHERE [label]='count_pay'
```

### Interview Drills

- **`syn-11-q1` (p. 13):** What if a query waits before any steps start?
  - **Answer:** Inspect resource waits, submitted time and active workload groups before rewriting the SQL.
- **`syn-11-q2` (p. 13):** What if one distribution is slow?
  - **Answer:** Compare local row counts and bytes before investigating the underlying worker.

### Advanced Case: Straggler isolation

- **Symptom:** One node delays an otherwise balanced query.
- **Diagnostic Check:** Compare DMS rows, worker time and the same distribution across unrelated requests.
- **Decision & Trade-off:** Treat uneven rows as routing evidence and equal rows with persistent unequal times as a resource investigation.
- **Acceptance Test:** The next controlled replay no longer shows an unexplained slow distribution.

## syn-12 — Serverless file access

### Concepts

#### syn-111 (#111): Ad hoc scan

OPENROWSET projects lake files without loading them. *(p. 14)*

```sql
SELECT TOP 5 * FROM OPENROWSET(BULK 'pay/*.parquet',DATA_SOURCE='lake',FORMAT='PARQUET') p
```

#### syn-112 (#112): Relative path

Resolves a pattern beneath a storage root. *(p. 14)*

```sql
BULK 'year=2025/*.parquet'
```

#### syn-113 (#113): Named source

Provides a reusable external location. *(p. 14)*

```sql
DATA_SOURCE='lake'
```

#### syn-114 (#114): Parquet format

Reads embedded column metadata from Parquet. *(p. 14)*

```sql
FORMAT='PARQUET'
```

#### syn-115 (#115): CSV parser

Selects the optimized delimited text parser. *(p. 14)*

```sql
FORMAT='CSV',PARSER_VERSION='2.0'
```

#### syn-116 (#116): Header binding

Reads first-line names where supported. *(p. 14)*

```sql
HEADER_ROW=TRUE
```

#### syn-117 (#117): Explicit schema

Specifies output names and limits string widths. *(p. 14)*

```sql
WITH(id bigint,code varchar(30)) AS p
```

#### syn-118 (#118): Ordinal binding

Maps CSV fields by one-based position. *(p. 14)*

```sql
WITH(id bigint 1,amt decimal(18,2) 3) AS p
```

#### syn-119 (#119): Source filename

Exposes the object name for each row. *(p. 14)*

```sql
SELECT p.filename() FROM OPENROWSET(BULK 'pay/*.parquet',DATA_SOURCE='lake', FORMAT='PARQUET') p
```

#### syn-120 (#120): Folder wildcard

Retrieves the first wildcard component of a matched path. *(p. 14)*

```sql
p.filepath(1)
```

### Interview Drills

- **`syn-12-q1` (p. 14):** A CSV parses shifted columns. What do you verify?
  - **Answer:** Check delimiters, quoting, header handling, field order and embedded newlines against raw records.
- **`syn-12-q2` (p. 14):** Which schema detail matters for CSV?
  - **Answer:** Check whether mapping uses position or header names. A reordered column can parse successfully but incorrectly.

### Advanced Case: CSV header drift

- **Symptom:** Two source fields exchange positions without a parsing error.
- **Diagnostic Check:** Replay a file with reordered fields and verify known sentinel values.
- **Decision & Trade-off:** Use explicit header mappings where supported or validate the incoming header before ordinal binding.
- **Acceptance Test:** Reordered files parse correctly or are rejected before publishing.

## syn-13 — Serverless scan economics

Projects: [`project-03`](../projects-and-labs.md#project-03)

### Concepts

#### syn-121 (#121): Folder pruning

Restricts wildcard directories to requested dates. *(p. 15)*

```sql
WHERE p.filepath(1)='2025'
```

#### syn-122 (#122): Column selection

Avoids unnecessary Parquet column reads. *(p. 15)*

```sql
SELECT p.id,p.amt
```

#### syn-123 (#123): UTF-8 collation

Binary UTF-8 comparison can support Parquet string pushdown. *(p. 15)*

```sql
code varchar(32) COLLATE Latin1_General_100_BIN2_UTF8
```

#### syn-124 (#124): Selective predicate

Lets file and rowgroup statistics exclude ranges. *(p. 15)*

```sql
WHERE amt>10000
```

#### syn-125 (#125): Small-file count

Groups matched records by source object. *(p. 15)*

```sql
SELECT p.filename(),COUNT_BIG(*) FROM OPENROWSET(BULK 'pay/*.parquet', DATA_SOURCE='lake',FORMAT='PARQUET') p GROUP BY p.filename()
```

#### syn-126 (#126): Processed data

Tracks serverless scan consumption over accounting periods. *(p. 15)*

```sql
SELECT * FROM sys.dm_external_data_processed
```

#### syn-127 (#127): Cost policy

Configures a daily processed-data limit in TB for the endpoint. *(p. 15)*

```sql
EXEC sp_set_data_processed_limit @type=N'daily',@limit_tb=1
```

#### syn-128 (#128): Typed extraction

Converts malformed numeric input to null for review. *(p. 15)*

```sql
TRY_CONVERT(decimal(18,2),raw_amt)
```

#### syn-129 (#129): Reusable projection

A view centralizes selection but does not materialize data. *(p. 15)*

```sql
CREATE VIEW report AS SELECT id,amt FROM ext_pay
```

#### syn-130 (#130): Scan estimate

Converts processed TB into an estimated charge at a supplied rate. *(p. 15)*

```sql
SELECT @tb*@rate
```

### Interview Drills

- **`syn-13-q1` (p. 15):** Why does TOP 10 sometimes remain expensive?
  - **Answer:** The engine may enumerate many files and parse large inputs. Filter paths and project narrow columns.
- **`syn-13-q2` (p. 15):** Will a view cache frequently read files?
  - **Answer:** A normal view stores a definition. Persist a reusable subset with CETAS when justified.

### Advanced Case: Scan cost runaway

- **Symptom:** A daily view repeatedly scans years of data.
- **Diagnostic Check:** Compare processed bytes for full paths versus a restricted date wildcard.
- **Decision & Trade-off:** Land frequent aggregates in dated Parquet and expose selective paths. Include refresh costs in the decision.
- **Acceptance Test:** Sum refresh and interactive scan charges for a complete reporting cycle.

## syn-14 — External tables and exports

### Concepts

#### syn-131 (#131): Storage credential

Uses workspace identity to authorize lake access. *(p. 16)*

```sql
CREATE DATABASE SCOPED CREDENTIAL lakecred WITH IDENTITY='Managed Identity'
```

#### syn-132 (#132): External source

Names a storage endpoint with a scoped identity. *(p. 16)*

```sql
CREATE EXTERNAL DATA SOURCE lake WITH(LOCATION='https://store.dfs.core.windows.net/raw',CREDENTIAL=lakecred)
```

#### syn-133 (#133): File format

Names a reusable serialization definition. *(p. 16)*

```sql
CREATE EXTERNAL FILE FORMAT pq WITH(FORMAT_TYPE=PARQUET)
```

#### syn-134 (#134): External table

Binds a relational schema to files stored outside SQL. *(p. 16)*

```sql
CREATE EXTERNAL TABLE ext_pay(id bigint, amt decimal(18,2)) WITH(LOCATION='pay/', DATA_SOURCE=lake,FILE_FORMAT=pq)
```

#### syn-135 (#135): CETAS

Persists query results as files and registers external metadata. *(p. 16)*

```sql
CREATE EXTERNAL TABLE out1 WITH(LOCATION='run1/',DATA_SOURCE=lake,FILE_FORMAT=pq) AS SELECT * FROM ext_pay
```

#### syn-136 (#136): External metadata

Lists registered locations for external objects. *(p. 16)*

```sql
SELECT name,location FROM sys.external_tables
```

#### syn-137 (#137): Source inventory

Resolves a registered root for troubleshooting. *(p. 16)*

```sql
SELECT name,location FROM sys.external_data_sources
```

#### syn-138 (#138): Format inspection

Checks the declared formats used by readers. *(p. 16)*

```sql
SELECT * FROM sys.external_file_formats
```

#### syn-139 (#139): Export validation

Compares output totals before publishing. *(p. 16)*

```sql
SELECT COUNT_BIG(*),SUM(amt) FROM out1
```

#### syn-140 (#140): Consumer pointer

Redirects future reads to a validated export. *(p. 16)*

```sql
ALTER VIEW report AS SELECT * FROM out1
```

### Interview Drills

- **`syn-14-q1` (p. 16):** Why did a repeated export fail?
  - **Answer:** CETAS requires a suitable new output location. Use unique run paths and publish only after validation.
- **`syn-14-q2` (p. 16):** Can you overwrite a previous CETAS directory?
  - **Answer:** Use a fresh path. Changing external metadata does not automatically remove the prior files.

### Advanced Case: CETAS publication failure

- **Symptom:** Export files appear but the final view never switches.
- **Diagnostic Check:** Compare the staged output with a committed manifest and the currently published location.
- **Decision & Trade-off:** Use run-specific locations. Only advance the view after row and schema validation. Expire orphan directories separately.
- **Acceptance Test:** An interrupted export leaves the previous view readable and a retry publishes once.

## syn-15 — Semi-structured lake data

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### syn-141 (#141): JSON validation

Recognizes valid JSON documents before parsing. *(p. 17)*

```sql
ISJSON(payload)
```

#### syn-142 (#142): Scalar extraction

Reads a single property as text. *(p. 17)*

```sql
JSON_VALUE(payload,'$.id')
```

#### syn-143 (#143): Object extraction

Preserves a nested object or array as JSON. *(p. 17)*

```sql
JSON_QUERY(payload,'$.items')
```

#### syn-144 (#144): Array expansion

Projects one element per result row. *(p. 17)*

```sql
CROSS APPLY OPENJSON(payload,'$.items') j
```

#### syn-145 (#145): Typed JSON

Maps properties into a declared schema. *(p. 17)*

```sql
OPENJSON(payload) WITH(id bigint '$.id')
```

#### syn-146 (#146): Optional expansion

Retains parents with no matching children. *(p. 17)*

```sql
OUTER APPLY OPENJSON(payload,'$.items') j
```

#### syn-147 (#147): Nested fragments

Marks a field for further JSON parsing. *(p. 17)*

```sql
WITH(items nvarchar(max) AS JSON)
```

#### syn-148 (#148): Delta root

Reads supported Delta snapshots from the table root. *(p. 17)*

```sql
OPENROWSET(BULK 'sales/',DATA_SOURCE='lake',FORMAT='DELTA') d
```

#### syn-149 (#149): Schema discovery

Examines inferred output types before publishing a view. *(p. 17)*

```sql
EXEC sp_describe_first_result_set N'SELECT * FROM ext_pay'
```

#### syn-150 (#150): Compatibility test

Compares visible row counts after a producer protocol change. *(p. 17)*

```sql
SELECT COUNT_BIG(*) FROM ext_pay
```

### Interview Drills

- **`syn-15-q1` (p. 17):** Why did the nested query lose customers?
  - **Answer:** CROSS APPLY removes empty arrays. OUTER APPLY preserves a missing child as a null row.
- **`syn-15-q2` (p. 17):** Can every Delta writer feed serverless SQL?
  - **Answer:** Check protocol compatibility and table features. Validate counts against the producing engine.

### Advanced Case: Unsupported reader features

- **Symptom:** An upgraded writer creates a table that one consumer misreads.
- **Diagnostic Check:** Compare protocol metadata, reader compatibility and identical predicate results across engines.
- **Decision & Trade-off:** Publish an explicitly compatible snapshot if required features exceed reader support. Preserve delete semantics.
- **Acceptance Test:** Test inserts, updates, deletes and schema evolution on the same revision.

## syn-16 — Synapse Spark notebooks

### Concepts

#### syn-151 (#151): Spark session

Entry point for distributed notebook operations. *(p. 18)*

```python
spark.version
```

#### syn-152 (#152): Lake read

Creates a DataFrame from a storage URI. *(p. 18)*

```python
df=spark.read.parquet(path)
```

#### syn-153 (#153): Session registration

Names a DataFrame for the current Spark session. *(p. 18)*

```python
df.createOrReplaceTempView("pay")
```

#### syn-154 (#154): SQL cell bridge

Runs Spark SQL through the session API. *(p. 18)*

```python
spark.sql("SELECT count(*) FROM pay")
```

#### syn-155 (#155): Folder listing

Enumerates input objects through notebook utilities. *(p. 18)*

```python
mssparkutils.fs.ls(path)
```

#### syn-156 (#156): Notebook composition

Runs another notebook with arguments and timeout. *(p. 18)*

```python
mssparkutils.notebook.run("clean",300, {"day":day})
```

#### syn-157 (#157): Pipeline return

Returns a small value to the caller. *(p. 18)*

```python
mssparkutils.notebook.exit("ready")
```

#### syn-158 (#158): Distributed reduction

Summarizes data before moving it to a warehouse. *(p. 18)*

```python
df.groupBy("acct").sum("amt")
```

#### syn-159 (#159): Lake publication

Creates Parquet files for downstream readers. *(p. 18)*

```python
df.write.mode("error").parquet(out)
```

#### syn-160 (#160): Catalog publication

Registers a persisted Spark table for compatible metadata sharing. *(p. 18)*

```python
df.write.format("parquet").saveAsTable("lab.pay")
```

### Interview Drills

- **`syn-16-q1` (p. 18):** Why does a notebook table fail in serverless SQL?
  - **Answer:** Session views are temporary. Verify shared metadata support, synchronization delay, storage permissions and compatible types.
- **`syn-16-q2` (p. 18):** What should a notebook return to a pipeline?
  - **Answer:** Return the output URI, commit and counts. Keep the full result in a table or lake folder.

### Advanced Case: Notebook session loss

- **Symptom:** An orchestrated notebook cannot resolve a table created interactively.
- **Diagnostic Check:** Check whether the upstream object is a temporary view or a registered durable dataset.
- **Decision & Trade-off:** Persist a versioned result and pass a URI rather than depending on the previous session.
- **Acceptance Test:** A fresh session resolves the output using only published parameters.

## syn-17 — Integration pipelines

### Concepts

#### syn-161 (#161): Run identity

Correlates pipeline activities and audit rows. *(p. 19)*

```text
@pipeline().RunId
```

#### syn-162 (#162): Window input

Supplies a logical lower bound to an incremental run. *(p. 19)*

```text
@pipeline().parameters.start
```

#### syn-163 (#163): Lookup result

Extracts a scalar upper bound from a control query. *(p. 19)*

```text
@activity('High').output.firstRow.max_id
```

#### syn-164 (#164): File gate

Checks whether an expected batch exists. *(p. 19)*

```text
@activity('Meta').output.exists
```

#### syn-165 (#165): Batch enumeration

Returns files for downstream iteration. *(p. 19)*

```text
@activity('Meta').output.childItems
```

#### syn-166 (#166): Fan-out

References the current loop object. *(p. 19)*

```text
@item().name
```

#### syn-167 (#167): Rows read

Reports records consumed by a supported source. *(p. 19)*

```text
@activity('Copy').output.rowsRead
```

#### syn-168 (#168): Rows copied

Reports records written by the copy activity. *(p. 19)*

```text
@activity('Copy').output.rowsCopied
```

#### syn-169 (#169): Notebook result

Consumes an exit value from a Synapse notebook activity. *(p. 19)*

```text
@activity('Clean').output.status.Output.result.exitValue
```

#### syn-170 (#170): Replay path

Keeps outputs separate by logical batch. *(p. 19)*

```text
@concat('curated/',pipeline().parameters.batch)
```

### Interview Drills

- **`syn-17-q1` (p. 19):** A pipeline succeeds but the destination is empty. Why?
  - **Answer:** Inspect source bounds, rows read, rejected records and sink commits before advancing the watermark.
- **`syn-17-q2` (p. 19):** How should a delayed run select data?
  - **Answer:** Use its supplied logical window rather than current wall time.

### Advanced Case: Concurrent checkpoint writers

- **Symptom:** A slower pipeline finishes last and moves progress backward.
- **Diagnostic Check:** Compare each run's starting state, captured ceiling and final update count.
- **Decision & Trade-off:** Commit the new bound with a compare-and-set guard and re-evaluate conflicts instead of forcing a later write.
- **Acceptance Test:** Reverse the completion order and verify the checkpoint never regresses.

## syn-18 — Identity and network

### Concepts

#### syn-171 (#171): Workspace role

Grants Synapse workspace capabilities independent of SQL grants. *(p. 20)*

```bash
az synapse role assignment list --workspace-name lab
```

#### syn-172 (#172): External user

Maps an Entra identity into a database. *(p. 20)*

```sql
CREATE USER [etl-app] FROM EXTERNAL PROVIDER
```

#### syn-173 (#173): Database role

Bundles permissions by job responsibility. *(p. 20)*

```sql
CREATE ROLE reader_lab
```

#### syn-174 (#174): Role membership

Assigns an existing principal to a database role. *(p. 20)*

```sql
EXEC sp_addrolemember 'reader_lab','etl-app'
```

#### syn-175 (#175): Schema read

Allows selection on objects inside one schema. *(p. 20)*

```sql
GRANT SELECT ON SCHEMA::stage TO reader_lab
```

#### syn-176 (#176): Permission review

Inspects grants and denials visible to the caller. *(p. 20)*

```sql
SELECT * FROM sys.database_permissions
```

#### syn-177 (#177): Credential inventory

Identifies the identities attached to database credentials. *(p. 20)*

```sql
SELECT name,credential_identity FROM sys.database_scoped_credentials
```

#### syn-178 (#178): DNS validation

Checks hostname resolution from the actual client network. *(p. 20)*

```bash
nslookup lab.sql.azuresynapse.net
```

#### syn-179 (#179): Storage ACL

Shows directory access entries for the path. *(p. 20)*

```bash
az storage fs access show --file-system raw --path pay --account-name store --auth-mode login
```

#### syn-180 (#180): Secret lookup

Retrieves a linked vault value without embedding it. *(p. 20)*

```python
key=mssparkutils.credentials.getSecret("vault","key","vaultLink")
```

### Interview Drills

- **`syn-18-q1` (p. 20):** A query works for an admin but fails in a scheduled run. Why?
  - **Answer:** Compare effective identities, SQL permissions, storage roles, path traversal and private connectivity.
- **`syn-18-q2` (p. 20):** Why does a private DNS check matter?
  - **Answer:** A public address can indicate the wrong DNS zone even when the endpoint resource exists.

### Advanced Case: Storage authorization chain

- **Symptom:** SQL metadata is visible but file reads fail.
- **Diagnostic Check:** Identify the effective storage caller and verify endpoint resolution, directory traversal and file access.
- **Decision & Trade-off:** Grant only the required access at the correct identity and scope. Keep SQL object permissions separate.
- **Acceptance Test:** The scheduled identity reads approved paths and cannot read a sibling container.

## syn-19 — Cost and capacity

Projects: [`project-03`](../projects-and-labs.md#project-03)

### Concepts

#### syn-181 (#181): Pool status

Checks readiness before a scheduled load. *(p. 21)*

```bash
az synapse sql pool show -g rg --workspace-name lab -n dw --query status
```

#### syn-182 (#182): Service level

Reports the provisioned performance tier. *(p. 21)*

```bash
az synapse sql pool show -g rg --workspace-name lab -n dw --query sku.name
```

#### syn-183 (#183): Scaling operation

Changes dedicated compute capacity during a planned window. *(p. 21)*

```bash
az synapse sql pool update -g rg --workspace-name lab -n dw --performance-level DW200c
```

#### syn-184 (#184): Pause

Suspends dedicated compute after draining work. *(p. 21)*

```bash
az synapse sql pool pause -g rg --workspace-name lab -n dw
```

#### syn-185 (#185): Resume

Reactivates provisioned compute before use. *(p. 21)*

```bash
az synapse sql pool resume -g rg --workspace-name lab -n dw
```

#### syn-186 (#186): Compute budget

Estimates provisioned cost from hours and rate. *(p. 21)*

```sql
SELECT @hours*@hourly_rate
```

#### syn-187 (#187): Break-even point

Estimates scan volume matching a fixed compute budget. *(p. 21)*

```sql
SELECT @cost/NULLIF(@per_tb,0)
```

#### syn-188 (#188): Throughput

Normalizes completed volume by active seconds. *(p. 21)*

```sql
SELECT @gb*1.0/NULLIF(@seconds,0)
```

#### syn-189 (#189): Idle fraction

Measures unused provisioned time across a window. *(p. 21)*

```sql
SELECT 1.0-@busy*1.0/NULLIF(@uptime,0)
```

#### syn-190 (#190): Price per batch

Relates combined storage and compute charges to successful loads. *(p. 21)*

```sql
SELECT (@compute+@storage)/NULLIF(@runs, 0)
```

### Interview Drills

- **`syn-19-q1` (p. 21):** Does pausing a dedicated pool stop all billing?
  - **Answer:** Compute pauses, but durable storage and other workspace services still have independent charges.
- **`syn-19-q2` (p. 21):** How should you benchmark a larger pool?
  - **Answer:** Record queue time, run time and price for the same inputs and concurrency.

### Advanced Case: Capacity break-even

- **Symptom:** A reserved pool sits idle between short reports.
- **Diagnostic Check:** Model monthly active compute hours, storage and repeated serverless scan volume.
- **Decision & Trade-off:** Compare total charges and startup latency for the same user demand. Include pause and resume coordination.
- **Acceptance Test:** Validate estimates against a representative billing period and concurrency test.

## syn-20 — Recovery and reconciliation

Projects: [`project-01`](../projects-and-labs.md#project-01), [`project-08`](../projects-and-labs.md#project-08) · Verified Labs: [`lab-06`](../projects-and-labs.md#lab-06)

### Concepts

#### syn-191 (#191): Restore inventory

Lists available dedicated pool recovery points. *(p. 22)*

```bash
az synapse sql pool list-restore-points -g rg --workspace-name lab -n dw
```

#### syn-192 (#192): Batch control

Keeps a high-water mark per committed source. *(p. 22)*

```sql
SELECT source,MAX(high_id) FROM audit WHERE state='OK' GROUP BY source
```

#### syn-193 (#193): Missing records

Identifies keys absent after recovery. *(p. 22)*

```sql
SELECT id FROM expected EXCEPT SELECT id FROM restored
```

#### syn-194 (#194): Extra records

Detects unexpected keys in the recovered copy. *(p. 22)*

```sql
SELECT id FROM restored EXCEPT SELECT id FROM expected
```

#### syn-195 (#195): Multiplicity

Catches duplicates hidden by set comparisons. *(p. 22)*

```sql
SELECT id,COUNT(*) FROM restored GROUP BY id HAVING COUNT(*)>1
```

#### syn-196 (#196): Control amount

Compares financial totals by currency. *(p. 22)*

```sql
SELECT currency,SUM(amt) FROM restored GROUP BY currency
```

#### syn-197 (#197): Freshness lag

Measures time since the last observed event. *(p. 22)*

```sql
SELECT DATEDIFF(minute,MAX(ts), GETUTCDATE()) FROM restored
```

#### syn-198 (#198): Loss interval

Measures the unprotected window before failure. *(p. 22)*

```sql
SELECT DATEDIFF(second,@point,@failure)
```

#### syn-199 (#199): Recovery duration

Measures time until verified service availability. *(p. 22)*

```sql
SELECT DATEDIFF(second,@failure,@ready)
```

#### syn-200 (#200): Cutover gate

A simple check requires both completeness and balance parity. *(p. 22)*

```sql
SELECT CASE WHEN @missing=0 AND @delta=0 THEN 'review' ELSE 'hold' END
```

### Interview Drills

- **`syn-20-q1` (p. 22):** How do you prove a restored warehouse is ready?
  - **Answer:** Validate keys, balances, access, dependencies, recovery point and client connectivity before reopening writes.
- **`syn-20-q2` (p. 22):** Is matching a total enough?
  - **Answer:** Different missing and duplicated rows can cancel out. Check keys, multiplicities and totals per currency.

### Advanced Case: Disaster recovery dependencies

- **Symptom:** A restored pool passes row checks but refresh jobs still fail.
- **Diagnostic Check:** Check linked services, target database names, grants and private connectivity using real service identities.
- **Decision & Trade-off:** Automate dependency remapping in a test recovery environment before client cutover.
- **Acceptance Test:** One complete ingest-to-report cycle passes at the requested recovery point.
