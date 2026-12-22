# SQL Server and Azure SQL

> Track ID: `sql` · Source reference: `SQL_Server_Azure_SQL_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`sql-01` Database architecture](#sql-01-database-architecture)
- [`sql-02` SQL Server internals](#sql-02-sql-server-internals)
- [`sql-03` Azure SQL architecture](#sql-03-azure-sql-architecture)
- [`sql-04` Data modelling](#sql-04-data-modelling)
- [`sql-05` Advanced SQL](#sql-05-advanced-sql)
- [`sql-06` Index design](#sql-06-index-design)
- [`sql-07` Execution plans](#sql-07-execution-plans)
- [`sql-08` Query optimization](#sql-08-query-optimization)
- [`sql-09` CPU and memory](#sql-09-cpu-and-memory)
- [`sql-10` Transactions and concurrency](#sql-10-transactions-and-concurrency)
- [`sql-11` Storage and logging](#sql-11-storage-and-logging)
- [`sql-12` High-volume processing](#sql-12-high-volume-processing)
- [`sql-13` Partitioning and scale](#sql-13-partitioning-and-scale)
- [`sql-14` Application integration](#sql-14-application-integration)
- [`sql-15` Production diagnostics](#sql-15-production-diagnostics)
- [`sql-16` Availability and recovery](#sql-16-availability-and-recovery)
- [`sql-17` Security and governance](#sql-17-security-and-governance)
- [`sql-18` Data integration](#sql-18-data-integration)
- [`sql-19` Distributed systems](#sql-19-distributed-systems)
- [`sql-20` Architecture interviews](#sql-20-architecture-interviews)

## sql-01 — Database architecture

### Concepts

#### sql-001 (#1): OLTP, OLAP and HTAP

OLTP records individual changes. OLAP summarizes many rows. HTAP supports both on the same data, often through a second storage structure. *(p. 3)*

```sql
SELECT Amount FROM Pay WHERE Id=2;
SELECT AccountId,SUM(Amount)
FROM Pay GROUP BY AccountId;
```

**Interpretation:** The first query needs a fast lookup. The second benefits from reading just two compressed columns.

#### sql-002 (#2): Rows vs columns

A rowstore keeps fields of one record together. A columnstore compresses values by column within groups of rows. *(p. 3)*

```sql
CREATE NONCLUSTERED COLUMNSTORE INDEX
  cs_pay ON Pay(AccountId,Amount);
```

**Interpretation:** Compare aggregate CPU and insert cost with and without the extra index. Small tables rarely show the benefit.

#### sql-003 (#3): Relational vs NoSQL

A relational model enforces relationships between tables. A document store can embed related data to serve a whole request in one read. *(p. 3)*

```sql
SELECT a.Id,p.Amount
FROM Account a JOIN Pay p
  ON p.AccountId=a.Id;
```

**Interpretation:** Embedding the account name on every payment speeds some reads but complicates name changes.

#### sql-004 (#4): Key-value vs document stores

A key-value lookup retrieves a value by exact key. Document databases can also index and filter nested attributes. *(p. 3)*

```text
GET account:7
db.accounts.find({"address.city":"Pune"})
```

**Interpretation:** The city query needs a suitable secondary index at scale. A key alone cannot answer it efficiently.

#### sql-005 (#5): Graph relationships

Graphs represent entities as nodes and relationships as edges. A traversal follows edges to discover connections. *(p. 3)*

```sql
SELECT a.Id,b.Id
FROM Person a, Knows, Person b
WHERE MATCH(a-(Knows)->b);
```

**Interpretation:** SQL Graph requires node and edge tables. This returns one-hop connections, not all reachable people.

#### sql-006 (#6): Time-series storage

Time-series workloads append timestamped measurements and read bounded intervals. Rollups preserve trends after raw samples expire. *(p. 4)*

```sql
SELECT DATETRUNC(hour,Ts),AVG(Value)
FROM Reading WHERE Ts>=@start
GROUP BY DATETRUNC(hour,Ts);
```

**Interpretation:** DATETRUNC needs a supporting engine such as SQL Server 2022. Store counts and sums for weighted rollups.

#### sql-007 (#7): Distributed SQL

A distributed relational engine places rows across nodes while exposing SQL. Transactions touching multiple nodes require coordination. *(p. 4)*

```sql
BEGIN TRANSACTION;
UPDATE Wallet SET Bal=Bal-5 WHERE Id=1;
UPDATE Wallet SET Bal=Bal+5 WHERE Id=9;
COMMIT;
```

**Interpretation:** If the wallets live on different shards, verify that the engine guarantees atomic cross-shard commits.

#### sql-008 (#8): SMP vs MPP

SMP workers share memory on one host. MPP divides work across nodes and may transfer rows between them to join or aggregate. *(p. 4)*

```sql
CREATE TABLE SalesDist
WITH (DISTRIBUTION=HASH(AccountId))
AS SELECT * FROM SalesStage;
```

**Interpretation:** Matching distribution keys can keep joins local. A few dominant accounts can overload one distribution.

#### sql-009 (#9): Shared storage vs shared nothing

Shared-storage nodes can access common durable data. In a shared-nothing cluster, each worker owns a slice and routes remote requests. *(p. 4)*

```text
if shared_storage:
    page = store.read(page_id)
else:
    page = owner(page_id).read(page_id)
```

**Interpretation:** Ask what happens when the owner fails. Independent copies or another recovery mechanism must exist.

#### sql-010 (#10): Database, warehouse and lakehouse

Operational databases handle transactions. Warehouses organize data for analytics. Lakehouses add table semantics to files in object storage. *(p. 4)*

```sql
CREATE TABLE daily USING DELTA AS
SELECT CAST(Ts AS DATE) AS d,
       SUM(Amount) AS total
FROM Pay GROUP BY CAST(Ts AS DATE);
```

**Interpretation:** Publish daily aggregates for reporting while keeping the payment service responsible for approvals.

### Interview Drills

- **`sql-01-q1` (p. 3):** A dashboard slows down card approvals. What do you isolate first?
  - **Answer:** Measure the approval latency with reporting paused. If large scans compete for CPU, test a separate reporting copy and specify its permitted lag.
- **`sql-01-q2` (p. 4):** A distributed join transfers nearly the whole table. How can you reduce the transfer?
  - **Answer:** Preaggregate by the join key and examine distribution skew. Co-locate large tables on a common key only if it distributes work evenly.

### Advanced Case: Read model isolation

- **Symptom:** Checkout p99 rises only during financial close.
- **Diagnostic Check:** Compare CPU and reads during matched hours with the report redirected to a snapshot.
- **Decision & Trade-off:** Move reporting to a versioned read model if a delayed view is acceptable. Keep balance authorization on the writer.
- **Acceptance Test:** Compare p99 under replay and reconcile totals at the same source version.

## sql-02 — SQL Server internals

### Concepts

#### sql-011 (#11): Engine architecture

The relational engine chooses and runs operators. The storage engine retrieves pages and maintains transactions. SQLOS supplies scheduling and memory services. *(p. 5)*

```sql
SET STATISTICS IO ON;
SELECT Amount FROM Pay WHERE Id=1;
SET STATISTICS IO OFF;
```

**Interpretation:** Read the plan for the access operator and Messages for logical page reads. A cached read still counts.

#### sql-012 (#12): Query lifecycle

Parsing checks syntax, binding resolves names and types, normalization simplifies expressions, and optimization selects a plan for execution. *(p. 5)*

```sql
SET SHOWPLAN_XML ON;
GO
SELECT Id FROM Pay WHERE Id=1+1;
GO
SET SHOWPLAN_XML OFF;
```

**Interpretation:** In SSMS, inspect the estimated plan for a folded constant. SHOWPLAN compiles without executing the query.

#### sql-013 (#13): SQLOS scheduling

A task runs on a worker assigned to a scheduler. Workers yield cooperatively so other runnable tasks can use CPU. *(p. 5)*

```sql
SELECT scheduler_id,runnable_tasks_count
FROM sys.dm_os_schedulers
WHERE status='VISIBLE ONLINE';
```

**Interpretation:** A sustained runnable queue across samples supports a CPU pressure hypothesis. A single spike proves little.

#### sql-014 (#14): Pages and extents

SQL Server stores ordinary data in 8 KiB pages. Eight adjacent pages form a 64 KiB extent. Headers and row offsets consume part of each page. *(p. 5)*

```sql
SELECT SUM(used_page_count)*8 AS KiB
FROM sys.dm_db_partition_stats
WHERE object_id=OBJECT_ID('Pay');
```

**Interpretation:** This includes used index pages. Filter index_id to 0 or 1 to isolate the base table.

#### sql-015 (#15): PFS, GAM and SGAM

PFS tracks page allocation and free space. GAM tracks free extents. SGAM identifies mixed extents with space for more pages. *(p. 5)*

```sql
SELECT page_id,page_type_desc
FROM sys.dm_db_page_info(
  DB_ID(),1,1,'DETAILED');
```

**Interpretation:** On SQL Server 2019+ inspect pages 1, 2 and 3 in file 1. Confirm page type before attributing latch waits.

#### sql-016 (#16): IAM and allocation units

Index Allocation Map pages identify extents used by an allocation unit. In-row, overflow and large-object storage can occupy separate units. *(p. 6)*

```sql
SELECT a.type_desc,a.used_pages
FROM sys.partitions p
JOIN sys.allocation_units a
 ON a.container_id=CASE WHEN a.type=2
 THEN p.partition_id ELSE p.hobt_id END
WHERE p.object_id=OBJECT_ID('Pay');
```

**Interpretation:** This join targets rowstore tables. A large LOB allocation can explain unexpected storage growth.

#### sql-017 (#17): Buffer pool

The buffer pool caches database pages in memory. Modifying a cached page marks it dirty until a write persists the change. *(p. 6)*

```sql
SELECT is_modified,COUNT_BIG(*) AS pages
FROM sys.dm_os_buffer_descriptors
WHERE database_id=DB_ID()
GROUP BY is_modified;
```

**Interpretation:** A high dirty-page count after a load is expected. Compare it with write latency over time.

#### sql-018 (#18): Checkpoint vs lazy writer

Checkpoint writes dirty pages to limit recovery work. The lazy writer frees buffers under pressure and writes dirty eviction candidates when necessary. *(p. 6)*

```sql
SELECT counter_name,cntr_value
FROM sys.dm_os_performance_counters
WHERE counter_name IN
 ('Checkpoint pages/sec','Lazy writes/sec');
```

**Interpretation:** Calculate differences between samples over elapsed seconds. Raw DMV counters can be cumulative.

#### sql-019 (#19): Write-ahead logging

The engine hardens log records before writing the related dirty data pages. A fully durable commit waits for its log records to reach stable storage. *(p. 6)*

```sql
BEGIN TRAN;
UPDATE Account SET Bal=Bal+1 WHERE Id=7;
COMMIT;
```

**Interpretation:** A committed balance can survive a crash even if the modified data page has yet to reach disk.

#### sql-020 (#20): Crash recovery

Analysis identifies work to recover. Redo reapplies necessary logged changes. Undo removes incomplete transactions to restore consistency. *(p. 6)*

```sql
BEGIN TRAN;
UPDATE Account SET Bal=0 WHERE Id=7;
ROLLBACK;
SELECT Bal FROM Account WHERE Id=7;
```

**Interpretation:** Explicit rollback illustrates the undo outcome. It does not simulate a crash. ADR changes how undo is performed.

### Interview Drills

- **`sql-02-q1` (p. 5):** Why does the same query show logical reads on its second execution?
  - **Answer:** A cache hit avoids physical I/O but the engine still visits buffer pages. Compare logical and physical reads for both runs without clearing shared caches.
- **`sql-02-q2` (p. 6):** A crash occurs after commit but before checkpoint. Is a fully durable change lost?
  - **Answer:** The log has already been hardened. Recovery can redo any necessary changes to the data pages from the durable records.

### Advanced Case: Log hardening versus page writes

- **Symptom:** A write-heavy job slows despite a warm buffer pool.
- **Diagnostic Check:** Measure interval log stall per write and commits per second separately from data-file reads.
- **Decision & Trade-off:** Group independent inserts into bounded transactions. Larger transactions increase rollback time and lock duration.
- **Acceptance Test:** Interrupt one batch and verify the committed prefix and restart point.

## sql-03 — Azure SQL architecture

### Concepts

#### sql-021 (#21): On-premises, VM or PaaS

On-premises teams manage hardware and software. Azure VMs transfer hardware management to Azure. PaaS also manages the database engine lifecycle. *(p. 7)*

```sql
SELECT SERVERPROPERTY('Edition'),
 SERVERPROPERTY('EngineEdition');
```

**Interpretation:** The engine identifies its edition. Use hosting inventory to distinguish a VM from a physical server.

#### sql-022 (#22): SQL Database vs Managed Instance

Azure SQL Database centers management on databases. Managed Instance provides instance features such as SQL Agent and native cross-database queries. *(p. 7)*

```text
SELECT name,enabled
FROM msdb.dbo.sysjobs;
```

**Interpretation:** Inventory scheduled jobs before migration. A move to SQL Database may need a different scheduler.

#### sql-023 (#23): Logical server vs instance

An Azure SQL logical server groups databases for administration and connectivity. A traditional instance is a running engine with shared instance resources. *(p. 7)*

```sql
SELECT @@SERVERNAME AS server_name,
 DB_NAME() AS database_name;
```

**Interpretation:** Two databases sharing a logical server name need not share compute. Check pool membership separately.

#### sql-024 (#24): DTUs vs vCores

A DTU bundles compute and I/O capacity. A vCore purchase exposes compute sizing more directly and varies by hardware and tier. *(p. 7)*

```sql
SELECT edition,service_objective
FROM sys.database_service_objectives
WHERE database_id=DB_ID();
```

**Interpretation:** Benchmark the same workload under each target. A fixed DTU-to-core conversion ignores the resource mix.

#### sql-025 (#25): General Purpose vs Business Critical

General Purpose typically separates compute from remote storage. Business Critical uses local SSDs and database replicas for availability. *(p. 7)*

```sql
SELECT TOP (5) end_time,avg_data_io_percent
FROM sys.dm_db_resource_stats
ORDER BY end_time DESC;
```

**Interpretation:** High utilization is a clue. Compare actual read latency and tail response times before changing tiers.

#### sql-026 (#26): Hyperscale

Compute caches pages fetched from page servers. A log service distributes changes to storage and replicas, allowing compute and data capacity to grow separately. *(p. 8)*

```sql
SELECT DATABASEPROPERTYEX(
 DB_NAME(),'ServiceObjective');
```

**Interpretation:** Verify the service objective, then compare first-run and warm-cache latency after a compute change.

#### sql-027 (#27): Provisioned vs serverless

Provisioned compute reserves a chosen size. Serverless adjusts compute within bounds and eligible configurations can pause while idle. *(p. 8)*

```bash
az sql db show -g rg -s srv -n app \
  --query '[sku,autoPauseDelay,minCapacity]'
```

**Interpretation:** Measure the first request after inactivity. Auto-pause saves idle compute only when the workload permits it.

#### sql-028 (#28): Elastic pools

A pool shares a resource budget among databases. Per-database bounds can limit how much a busy tenant consumes. *(p. 8)*

```sql
SELECT elastic_pool_name
FROM sys.database_service_objectives
WHERE database_id=DB_ID();
```

**Interpretation:** Complementary peaks help pooling. Simultaneous month-end reports can saturate the entire pool.

#### sql-029 (#29): Resource limits

Azure SQL governs CPU, data reads, log writes, sessions and workers. A workload can reach one limit while other resources remain idle. *(p. 8)*

```sql
SELECT TOP (5) avg_cpu_percent,
 avg_data_io_percent,avg_log_write_percent,
 max_worker_percent,max_session_percent
FROM sys.dm_db_resource_stats
ORDER BY end_time DESC;
```

**Interpretation:** If log writes approach the limit while CPU stays low, examine write volume and transaction patterns.

#### sql-030 (#30): Gateway, proxy and redirect

Azure SQL connections begin at a gateway. Proxy keeps traffic there. Redirect moves subsequent traffic to the database node. *(p. 8)*

```bash
az sql server conn-policy show \
  -g rg -s srv
```

**Interpretation:** A successful DNS lookup does not establish route availability. Test from the application subnet under the selected policy.

### Interview Drills

- **`sql-03-q1` (p. 7):** A migration needs SQL Agent and cross-database queries. Where would you start?
  - **Answer:** Assess Managed Instance compatibility first. If required components depend on OS access, compare SQL Server on a VM and include the patching burden.
- **`sql-03-q2` (p. 8):** A nightly load stalls with CPU at 30% and log writes at 100%. What do you test?
  - **Answer:** Measure log bytes per imported row and redundant index maintenance. Test a lower write volume, then compare the log ceiling of a different service objective.

### Advanced Case: Elastic pool interference

- **Symptom:** One month-end tenant makes unrelated databases time out.
- **Diagnostic Check:** Align each database's resource chart with pool saturation and compare worker and log utilization.
- **Decision & Trade-off:** Cap or isolate the heavy tenant. Moving all databases to a higher tier increases baseline cost.
- **Acceptance Test:** Replay simultaneous peaks and check every tenant against its own latency budget.

## sql-04 — Data modelling

### Concepts

#### sql-031 (#31): Normalization through 5NF

1NF requires atomic values. 2NF removes partial key dependencies. 3NF addresses transitive dependencies. BCNF requires every determinant to be a superkey. *(p. 9)*

```sql
CREATE TABLE SupplierPart(
 SupplierId int, PartId int,
 PRIMARY KEY(SupplierId,PartId));
```

**Interpretation:** 4NF separates independent multivalued facts. 5NF removes redundancy from join dependencies when decomposition is lossless.

#### sql-032 (#32): Denormalization

Deliberately store a derived or duplicated value to avoid repeated joins or aggregates on a frequent read path. *(p. 9)*

```sql
SELECT AccountId,SUM(Amount) AS Total
INTO #Totals FROM Pay GROUP BY AccountId;
```

**Interpretation:** The snapshot becomes stale after a new payment. Define refresh timing and a reconciliation query.

#### sql-033 (#33): Natural, surrogate and composite keys

A natural key has business meaning. A surrogate is generated for identity. A composite key combines several columns. *(p. 9)*

```sql
CREATE TABLE Customer(
 Id bigint IDENTITY PRIMARY KEY,
 Tenant int NOT NULL,Code varchar(20) NOT NULL,
 UNIQUE(Tenant,Code));
```

**Interpretation:** The surrogate keeps joins narrow. The composite constraint stops duplicate customer codes within a tenant.

#### sql-034 (#34): Identity, sequence and GUID

IDENTITY generates values per table. A sequence can serve several tables. GUIDs support independent generation at a larger key width. *(p. 9)*

```sql
CREATE SEQUENCE TicketNo AS bigint
 START WITH 100 INCREMENT BY 1;
SELECT NEXT VALUE FOR TicketNo,NEWID();
```

**Interpretation:** Sequence and identity values can have gaps. Random clustered GUIDs can increase page splits.

#### sql-035 (#35): Data type selection

A type sets the value range, precision and storage cost. Exact decimals suit money. FLOAT approximates values. Character encoding affects size. *(p. 9)*

```sql
SELECT DATALENGTH(CAST(1 AS int)),
 DATALENGTH(CAST(1 AS bigint)),
 DATALENGTH('abc'),DATALENGTH(N'abc');
```

**Interpretation:** Expect 4, 8, 3 and 6 bytes. Size keys for realistic growth and preserve required Unicode characters.

#### sql-036 (#36): Star vs snowflake

A star joins facts directly to dimensions. A snowflake separates dimension hierarchies into additional tables to reduce duplication. *(p. 10)*

```sql
SELECT d.Region,SUM(f.Amount)
FROM FactSale f JOIN DimShop d
 ON d.ShopKey=f.ShopKey
GROUP BY d.Region;
```

**Interpretation:** A snowflake might replace Region with RegionKey and add a join to DimRegion.

#### sql-037 (#37): Fact grain

Grain states what one fact row represents. Transaction facts capture events, periodic snapshots record intervals and accumulating snapshots track milestones. *(p. 10)*

```sql
SELECT OrderId,LineNo,COUNT(*)
FROM FactLine GROUP BY OrderId,LineNo
HAVING COUNT(*)>1;
```

**Interpretation:** Any result violates one-row-per-line grain unless another dimension, such as a revision, belongs in the key.

#### sql-038 (#38): Slowly changing dimensions

Type 1 overwrites a value. Type 2 adds dated versions. Type 3 keeps a previous value in another column. Hybrid designs mix these by attribute. *(p. 10)*

```sql
SELECT f.Id,d.Region FROM Pay f
JOIN DimAccount d ON d.Id=f.AccountId
 AND f.Ts>=d.ValidFrom
 AND f.Ts<d.ValidTo;
```

**Interpretation:** Use non-overlapping half-open ranges and a non-null end sentinel here. Overlaps duplicate payments.

#### sql-039 (#39): Temporal and bitemporal data

System time records when the database held a version. Business time records when a fact applied. Bitemporal models preserve both. *(p. 10)*

```sql
SELECT Rate FROM Rates
FOR SYSTEM_TIME AS OF @known
WHERE ValidFrom<=@effective
 AND ValidTo>@effective;
```

**Interpretation:** On a system-versioned table, ask what rate was believed on Friday to apply on Monday.

#### sql-040 (#40): Tenant isolation

A shared schema separates customers by tenant key. Separate schemas isolate names. Separate databases provide independent restore boundaries. *(p. 10)*

```sql
CREATE TABLE Invoice(
 TenantId int, InvoiceId bigint,
 PRIMARY KEY(TenantId,InvoiceId));
```

**Interpretation:** Include the tenant in foreign keys and access policies. A composite primary key alone does not authorize reads.

### Interview Drills

- **`sql-04-q1` (p. 9):** Should an email address be the primary key of a large payment table?
  - **Answer:** Email changes and its width increases secondary index costs. Use a narrow stable customer ID and enforce email uniqueness in the appropriate business scope.
- **`sql-04-q2` (p. 10):** A dimension join doubles daily revenue. Where do you look?
  - **Answer:** Count matching dimension rows per fact ID. Two matching windows suggest an overlap. Zero matches point to missing historical coverage.

### Advanced Case: Bitemporal corrections

- **Symptom:** Friday's customer correction changes a report already issued on Wednesday.
- **Diagnostic Check:** Reconstruct the business date twice using different knowledge cutoffs. Check for overlapping windows.
- **Decision & Trade-off:** Preserve both when a value applied and when it became known. Publish a restatement separately.
- **Acceptance Test:** The original cutoff reproduces the issued figure and the new cutoff reflects the approved correction.

## sql-05 — Advanced SQL

Verified Labs: [`lab-01`](../projects-and-labs.md#lab-01)

### Concepts

#### sql-041 (#41): Window functions

Windows compute values over related rows without collapsing them. PARTITION BY restarts the calculation for each account. *(p. 11)*

```sql
SELECT Id,SUM(Amount) OVER(
 PARTITION BY AccountId ORDER BY Ts,Id
 ROWS UNBOUNDED PRECEDING) AS Running
FROM Pay ORDER BY AccountId,Ts,Id;
```

**Interpretation:** The unique Id breaks timestamp ties. For account 7 the sample gives 10, 30 and 25.

#### sql-042 (#42): ROWS vs RANGE

ROWS advances one ordered row at a time. RANGE through the current row includes every peer with the same ordering value. *(p. 11)*

```sql
SELECT Id,SUM(Amount) OVER(ORDER BY Ts
 RANGE UNBOUNDED PRECEDING) AS Total
FROM Pay WHERE AccountId=7 ORDER BY Id;
```

**Interpretation:** The two tied payments each show 30. Use ROWS and a unique ordering key for a deterministic running total.

#### sql-043 (#43): Gaps and islands

Consecutive dates share a constant key when their increasing row number is subtracted from each date. *(p. 11)*

```sql
WITH d AS (SELECT DISTINCT CAST(Ts AS date) x
 FROM Pay WHERE AccountId=7),
g AS (SELECT x,DATEADD(day,-ROW_NUMBER()
 OVER(ORDER BY x),x) k FROM d)
SELECT MIN(x),MAX(x) FROM g GROUP BY k;
```

**Interpretation:** Deduplicate dates first. Multiple purchases on one day would otherwise break the sequence.

#### sql-044 (#44): Recursive CTEs

An anchor selects starting rows. A recursive member repeatedly expands the previous level until it finds no more children. *(p. 11)*

```sql
WITH h AS (SELECT Id,0 AS lvl FROM Staff
 WHERE ManagerId IS NULL UNION ALL
 SELECT s.Id,h.lvl+1 FROM Staff s
 JOIN h ON s.ManagerId=h.Id)
SELECT * FROM h OPTION(MAXRECURSION 50);
```

**Interpretation:** The limit stops runaway traversal with an error. Track visited IDs for explicit cycle detection.

#### sql-045 (#45): CROSS APPLY vs OUTER APPLY

APPLY evaluates a correlated table expression per left row. OUTER preserves unmatched rows. CROSS drops them. *(p. 11)*

```sql
SELECT a.Id,p.Amount FROM Account a
OUTER APPLY (SELECT TOP (1) Amount
 FROM Pay WHERE AccountId=a.Id
 ORDER BY Ts DESC,Id DESC) p;
```

**Interpretation:** An account with no payments returns NULL. An index on AccountId, Ts and Id can avoid repeated sorts.

#### sql-046 (#46): Relational division

Find entities linked to every required item by rejecting any entity with a missing requirement. *(p. 12)*

```sql
SELECT a.Id FROM Account a WHERE NOT EXISTS
 (SELECT 1 FROM Required r WHERE NOT EXISTS
  (SELECT 1 FROM Bought b
   WHERE b.AccountId=a.Id
   AND b.Sku=r.Sku));
```

**Interpretation:** If Required is empty, every account qualifies. Decide whether that matches the business rule.

#### sql-047 (#47): Pivoting and subtotals

PIVOT turns categories into columns and UNPIVOT reverses the shape. GROUPING SETS selects totals. ROLLUP builds prefixes and CUBE builds combinations. *(p. 12)*

```sql
SELECT AccountId,SUM(Amount) AS Total,
 GROUPING(AccountId) AS IsTotal
FROM Pay GROUP BY GROUPING SETS
 ((AccountId),());
```

**Interpretation:** The grand total has IsTotal equal to 1. For dynamic pivots validate column names and quote them with QUOTENAME.

#### sql-048 (#48): Sessionization

A session is a series of events separated by less than a defined idle interval. LAG supplies the previous event for each comparison. *(p. 12)*

```sql
WITH e AS (SELECT Id,Ts,LAG(Ts) OVER(
 ORDER BY Ts,Id) prev FROM Pay
 WHERE AccountId=7)
SELECT Id,CASE WHEN prev IS NULL OR
 Ts>=DATEADD(minute,30,prev) THEN 1
 ELSE 0 END AS Starts FROM e;
```

**Interpretation:** Running SUM over Starts yields session IDs. A gap of exactly 30 minutes starts a new session here.

#### sql-049 (#49): Interval overlap

Half-open intervals overlap when each starts before the other ends. Adjacent reservations can then share a boundary. *(p. 12)*

```sql
SELECT a.Id,b.Id FROM Booking a
JOIN Booking b ON a.Room=b.Room
 AND a.Id<b.Id AND a.StartAt<b.EndAt
 AND b.StartAt<a.EndAt;
```

**Interpretation:** The ID comparison eliminates self-matches and reversed pairs. Require positive, non-null intervals.

#### sql-050 (#50): Deterministic deduplication

Rank versions per business key, then keep the row selected by a stable ordering rule. *(p. 12)*

```sql
WITH d AS (SELECT *,ROW_NUMBER() OVER(
 PARTITION BY EventId
 ORDER BY Revision DESC,LoadId DESC) rn
 FROM Staging) SELECT * FROM d WHERE rn=1;
```

**Interpretation:** A unique LoadId resolves equal revisions. Arrival order alone could let a late older version win.

### Interview Drills

- **`sql-05-q1` (p. 11):** Why does the first payment show a running balance of 30 instead of 10?
  - **Answer:** Two payments share the timestamp. RANGE includes the peer. Order by timestamp and ID and request a ROWS frame for an event-by-event balance.
- **`sql-05-q2` (p. 12):** An event arrives late between two sessions. Can you append its session ID?
  - **Answer:** Recompute the affected time range. An event at minute 25 can connect events at minutes 0 and 50 under a 30-minute threshold.

### Advanced Case: Retroactive session stitching

- **Symptom:** A late event merges previously separate sessions.
- **Diagnostic Check:** Insert events at minutes 0, 50 and then 25 under a 30-minute rule. Recompute adjacent gaps.
- **Decision & Trade-off:** Rebuild the affected connected interval and retire obsolete session IDs. A fixed one-row refresh can leave stale memberships.
- **Acceptance Test:** All three events belong to one session and a repeated correction changes no counts.

## sql-06 — Index design

### Concepts

#### sql-051 (#51): B+ tree navigation

Root and intermediate pages direct a search toward ordered leaf pages. Narrow keys let more child pointers fit on each page. *(p. 13)*

```sql
SELECT index_id,index_depth,page_count
FROM sys.dm_db_index_physical_stats(
 DB_ID(),OBJECT_ID('Pay'),NULL,NULL,'LIMITED');
```

**Interpretation:** Depth measures levels. A range seek can still read thousands of leaf pages.

#### sql-052 (#52): Clustered tables vs heaps

A clustered index stores rows at its leaves. A heap has no clustered ordering and may leave forwarding pointers when rows expand. *(p. 13)*

```sql
SELECT index_id,type_desc FROM sys.indexes
WHERE object_id=OBJECT_ID('Pay')
 AND index_id IN (0,1);
```

**Interpretation:** Zero means heap. One identifies a clustered index. Always use ORDER BY for guaranteed output order.

#### sql-053 (#53): Nonclustered row locators

A nonclustered tree stores search keys plus row locators. A heap uses a physical RID. A clustered table uses its clustering key. *(p. 13)*

```sql
CREATE INDEX ix_account ON Pay(AccountId);
SELECT Id FROM Pay WHERE AccountId=7;
```

**Interpretation:** The sample clustered key Id is already available in this nonclustered index.

#### sql-054 (#54): Composite key order

A composite index sorts by its first key, then by each later key within the earlier keys. *(p. 13)*

```sql
CREATE INDEX ix_time ON Pay(AccountId,Ts);
SELECT Id FROM Pay WHERE AccountId=7
 AND Ts>='20250102';
```

**Interpretation:** Equality on AccountId narrows the range for Ts. A time-only search has no equivalent leading-key restriction.

#### sql-055 (#55): Covering indexes

An index covers a query when it supplies all needed columns. INCLUDE adds payload at the leaf without extending the search key. *(p. 13)*

```sql
CREATE INDEX ix_cover ON Pay(AccountId,Ts)
 INCLUDE(Amount);
SELECT Ts,Amount FROM Pay WHERE AccountId=7;
```

**Interpretation:** Check whether a lookup disappears. Larger leaf pages add write and cache costs.

#### sql-056 (#56): Filtered indexes

A filtered index stores rows satisfying a fixed condition, reducing the size of an index on a small subset. *(p. 14)*

```sql
CREATE INDEX ix_refund ON Pay(AccountId)
 INCLUDE(Amount) WHERE Amount<0;
SELECT Amount FROM Pay
WHERE AccountId=7 AND Amount<0;
```

**Interpretation:** The optimizer must prove the query implies the filter. Generic parameterized plans can prevent this.

#### sql-057 (#57): Page splits and density

A full page can split to accommodate an insert. Fragmentation describes logical page order. Density measures occupied space. *(p. 14)*

```sql
SELECT avg_fragmentation_in_percent,
 avg_page_space_used_in_percent
FROM sys.dm_db_index_physical_stats(
 DB_ID(),OBJECT_ID('Pay'),1,NULL,'SAMPLED');
```

**Interpretation:** Lower fill factor reserves space during rebuilds but increases page count. Measure split frequency first.

#### sql-058 (#58): Indexed views

A unique clustered index materializes a schema-bound view. Base-table writes must maintain its stored result. *(p. 14)*

```sql
CREATE VIEW dbo.PayKeys WITH SCHEMABINDING
AS SELECT Id,AccountId FROM dbo.Pay;
GO
CREATE UNIQUE CLUSTERED INDEX ix_v
 ON dbo.PayKeys(Id);
```

**Interpretation:** Requires the indexed-view SET options and matching ownership. This minimal example illustrates the creation sequence.

#### sql-059 (#59): Columnstore structure

A clustered columnstore holds the base data. A nonclustered one provides another copy. Rowgroups contain column segments, often compressed with dictionaries. *(p. 14)*

```sql
SELECT state_desc,total_rows,deleted_rows
FROM sys.dm_db_column_store_row_group_physical_stats
WHERE object_id=OBJECT_ID('Pay');
```

**Interpretation:** Small inserts may land in a rowstore delta store. Check compressed group sizes after loading.

#### sql-060 (#60): Redundant indexes

Overlapping indexes amplify writes because each affected structure must be maintained. Usage counters expose candidate indexes for review. *(p. 14)*

```sql
SELECT index_id,user_seeks,user_scans,
 user_lookups,user_updates
FROM sys.dm_db_index_usage_stats
WHERE database_id=DB_ID()
 AND object_id=OBJECT_ID('Pay');
```

**Interpretation:** Counters reset. Check constraints, filters and infrequent reporting cycles before removing anything.

### Interview Drills

- **`sql-06-q1` (p. 13):** Which index serves the latest ten payments for one account?
  - **Answer:** Try AccountId, Ts DESC, Id DESC with Amount included. Confirm that the plan avoids a sort and compare insert cost against the existing indexes.
- **`sql-06-q2` (p. 14):** A refund report reads 0.2% of payments. Should you index every row?
  - **Answer:** Test a filtered index with the same refund predicate. Verify that production parameterization still allows the optimizer to select it.

### Advanced Case: Last-page insert contention

- **Symptom:** Many writers stall on one page of an ascending index.
- **Diagnostic Check:** Map repeated PAGELATCH_EX resources to the leaf page and separate them from physical I/O waits.
- **Decision & Trade-off:** Test sequential-key optimization on supported builds before choosing wider random keys that increase fragmentation.
- **Acceptance Test:** Compare inserts per second, latch wait time and page density under identical concurrency.

## sql-07 — Execution plans

Projects: [`project-11`](../projects-and-labs.md#project-11)

### Concepts

#### sql-061 (#61): Estimated vs actual plans

An estimated plan shows optimizer predictions. An actual plan adds runtime information from an execution. *(p. 15)*

```sql
SET STATISTICS XML ON;
SELECT * FROM Pay WHERE AccountId=7;
SET STATISTICS XML OFF;
```

**Interpretation:** Compare estimated and actual rows at the earliest divergent operator. This command executes the query.

#### sql-062 (#62): Seeks and scans

A seek navigates to a range. An index scan traverses index pages. A table scan reads a heap. Any may be efficient for a given selectivity. *(p. 15)*

```sql
SELECT Id FROM Pay WHERE Id=2;
SELECT SUM(Amount) FROM Pay;
```

**Interpretation:** Compare rows read with rows returned. A broad seek can do nearly as much work as a scan.

#### sql-063 (#63): Lookup tipping point

A Key Lookup fetches missing columns from a clustered index. A RID Lookup fetches from a heap. Many random lookups may cost more than a scan. *(p. 15)*

```sql
SELECT Amount FROM Pay WHERE AccountId=7;
```

**Interpretation:** With only an AccountId index, compare a rare and a frequent account. Check lookup execution counts.

#### sql-064 (#64): Nested loops

For each outer row the operator accesses the inner input. A selective outer input and indexed inner key can make this cheap. *(p. 15)*

```sql
SELECT a.Id,p.Amount FROM Account a
JOIN Pay p ON p.AccountId=a.Id
WHERE a.Id=7 OPTION(LOOP JOIN);
```

**Interpretation:** The hint is for comparison. Inspect inner executions as more accounts qualify.

#### sql-065 (#65): Hash join

The engine builds a hash table from one input and probes it with the other. Insufficient memory can force partitions to disk. *(p. 15)*

```sql
SELECT a.Id,p.Amount FROM Account a
JOIN Pay p ON p.AccountId=a.Id
OPTION(HASH JOIN);
```

**Interpretation:** Look for build-side estimate errors and spill warnings. Skew can overload a single hash partition.

#### sql-066 (#66): Merge join

Two inputs ordered by compatible keys advance together. Duplicates on both sides can require rewinding a worktable. *(p. 16)*

```sql
SELECT a.Id,p.Id FROM Account a
JOIN Pay p ON p.AccountId=a.Id
OPTION(MERGE JOIN);
```

**Interpretation:** Check for explicit sorts. Ordered indexes can remove them but may cost more to maintain.

#### sql-067 (#67): Spools and Halloween protection

An eager spool saves its input before returning rows. A lazy spool saves rows on demand. Materialization can prevent an update from revisiting changed keys. *(p. 16)*

```sql
BEGIN TRAN;
UPDATE Pay SET Amount=Amount+1
WHERE Amount<20;
ROLLBACK;
```

**Interpretation:** Inspect the update plan. A spool is one possible safeguard. Other operators can also separate reads from writes.

#### sql-068 (#68): Sort and aggregate operators

Sort orders rows. Stream aggregation consumes ordered groups. Hash aggregation maintains state per group without requiring ordered input. *(p. 16)*

```sql
SELECT AccountId,SUM(Amount) FROM Pay
GROUP BY AccountId ORDER BY AccountId;
```

**Interpretation:** A hash aggregate can still require a final sort. Compare with an account-ordered index.

#### sql-069 (#69): Parallel exchanges

Distribute Streams splits input, Repartition Streams redistributes rows across workers and Gather Streams combines outputs. *(p. 16)*

```sql
SELECT AccountId,COUNT_BIG(*) FROM Pay
GROUP BY AccountId OPTION(MAXDOP 4);
```

**Interpretation:** MAXDOP caps parallelism. It cannot compel a parallel plan on a tiny table.

#### sql-070 (#70): Plan warnings

Runtime warnings identify conditions such as spilling. Compile-time warnings can flag conversions that interfere with cardinality estimates or seeks. *(p. 16)*

```sql
DECLARE @id nvarchar(12)=N'7';
SELECT * FROM Customers
WHERE VarcharCode=@id;
```

**Interpretation:** Inspect CONVERT_IMPLICIT and the converted side. Match parameter type and length to the target column.

### Interview Drills

- **`sql-07-q1` (p. 15):** An inner seek costs little once but executes 800,000 times. What changes your diagnosis?
  - **Answer:** Multiply work per execution by executions. Check whether an outer estimate was too low. Compare a covering index or a hash join on realistic data.
- **`sql-07-q2` (p. 16):** Does a sort warning mean the server needs more RAM?
  - **Answer:** Inspect estimated versus actual rows, row width, memory granted and concurrency. Correct an inflated input or remove an unnecessary sort before resizing.

### Advanced Case: Row goal regression

- **Symptom:** A latest-match search becomes slow for inactive customers.
- **Diagnostic Check:** Compare rows read with rows returned for a hit near the start and a customer with no hits.
- **Decision & Trade-off:** Put the equality key before descending time and a stable tie-breaker. Budget for index maintenance.
- **Acceptance Test:** The no-match plan stops at the account boundary and the newest tied row is deterministic.

## sql-08 — Query optimization

### Concepts

#### sql-071 (#71): Cost-based optimization

The optimizer compares estimated costs of candidate plans within a limited search budget. Cost units predict relative work rather than elapsed seconds. *(p. 17)*

```sql
SELECT TOP (1) Amount FROM Pay
WHERE AccountId=7 ORDER BY Ts DESC,Id DESC;
```

**Interpretation:** TOP can introduce a row goal. Compare the plan when all matching payments are requested.

#### sql-072 (#72): Cardinality estimation

The estimator predicts row counts using statistics and assumptions about data relationships. Errors propagate into join and memory decisions. *(p. 17)*

```sql
SELECT * FROM Pay WHERE AccountId=7
 AND Amount<0;
```

**Interpretation:** If refunds cluster by account, independent selectivity assumptions may miss the correlation.

#### sql-073 (#73): Histograms and density

A histogram summarizes the leading statistics column. Density describes distinctness for column prefixes. Sampling estimates the distribution from fewer rows. *(p. 17)*

```sql
CREATE STATISTICS s_pay ON Pay(AccountId,Ts)
 WITH FULLSCAN;
DBCC SHOW_STATISTICS ('Pay','s_pay');
```

**Interpretation:** Only AccountId gets a histogram here. Look at Rows Sampled and the density vector.

#### sql-074 (#74): Ascending keys and stale statistics

New timestamps can extend beyond the last histogram boundary. Statistics can lag behind large loads or rapid changes. *(p. 17)*

```sql
SELECT s.name,p.last_updated,
 p.modification_counter FROM sys.stats s
CROSS APPLY sys.dm_db_stats_properties(
 s.object_id,s.stats_id) p
WHERE s.object_id=OBJECT_ID('Pay');
```

**Interpretation:** Compare the load window with last_updated. Refresh targeted statistics if fresh estimates improve the plan.

#### sql-075 (#75): Parameter sniffing

Compilation can use the current parameter value. Reusing that plan for a very different value can produce excessive work. *(p. 17)*

```sql
EXEC sp_executesql
 N'SELECT * FROM Pay WHERE AccountId=@a',
 N'@a int',@a=7;
```

**Interpretation:** Repeat with a sparse account. Compare cached and recompiled plans before choosing a remedy.

#### sql-076 (#76): Parameter Sensitive Plan optimization

PSP can cache a dispatcher that routes eligible parameter values to different plan variants based on estimated cardinality ranges. *(p. 18)*

```sql
SELECT name,value FROM
 sys.database_scoped_configurations
WHERE name='PARAMETER_SENSITIVE_PLAN_OPTIMIZATION';
```

**Interpretation:** For SQL Server 2022 check compatibility 160 and plan XML. Turning PSP on does not guarantee eligibility.

#### sql-077 (#77): SARGable predicates

A searchable predicate lets an index bound the rows it must read. Moving arithmetic off the indexed column often exposes a useful range. *(p. 18)*

```sql
SELECT * FROM Pay
WHERE Ts>='20250101' AND Ts<'20250102';
```

**Interpretation:** This includes every time on January 1 without applying YEAR or a string conversion to Ts.

#### sql-078 (#78): Plan reuse and recompilation

Parameterized SQL can share a compiled plan. Statement recompilation trades extra compilation CPU for estimates based on current values. *(p. 18)*

```sql
DECLARE @a int=7;
SELECT * FROM Pay WHERE AccountId=@a
OPTION(RECOMPILE);
```

**Interpretation:** Compare total CPU under real call frequency. Recompiling a cheap high-frequency lookup can dominate runtime.

#### sql-079 (#79): Query Store and forcing

Query Store preserves plans and runtime history. Forcing requests a previously observed plan. Query Store hints can adjust compilation separately. *(p. 18)*

```sql
SELECT query_id,plan_id,is_forced_plan
FROM sys.query_store_plan
WHERE query_id=@query_id;
```

**Interpretation:** Compare matching time windows before forcing. Monitor force failures and schedule a review of any workaround.

#### sql-080 (#80): Intelligent query processing

Adaptive joins defer an operator choice. Deferred compilation observes table variable size. Eligible scalar UDFs can be inlined into the calling query. *(p. 18)*

```sql
SELECT compatibility_level FROM sys.databases
WHERE database_id=DB_ID();
```

**Interpretation:** Check feature configuration and actual plans as well as compatibility. Engine support differs by release.

### Interview Drills

- **`sql-08-q1` (p. 17):** A procedure is fast for one tenant and slow for another. What evidence do you collect?
  - **Answer:** Record parameter values, plan IDs, actual rows and reads. Compare isolated recompiles. A volume difference alone does not establish a bad cached plan.
- **`sql-08-q2` (p. 18):** A forced plan restores latency. Is the incident resolved?
  - **Answer:** Treat forcing as mitigation. Record the old and new plans, investigate the cause and test removing the force after the underlying issue is fixed.

### Advanced Case: Correlated predicates

- **Symptom:** A region and currency filter returns far more rows than estimated.
- **Diagnostic Check:** Measure individual and joint selectivity, then locate the first plan estimate divergence.
- **Decision & Trade-off:** Test filtered statistics for a stable skewed segment and compare a supporting composite index. Avoid global hints based on one region.
- **Acceptance Test:** Check estimates, spills and logical reads for both common and rare combinations.

## sql-09 — CPU and memory

### Concepts

#### sql-081 (#81): Server memory bounds

Maximum server memory caps many engine allocations. Minimum memory influences retention once acquired. Neither equals the entire process footprint. *(p. 19)*

```sql
SELECT name,value_in_use
FROM sys.configurations WHERE name IN
 ('min server memory (MB)',
 'max server memory (MB)');
```

**Interpretation:** On a self-managed instance reserve capacity for the OS, other processes and allocations outside the cap.

#### sql-082 (#82): Execution memory grants

A grant reserves workspace for operations such as sorting or hashing. Too little can cause spills. Too much can delay other queries. *(p. 19)*

```sql
SELECT session_id,requested_memory_kb,
 granted_memory_kb,max_used_memory_kb
FROM sys.dm_exec_query_memory_grants;
```

**Interpretation:** Compare peak usage with the grant near completion. A newly started query may still need the space.

#### sql-083 (#83): Memory grant feedback

Feedback uses past execution memory usage to adjust future grants for eligible queries. *(p. 19)*

```sql
SELECT name,value FROM
 sys.database_scoped_configurations
WHERE name LIKE '%MEMORY_GRANT_FEEDBACK%';
```

**Interpretation:** Repeat a sort with the same cached plan. Inspect MemoryGrantInfo for changes and spill warnings.

#### sql-084 (#84): Internal and external pressure

Internal pressure comes from competing engine allocations. External pressure originates outside SQL Server when available system memory falls. *(p. 19)*

```sql
SELECT TOP (5) type,SUM(pages_kb) AS kb
FROM sys.dm_os_memory_clerks
GROUP BY type ORDER BY kb DESC;
```

**Interpretation:** Compare the largest clerks over time with OS available memory and process low-memory flags.

#### sql-085 (#85): Page life expectancy

PLE estimates how long a data page remains in the buffer pool without further references. A sustained drop can indicate rapid eviction. *(p. 19)*

```sql
SELECT instance_name,cntr_value
FROM sys.dm_os_performance_counters
WHERE counter_name='Page life expectancy'
 AND object_name LIKE '%Buffer Node%';
```

**Interpretation:** Compare each node against its own baseline. A large reporting scan can cause a temporary dip.

#### sql-086 (#86): MAXDOP

Maximum degree of parallelism limits parallel worker participation per parallel plan branch. It does not cap all workers consumed by a request. *(p. 20)*

```sql
SELECT SUM(Amount) FROM Pay
OPTION(MAXDOP 2);
```

**Interpretation:** Compare elapsed time, CPU and concurrent throughput. A faster isolated query can slow the whole workload.

#### sql-087 (#87): Cost threshold for parallelism

This instance setting influences when the optimizer considers parallel alternatives using estimated serial cost. *(p. 20)*

```sql
SELECT value_in_use FROM sys.configurations
WHERE name='cost threshold for parallelism';
```

**Interpretation:** The value is not seconds. Review frequent small parallel plans and the workload mix before tuning.

#### sql-088 (#88): NUMA and soft-NUMA

Hardware NUMA groups CPUs with local memory. Soft-NUMA subdivides scheduler groups without creating additional physical memory controllers. *(p. 20)*

```sql
SELECT node_id,memory_node_id,
 online_scheduler_count FROM sys.dm_os_nodes
WHERE node_state_desc='ONLINE';
```

**Interpretation:** Several scheduler nodes can map to the same memory node. Check CPU topology before setting MAXDOP.

#### sql-089 (#89): Worker starvation

THREADPOOL waits occur when tasks cannot obtain workers. Blocked requests and parallel workloads can hold many workers concurrently. *(p. 20)*

```sql
SELECT scheduler_id,work_queue_count,
 active_workers_count FROM sys.dm_os_schedulers
WHERE status='VISIBLE ONLINE';
```

**Interpretation:** Check blocking chains and queued work before raising worker limits. More workers also consume memory.

#### sql-090 (#90): Parallel skew

One worker can receive disproportionate work after redistribution, leaving other workers waiting at an exchange. *(p. 20)*

```sql
SELECT TOP (5) AccountId,COUNT_BIG(*) n
FROM Pay GROUP BY AccountId ORDER BY n DESC;
```

**Interpretation:** Compare hot keys with per-thread row counts in the actual plan. A heavy key matters only if it drives distribution.

### Interview Drills

- **`sql-09-q1` (p. 19):** A sort reserves 800 MB but peaks at 30 MB. Why does it matter?
  - **Answer:** Unused grant capacity can queue concurrent requests. Check estimates and repeat executions before reducing the grant or altering workload concurrency.
- **`sql-09-q2` (p. 20):** One worker handles 90% of rows. Will doubling MAXDOP help?
  - **Answer:** A hot redistribution key still lands on one worker. Examine the partition key and try early aggregation to reduce the volume before the exchange.

### Advanced Case: Memory grant convoy

- **Symptom:** Several small reports queue behind one oversized sort.
- **Diagnostic Check:** Correlate pending memory grants with reserved versus used memory of active requests.
- **Decision & Trade-off:** Reduce projected row width and preaggregate early. A low grant cap can create repeated spills.
- **Acceptance Test:** At peak concurrency queue time falls without an increase in tempdb spills.

## sql-10 — Transactions and concurrency

Projects: [`project-01`](../projects-and-labs.md#project-01) · Verified Labs: [`lab-02`](../projects-and-labs.md#lab-02)

### Concepts

#### sql-091 (#91): ACID transactions

Atomicity groups changes. Consistency preserves enforced rules. Isolation controls concurrent visibility. Durability preserves acknowledged fully durable commits. *(p. 21)*

```sql
BEGIN TRAN;
UPDATE Account SET Bal=Bal-5 WHERE Id=7;
UPDATE Account SET Bal=Bal+5 WHERE Id=8;
ROLLBACK;
```

**Interpretation:** Both changes disappear. Real transfers must also check both row counts, funds and currency.

#### sql-092 (#92): Isolation levels

Read Uncommitted permits dirty reads. Read Committed excludes them. Repeatable Read protects read rows. Serializable also protects ranges. Snapshot uses transaction versions. *(p. 21)*

```sql
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
BEGIN TRAN;
SELECT * FROM Pay WHERE AccountId=7;
COMMIT;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
```

**Interpretation:** In a lab pause before COMMIT and try a matching insert from another session.

#### sql-093 (#93): Read and write anomalies

Dirty reads see uncommitted data. Repeat reads can change values or gain phantom rows. Lost updates overwrite work. Write skew violates a rule across different rows. *(p. 21)*

```sql
UPDATE Account SET Bal=Bal+5 WHERE Id=7;
```

**Interpretation:** An atomic increment avoids overwriting a stale client balance. It cannot protect a rule spanning several accounts.

#### sql-094 (#94): Lock compatibility

Shared locks allow readers. Update locks reserve an upgrade path. Exclusive locks protect writes. Intent locks signal child locks. Range locks protect key gaps. *(p. 21)*

```sql
BEGIN TRAN;
SELECT * FROM Account WITH(UPDLOCK,HOLDLOCK)
WHERE Id=7;
ROLLBACK;
```

**Interpretation:** Another update on this key may wait. Schema modification can still block access even with row versioning.

#### sql-095 (#95): Lock escalation

The engine may replace many fine-grained locks with a table lock or, where configured, a partition lock to reduce lock overhead. *(p. 21)*

```sql
BEGIN TRAN;
UPDATE TOP (500) Pay SET Amount=0
WHERE Amount<0;
ROLLBACK;
```

**Interpretation:** Bound each committed batch by a stable key. One outer transaction around every batch can retain the locks.

#### sql-096 (#96): Deadlock analysis

A cycle forms when each session holds a resource another needs. SQL Server chooses a victim and rolls back its transaction with error 1205. *(p. 22)*

```text
A locks account 7    B locks account 8
A requests 8         B requests 7
Fix: both request 7 before 8.
```

**Interpretation:** Read the deadlock graph for owners and waiters. Retry the entire victim transaction within a bounded policy.

#### sql-097 (#97): Blocking chains

A blocked request waits for an incompatible lock. The first blocker can be a sleeping connection holding an open transaction. *(p. 22)*

```sql
SELECT session_id,blocking_session_id,
 wait_type,wait_time FROM sys.dm_exec_requests
WHERE blocking_session_id>0;
```

**Interpretation:** Follow blocking IDs until the chain ends. Check sys.dm_exec_sessions for sleeping sessions.

#### sql-098 (#98): RCSI vs Snapshot

Read Committed Snapshot uses a fresh committed view per statement. Snapshot isolation holds a consistent transaction view and can report update conflicts. *(p. 22)*

```sql
SELECT is_read_committed_snapshot_on,
 snapshot_isolation_state_desc
FROM sys.databases WHERE database_id=DB_ID();
```

**Interpretation:** Long readers retain versions. Monitor tempdb or the persistent version store according to database configuration.

#### sql-099 (#99): Optimistic vs pessimistic writes

Optimistic updates compare a saved version at write time. Pessimistic designs reserve access with locks before changing data. *(p. 22)*

```sql
UPDATE Account SET Bal=@new_balance
WHERE Id=7 AND rv=@old_version;
SELECT @@ROWCOUNT AS changed;
```

**Interpretation:** Zero rows means a missing or changed record. Reload before retrying. A rowversion is not a timestamp.

#### sql-100 (#100): Error handling and savepoints

XACT_ABORT affects transaction failure handling. XACT_STATE returns 1 for committable, -1 for doomed and 0 for no active transaction. *(p. 22)*

```sql
SET XACT_ABORT ON;
BEGIN TRY
 BEGIN TRAN; SAVE TRAN step1;
 UPDATE Account SET Bal=Bal+1 WHERE Id=7;
 COMMIT;
END TRY BEGIN CATCH
 IF XACT_STATE()<>0 ROLLBACK;
 THROW;
END CATCH;
```

**Interpretation:** Only roll back to a savepoint in a committable transaction. This standalone batch owns the full transaction.

### Interview Drills

- **`sql-10-q1` (p. 21):** Can two cashiers reserve the last item after both read a quantity of one?
  - **Answer:** Yes, if the read and update are separate decisions. Use one conditional update and validate the affected row count. See 192.
- **`sql-10-q2` (p. 22):** How does a timeout differ from a deadlock victim error?
  - **Answer:** A deadlock victim has been rolled back. A client timeout can leave transaction state uncertain. Check the request ID and clean up the connection before retry.

### Advanced Case: Write skew across rows

- **Symptom:** Two doctors each see another doctor on duty and both leave.
- **Diagnostic Check:** Run two snapshot transactions that read both rows and modify different doctors.
- **Decision & Trade-off:** Serialize the decision on a shared roster record or enforce a compatible serializable predicate. Expect added contention.
- **Acceptance Test:** Force both interleavings. At least one doctor remains on duty and retries re-read the roster.

## sql-11 — Storage and logging

### Concepts

#### sql-101 (#101): Tempdb and version storage

Tempdb holds temporary objects, worktables, workfiles and traditional row versions. ADR keeps its persistent versions in the user database. *(p. 23)*

```sql
SELECT SUM(user_object_reserved_page_count),
 SUM(internal_object_reserved_page_count),
 SUM(version_store_reserved_page_count)
FROM sys.dm_db_file_space_usage;
```

**Interpretation:** Multiply pages by 8 for KiB. Identify which category grew before investigating individual sessions.

#### sql-102 (#102): Allocation contention

Frequent object allocation can serialize workers on shared allocation pages in memory even when disks are fast. *(p. 23)*

```sql
SELECT session_id,wait_type,resource_description
FROM sys.dm_os_waiting_tasks
WHERE wait_type LIKE 'PAGELATCH%'
 AND resource_description LIKE '2:%';
```

**Interpretation:** Confirm recurring tempdb allocation pages. Review equal-sized files and growth settings before adding files.

#### sql-103 (#103): Temp tables, variables and CTEs

A CTE names a query expression. A temp table stores rows and supports statistics. Table variables lack regular column statistics even with deferred compilation. *(p. 23)*

```sql
SELECT * INTO #Refund FROM Pay
WHERE Amount<0;
CREATE INDEX ix_r ON #Refund(AccountId);
SELECT COUNT(*) FROM #Refund;
```

**Interpretation:** Use a temp table to reuse the same filtered rows. A CTE offers no guarantee of materialization.

#### sql-104 (#104): Log sequence and VLFs

Log sequence numbers order log records. Records fill blocks within virtual log files. Inactive VLFs can be reused as the logical log wraps. *(p. 23)*

```sql
SELECT vlf_active,COUNT(*) AS files
FROM sys.dm_db_log_info(DB_ID())
GROUP BY vlf_active;
```

**Interpretation:** Many small growth events can create excessive VLFs. Plan space using peak active log demand.

#### sql-105 (#105): Log truncation and reuse

Truncation makes inactive log space reusable without reducing the file size. Open transactions or lagging consumers can prevent reuse. *(p. 23)*

```sql
SELECT log_reuse_wait_desc
FROM sys.databases WHERE database_id=DB_ID();
```

**Interpretation:** ACTIVE_TRANSACTION calls for transaction investigation. LOG_BACKUP calls for reviewing the backup chain.

#### sql-106 (#106): Recovery models

Simple reuses eligible log space without log backups. Full supports log backups. Bulk-Logged permits selected minimal logging with restore restrictions. *(p. 24)*

```sql
SELECT recovery_model_desc
FROM sys.databases WHERE database_id=DB_ID();
```

**Interpretation:** A log backup containing minimally logged operations limits point-in-time recovery within that backup.

#### sql-107 (#107): File growth and initialization

Pre-sizing reserves expected capacity. Autogrowth covers unexpected demand. Instant file initialization can shorten eligible file growth operations. *(p. 24)*

```sql
SELECT name,size/128.0 AS MiB,growth,
 is_percent_growth FROM sys.database_files;
```

**Interpretation:** For fixed growth divide growth by 128 for MiB. Log growth has stricter initialization rules than data growth.

#### sql-108 (#108): IOPS, throughput and latency

IOPS counts operations per second. Throughput measures bytes per second. Latency measures time per operation. Queue depth counts outstanding requests. *(p. 24)*

```sql
SELECT file_id,io_stall_read_ms*1.0/
 NULLIF(num_of_reads,0) AS avg_ms
FROM sys.dm_io_virtual_file_stats(DB_ID(),NULL);
```

**Interpretation:** This is a cumulative average. For a live incident divide the change in stall time by the change in reads.

#### sql-109 (#109): Compression choices

Row compression reduces fixed-width waste. Page compression adds prefix and dictionary savings. Columnstore encodes values within column segments. *(p. 24)*

```sql
EXEC sys.sp_estimate_data_compression_savings
 'dbo','Pay',1,NULL,'PAGE';
```

**Interpretation:** Compare estimated space savings with CPU and write costs on representative data.

#### sql-110 (#110): Accelerated recovery

ADR uses persistent row versions and logical revert to undo aborted work quickly. Background cleanup removes versions once no longer required. *(p. 24)*

```sql
SELECT is_accelerated_database_recovery_on
FROM sys.databases WHERE database_id=DB_ID();
```

**Interpretation:** A large persistent version store warrants investigation of version generation and long active transactions.

### Interview Drills

- **`sql-11-q1` (p. 23):** Would shrinking the log fix a transaction that prevents reuse?
  - **Answer:** No. Identify the oldest transaction and its owner. Resolve the active work first. Shrinking cannot release space still needed for recovery.
- **`sql-11-q2` (p. 24):** Two files show 1,000 ms of read stalls. Which is slower?
  - **Answer:** Compare read counts for the same interval. With 100 reads the mean is 10 ms. With 1,000 reads it is 1 ms. Inspect tail latency separately.

### Advanced Case: Log reuse versus growth

- **Symptom:** The log keeps growing after successful log backups.
- **Diagnostic Check:** Inspect log_reuse_wait_desc and identify the oldest open transaction and its owner.
- **Decision & Trade-off:** Resolve the transaction with the owning application. Do not repeatedly shrink the file while active log records remain.
- **Acceptance Test:** Observe reusable space over several load and backup cycles.

## sql-12 — High-volume processing

Projects: [`project-06`](../projects-and-labs.md#project-06)

### Concepts

#### sql-111 (#111): Bulk ingestion

BCP streams from a client. BULK INSERT reads from server-accessible storage. SqlBulkCopy sends rows from .NET without one command per row. *(p. 25)*

```sql
BULK INSERT dbo.Stage FROM 'D:\in\pay.csv'
WITH (FORMAT='CSV',FIRSTROW=2,
 BATCHSIZE=50000);
```

**Interpretation:** Validate header, encoding, permissions and rejected rows. A failed batch can leave earlier batches committed.

#### sql-112 (#112): Minimal logging

Eligible bulk operations log allocations with less row-level detail. Eligibility depends on recovery model, index state, locking and target characteristics. *(p. 25)*

```sql
SELECT Id,Amount INTO #Load FROM Pay
WHERE 1=0;
INSERT #Load WITH(TABLOCK)
SELECT Id,Amount FROM Pay;
```

**Interpretation:** TABLOCK alone proves nothing. Compare log bytes under controlled conditions on the intended platform.

#### sql-113 (#113): Batch boundaries

A keyset batch limits transaction duration and restart cost. A checkpoint records the last successfully committed key. *(p. 25)*

```sql
SELECT TOP (10000) Id,Amount FROM Pay
WHERE Id>@last AND Id<=@high ORDER BY Id;
```

**Interpretation:** Persist progress with the target write. IDs assigned before commit can arrive late, so reconcile gaps.

#### sql-114 (#114): Parallel ingestion

Independent readers process disjoint ranges. Throughput eventually flattens when a shared resource such as log bandwidth saturates. *(p. 25)*

```text
for n in [1, 2, 4, 8]:
    reset_target()
    timed_load(ranges, workers=n)
    record(rows_per_sec, log_pct, errors)
```

**Interpretation:** Stop increasing concurrency when throughput plateaus or production latency exceeds its budget.

#### sql-115 (#115): Columnstore loading

Large batches can bypass the delta store and build compressed rowgroups directly. Batch size matters per partition and loading stream. *(p. 25)*

```sql
SELECT partition_number,state_desc,
 AVG(1.0*total_rows) AS mean_rows
FROM sys.dm_db_column_store_row_group_physical_stats
WHERE object_id=OBJECT_ID('FactSale')
GROUP BY partition_number,state_desc;
```

**Interpretation:** Aim for at least 102,400 rows per eligible bulk batch. Memory pressure can still trim groups.

#### sql-116 (#116): Large updates

Update a bounded, ordered subset with a predicate that stops matching after success. This limits repeated work and transaction size. *(p. 26)*

```sql
WITH b AS (SELECT TOP (5000) * FROM Jobs
 WHERE Done=0 ORDER BY Id)
UPDATE b SET Done=1;
SELECT @@ROWCOUNT;
```

**Interpretation:** Commit each batch separately and stop at zero. Index the remaining work to avoid rescanning completed rows.

#### sql-117 (#117): Purging and archival

DELETE logs individual row removals. TRUNCATE deallocates eligible storage. Switching detaches a whole partition so it can be archived separately. *(p. 26)*

```sql
WITH old AS (SELECT TOP (2000) * FROM AuditLog
 WHERE Ts<@cutoff ORDER BY Ts,Id)
DELETE FROM old OUTPUT deleted.Id;
```

**Interpretation:** Run only in a disposable copy. Verify retention approval and archived counts before a real purge.

#### sql-118 (#118): Incremental watermarks

A watermark bounds the next extraction. An overlap window re-reads recent rows so late updates can be merged safely. *(p. 26)*

```sql
SELECT * FROM Changes
WHERE ModifiedAt>=DATEADD(hour,-2,@last)
 AND ModifiedAt<@high;
```

**Interpretation:** Deduplicate by key and version. A two-hour overlap cannot recover arbitrarily late changes or hard deletes.

#### sql-119 (#119): Skew and hotspots

Skew concentrates data on a few keys. A hotspot concentrates simultaneous operations on the same page, key or shard. *(p. 26)*

```sql
SELECT AccountId,COUNT_BIG(*) AS writes
FROM Pay WHERE Ts>=@start
GROUP BY AccountId ORDER BY writes DESC;
```

**Interpretation:** Compare with latch and lock waits. Splitting one hot key into buckets makes reads more expensive.

#### sql-120 (#120): Hot, warm and cold data

Hot rows support interactive queries. Warm history is accessed occasionally. Cold archives favor retention cost over immediate access. *(p. 26)*

```sql
CREATE TABLE archive_2024 USING DELTA AS
SELECT * FROM bronze.pay
WHERE Ts<'2025-01-01';
```

**Interpretation:** Reconcile counts and amounts, then test retrieval before removing the operational copy.

### Interview Drills

- **`sql-12-q1` (p. 25):** Four writers improve throughput but eight make it worse. What is your next experiment?
  - **Answer:** Hold batch size fixed. Compare log throughput, lock waits and source reads at four and eight workers. Keep the smallest concurrency that meets the target.
- **`sql-12-q2` (p. 26):** A purge restarts halfway through a year. How do you avoid double archival?
  - **Answer:** Use a stable source key in the archive, verify the copied range and commit progress with the purge. On replay, compare existing archive rows before skipping.

### Advanced Case: Restartable archive

- **Symptom:** An archival worker fails after copying but before marking progress.
- **Diagnostic Check:** Compare source IDs, archive uniqueness and the saved batch cursor at the crash boundary.
- **Decision & Trade-off:** Write to an idempotent archive and validate checksums or control totals before permitting deletion. Retain a recovery manifest.
- **Acceptance Test:** Repeat the batch twice and prove one archived copy per original ID.

## sql-13 — Partitioning and scale

### Concepts

#### sql-121 (#121): Horizontal vs vertical splits

Horizontal partitioning separates rows by a key. Vertical partitioning moves wide or rarely read attributes into another table with the same identity. *(p. 27)*

```sql
SELECT Id,ProfileJson INTO AccountDetail
FROM AccountRaw;
CREATE UNIQUE INDEX ix_detail
 ON AccountDetail(Id);
```

**Interpretation:** A balance lookup can skip large profiles. Enforce the one-to-one relationship when deploying this design.

#### sql-122 (#122): Boundary direction

RANGE RIGHT places a boundary value in the partition to its right. RANGE LEFT assigns it to the left. *(p. 27)*

```sql
CREATE PARTITION FUNCTION pf(date)
AS RANGE RIGHT FOR VALUES
 ('20250101','20250201');
SELECT $PARTITION.pf('20250101');
```

**Interpretation:** The result is 2. January starts at midnight on the first and ends just before February.

#### sql-123 (#123): Schemes and filegroups

A partition function defines ranges. A scheme maps those ranges to filegroups where table or index pages are stored. *(p. 27)*

```sql
CREATE PARTITION SCHEME ps AS PARTITION pf
 ALL TO ([PRIMARY]);
CREATE TABLE Daily(d date,n int) ON ps(d);
```

**Interpretation:** Use the preceding function. Azure SQL Database uses PRIMARY for partition placement.

#### sql-124 (#124): Partition elimination

A predicate on the partition key can restrict access to matching partitions during compilation or execution. *(p. 27)*

```sql
SELECT SUM(n) FROM Daily
WHERE d>='20250101' AND d<'20250201';
```

**Interpretation:** Check Actual Partition Count in the plan. Partitioning alone does not speed a query that reads every period.

#### sql-125 (#125): Partition switching

SWITCH reassigns data pages through metadata between compatible structures. The receiving target must be empty. *(p. 27)*

```sql
CREATE TABLE JanStage(d date,n int,
 CHECK(d>='20250101' AND d<'20250201'));
ALTER TABLE Daily SWITCH PARTITION 2
 TO JanStage;
```

**Interpretation:** Match columns, indexes, storage and range constraints. Schema locks can still delay the switch.

#### sql-126 (#126): Sliding windows

Maintain a fixed number of time partitions by splitting an empty future range and merging an emptied historical boundary after archival. *(p. 28)*

```sql
ALTER PARTITION SCHEME ps NEXT USED [PRIMARY];
ALTER PARTITION FUNCTION pf()
 SPLIT RANGE ('20250301');
```

**Interpretation:** After switching January out, merge its lower boundary only if both adjacent ranges are empty. Check all objects using pf.

#### sql-127 (#127): Index alignment

Aligned indexes use matching partition boundaries. Non-aligned indexes can enforce different global keys but complicate partition operations. *(p. 28)*

```sql
CREATE UNIQUE INDEX ix_day ON Daily(d,n)
 ON ps(d);
```

**Interpretation:** The unique aligned key includes d. This enforces uniqueness of the pair, not globally unique n.

#### sql-128 (#128): Shard routing

Range routing preserves locality. Hash routing spreads keys. Directory routing maps tenants explicitly to shards for flexible placement. *(p. 28)*

```python
routes = {7: "east", 8: "west"}
shard = routes[7]
bucket = 107 % 16
```

**Interpretation:** Keep logical buckets stable when adding servers. A direct change to the modulus moves many keys.

#### sql-129 (#129): Online rebalancing

Move a shard by copying a consistent snapshot, replaying later changes and switching write ownership at a known boundary. *(p. 28)*

```text
s = snapshot_with_position(source)
copy_to_target(s)
fence_old_writer()
replay_through(final_position)
verify_then_publish_route(new_epoch)
```

**Interpretation:** Reject writes using stale routing epochs. Keep the old copy until reconciliation and rollback planning are complete.

#### sql-130 (#130): Scale up vs scale out

Scaling up increases resources per node. Scaling out distributes work across replicas or independent shards. *(p. 28)*

```text
if read_only and tolerates_lag:
    return replica.query(sql)
return primary.query(sql)
```

**Interpretation:** Replicas relieve eligible reads. They do not divide primary write ownership. Measure the actual bottleneck first.

### Interview Drills

- **`sql-13-q1` (p. 27):** Which partition contains midnight on February 1 in example 122?
  - **Answer:** It is partition 3. RANGE RIGHT includes the boundary in the next period. Test the instant before, at and after each boundary.
- **`sql-13-q2` (p. 28):** Why can one very large tenant defeat tenant-based hashing?
  - **Answer:** A tenant key maps all its rows to one shard. Isolate the tenant or split its workload by a second key and account for cross-bucket reads.

### Advanced Case: Hot tenant rebalance

- **Symptom:** A relocation briefly routes writes to two shards.
- **Diagnostic Check:** Log route revision and accepted writer epoch with each mutation.
- **Decision & Trade-off:** Fence stale writers before switching directory ownership. Accept a short write pause if lease handover cannot be proven.
- **Acceptance Test:** A delayed old writer is rejected and the new owner contains every acknowledged request.

## sql-14 — Application integration

Projects: [`project-01`](../projects-and-labs.md#project-01)

### Concepts

#### sql-131 (#131): Connection pools

A driver reuses physical connections for compatible opens. Disposing the logical connection returns it to the pool. *(p. 29)*

```sql
await using var c = new SqlConnection(cs);
await c.OpenAsync();
// Dispose at the end of this scope.
```

**Interpretation:** Keep scopes short. Different connection strings can create separate pools even for the same database.

#### sql-132 (#132): Pool exhaustion

A checkout waits when every pooled connection is busy. Long result consumption, leaks and excess concurrency all increase occupancy. *(p. 29)*

```sql
using var c = new SqlConnection(cs);
var t = Stopwatch.StartNew();
await c.OpenAsync();
Console.WriteLine(t.ElapsedMilliseconds);
```

**Interpretation:** This measures open time including any physical login. Correlate it with active connections and pool waits.

#### sql-133 (#133): Connection vs command timeout

Connection timeout bounds opening a connection. Command timeout governs command execution and network reads according to the driver. *(p. 29)*

```sql
var b = new SqlConnectionStringBuilder(cs);
b.ConnectTimeout = 5;
using var c = new SqlConnection(b.ToString());
using var cmd = c.CreateCommand();
cmd.CommandTimeout = 30;
```

**Interpretation:** Record which operation failed. Increasing the login timeout cannot fix a slow join.

#### sql-134 (#134): Bounded retries

Retry transient failures with increasing delays and jitter. A shared deadline limits the total time and reduces synchronized retry bursts. *(p. 29)*

```python
def read_with_retry():
    for i in range(4):
        try:
            return read_once()
        except TransientError:
            if i == 3:
                raise
            sleep(uniform(0, 0.2 * 2**i))
```

**Interpretation:** Use inside a function with a deadline. An uncertain write must be reconciled before retrying.

#### sql-135 (#135): Idempotent operations

Repeated delivery of one logical request must produce one business effect. A unique request key arbitrates concurrent attempts. *(p. 29)*

```sql
CREATE TABLE Receipt(
 RequestId uniqueidentifier PRIMARY KEY,
 Amount decimal(19,2) NOT NULL,
 ResultId bigint NOT NULL);
```

**Interpretation:** Store the receipt and effect atomically. On conflict compare payloads and return the existing result.

#### sql-136 (#136): ORM and N+1 queries

Lazy loading can issue a child query for each parent. A projection retrieves only the fields required by the caller. *(p. 30)*

```csharp
var rows = await db.Accounts
 .AsNoTracking()
 .Select(a => new { a.Id,
   Count = a.Payments.Count() })
 .ToListAsync();
```

**Interpretation:** Inspect generated SQL and round trips. Eager joins across several collections can multiply rows.

#### sql-137 (#137): Keyset pagination

OFFSET skips earlier rows. Keyset pagination resumes after a saved ordered tuple, avoiding a growing skip cost. *(p. 30)*

```sql
SELECT TOP (50) Id,Ts FROM Pay
WHERE Ts>@ts OR (Ts=@ts AND Id>@id)
ORDER BY Ts,Id;
```

**Interpretation:** Use an index on Ts and Id. Carry both cursor values so tied timestamps do not lose rows.

#### sql-138 (#138): Cache consistency

Cache-aside loads misses on demand. Write-through updates the cache on writes. Simultaneous misses can overwhelm the database. *(p. 30)*

```text
v = cache.get(key)
if v is None:
    v = singleflight(key, load_and_cache)
return v
```

**Interpretation:** Coalesce concurrent loads. Invalidate after commit and version cached values to limit stale refill races.

#### sql-139 (#139): Transaction scope

The scope determines how long changes and locks remain outstanding. Slow remote calls inside the scope extend contention. *(p. 30)*

```sql
BEGIN TRAN;
UPDATE Orders SET State='Ready' WHERE Id=@id;
INSERT Outbox(OrderId) VALUES(@id);
COMMIT;
```

**Interpretation:** Check the update count and roll back on error. A separate publisher can call the remote API after commit.

#### sql-140 (#140): Connection options

ApplicationIntent signals read routing. MARS permits multiple active results. Packet size affects transport. Certificate validation protects endpoint identity. *(p. 30)*

```sql
Encrypt=True;TrustServerCertificate=False;
ApplicationIntent=ReadOnly;
MultipleActiveResultSets=False;
MultiSubnetFailover=True;Packet Size=8000;
```

**Interpretation:** Use failover and read-routing flags only on supported endpoints. Benchmark before changing packet size.

### Interview Drills

- **`sql-14-q1` (p. 29):** A checkout times out after the server commits a payment. What should the client do?
  - **Answer:** Reuse the same request ID. Read the durable receipt or retry through the idempotent endpoint. A fresh ID can cause a second charge.
- **`sql-14-q2` (p. 30):** A feed repeats rows between pages. How would you reproduce it?
  - **Answer:** Insert a row at the front after reading page one. Compare OFFSET with keyset pagination. Use immutable sort fields or a snapshot for stable traversal.

### Advanced Case: Ambiguous commits

- **Symptom:** A payment times out after the server commits.
- **Diagnostic Check:** Disconnect the test client after commit and resend the identical business request.
- **Decision & Trade-off:** Persist the idempotency key, normalized request fingerprint and response with the posting. Reject reuse with a different payload.
- **Acceptance Test:** Both attempts return the same receipt and the ledger changes exactly once.

## sql-15 — Production diagnostics

Projects: [`project-07`](../projects-and-labs.md#project-07)

### Concepts

#### sql-141 (#141): Wait analysis

Wait counters measure time workers spend waiting for resources or scheduling. Interval deltas reveal which waits grew during an incident. *(p. 31)*

```sql
SELECT wait_type,wait_time_ms INTO #w
FROM sys.dm_os_wait_stats;
WAITFOR DELAY '00:00:05';
SELECT TOP (5) s.wait_type,
 s.wait_time_ms-w.wait_time_ms AS delta
FROM sys.dm_os_wait_stats s JOIN #w w
 ON s.wait_type=w.wait_type ORDER BY delta DESC;
```

**Interpretation:** Exclude idle background waits and the sampling delay. Worker time can exceed wall time.

#### sql-142 (#142): PAGEIOLATCH vs PAGELATCH

PAGEIOLATCH waits involve a page undergoing I/O. PAGELATCH waits involve synchronization on a page already in memory. *(p. 31)*

```sql
SELECT wait_type,wait_resource
FROM sys.dm_exec_requests
WHERE wait_type LIKE 'PAGE%LATCH%';
```

**Interpretation:** Repeated waits on one in-memory page suggest a hotspot. For I/O waits check both read volume and storage latency.

#### sql-143 (#143): CXPACKET and CXCONSUMER

Parallel workers synchronize at exchanges. CXCONSUMER reflects consumer waiting. CXPACKET accounts for other exchange work depending on version. *(p. 31)*

```sql
SELECT session_id,exec_context_id,wait_type
FROM sys.dm_os_waiting_tasks
WHERE wait_type LIKE 'CX%';
```

**Interpretation:** Inspect per-worker rows, spills and blocking before changing MAXDOP. Consumer waits are often normal.

#### sql-144 (#144): WRITELOG

A worker is waiting for a transaction log flush. Frequent small commits or slow log storage can raise total wait time. *(p. 31)*

```sql
SELECT file_id,num_of_writes,io_stall_write_ms
FROM sys.dm_io_virtual_file_stats(DB_ID(),NULL)
WHERE file_id IN (SELECT file_id
 FROM sys.database_files WHERE type=1);
```

**Interpretation:** Divide interval stall milliseconds by interval writes. Compare flush frequency with the transaction rate.

#### sql-145 (#145): RESOURCE_SEMAPHORE

A query waits for workspace memory to execute, often because competing requests hold large grants. *(p. 31)*

```sql
SELECT session_id,requested_memory_kb,
 wait_time_ms FROM sys.dm_exec_query_memory_grants
WHERE grant_time IS NULL;
```

**Interpretation:** Inspect large active holders too. Correct estimates and reduce unnecessary sorts before adding memory.

#### sql-146 (#146): SOS_SCHEDULER_YIELD

A worker voluntarily yields after consuming CPU and waits to run again. High counts often accompany CPU-intensive work. *(p. 32)*

```sql
SELECT TOP (5) total_worker_time,
 execution_count,plan_handle
FROM sys.dm_exec_query_stats
ORDER BY total_worker_time DESC;
```

**Interpretation:** Cached totals favor older plans. Sample deltas and check runnable queues during the slowdown.

#### sql-147 (#147): ASYNC_NETWORK_IO

SQL Server is waiting while sending results to a client. The reader may be processing rows slowly or the network may be constrained. *(p. 32)*

```sql
SELECT session_id,row_count,wait_time
FROM sys.dm_exec_requests
WHERE wait_type='ASYNC_NETWORK_IO';
```

**Interpretation:** Compare streaming directly to a sink with per-row API calls. Return fewer columns and rows where possible.

#### sql-148 (#148): DMVs and DMFs

Dynamic management views expose engine state. Dynamic management functions accept arguments such as a handle to retrieve related details. *(p. 32)*

```sql
SELECT r.session_id,r.wait_type,t.text
FROM sys.dm_exec_requests r
CROSS APPLY sys.dm_exec_sql_text(
 r.sql_handle) t WHERE r.session_id<>@@SPID;
```

**Interpretation:** This returns batch text. Use statement offsets for the current statement and redact sensitive literals.

#### sql-149 (#149): Extended Events

An event session collects selected engine events into targets. The SQL Server system_health session normally captures deadlock reports. *(p. 32)*

```sql
SELECT CAST(t.target_data AS xml)
FROM sys.dm_xe_sessions s
JOIN sys.dm_xe_session_targets t
 ON t.event_session_address=s.address
WHERE s.name='system_health'
 AND t.target_name='ring_buffer';
```

**Interpretation:** Find xml_deadlock_report in the XML. The ring buffer can roll over. Use the event file for longer history.

#### sql-150 (#150): Azure Monitor and Query Store

Azure Monitor tracks resource trends. Query Store groups execution metrics by plan and time interval for database-level attribution. *(p. 32)*

```sql
SELECT plan_id,runtime_stats_interval_id,
 avg_duration/1000.0 AS avg_ms
FROM sys.query_store_runtime_stats
WHERE plan_id=@plan ORDER BY 2 DESC;
```

**Interpretation:** Match intervals to deployment time in UTC. Weight averages by execution count when combining rows.

### Interview Drills

- **`sql-15-q1` (p. 31):** Can five seconds of elapsed time produce 40 seconds of waits?
  - **Answer:** Yes. Eight workers can each wait for five seconds concurrently. Relate worker wait totals to request latency, concurrency and completed work.
- **`sql-15-q2` (p. 32):** The application reports 12 seconds but Query Store shows 100 ms. What is missing?
  - **Answer:** Time pool checkout, retries, application queueing, network transfer and result processing separately. Verify that both measurements refer to the same call.

### Advanced Case: Client backpressure

- **Symptom:** SQL shows network waits even on a low-latency link.
- **Diagnostic Check:** Compare streaming rows to a null sink against the real client processing each row serially.
- **Decision & Trade-off:** Batch client work and reduce result width. Keep bounded buffering so slow consumers cannot exhaust memory.
- **Acceptance Test:** Measure time to first and last row and client memory for the same result.

## sql-16 — Availability and recovery

Projects: [`project-08`](../projects-and-labs.md#project-08)

### Concepts

#### sql-151 (#151): RPO and RTO

RPO bounds tolerable lost history. RTO bounds downtime until service is usable. Express both as measurable time targets. *(p. 33)*

```sql
SELECT DATEDIFF(second,@last_recovered,
 @failure) AS lost_seconds,
 DATEDIFF(second,@failure,@service_ok)
 AS outage_seconds;
```

**Interpretation:** Compare with agreed limits. Confirm recovered transaction identifiers in addition to timestamps.

#### sql-152 (#152): Availability groups

An AG replicates selected databases from a primary to secondary replicas. A listener gives clients a stable connection name across role changes. *(p. 33)*

```sql
SELECT database_id,is_primary_replica,
 synchronization_state_desc,redo_queue_size
FROM sys.dm_hadr_database_replica_states;
```

**Interpretation:** A synchronized replica can still have redo work pending. Check the queue when estimating recovery time.

#### sql-153 (#153): Failover cluster instance

An FCI moves a SQL Server instance between cluster nodes using shared storage. Quorum determines which cluster members can remain online. *(p. 33)*

```sql
SELECT SERVERPROPERTY('IsClustered'),
 SERVERPROPERTY('ComputerNamePhysicalNetBIOS');
```

**Interpretation:** Record the physical node before and after a drill. Shared storage needs its own resilience strategy.

#### sql-154 (#154): Synchronous vs asynchronous commit

Synchronous commit waits for required secondary log hardening. Asynchronous commit permits primary acknowledgement before remote persistence. *(p. 33)*

```sql
SELECT replica_server_name,
 availability_mode_desc,failover_mode_desc
FROM sys.availability_replicas;
```

**Interpretation:** Hardening differs from redo. A readable secondary can be behind even after a durable synchronous commit.

#### sql-155 (#155): Zone redundancy

Replicas or redundant storage span availability zones within one region to reduce exposure to a zone outage. *(p. 33)*

```bash
az sql db show -g rg -s srv -n app \
  --query zoneRedundant
```

**Interpretation:** Confirm region and tier support. A zone-resilient database still depends on reachable applications and DNS.

#### sql-156 (#156): Active geo-replication

Azure SQL Database asynchronously copies changes to readable secondaries in other regions. Unplanned promotion can lose recent commits. *(p. 34)*

```sql
SELECT partner_server,replication_lag_sec
FROM sys.dm_geo_replication_link_status;
```

**Interpretation:** Track lag over time. A last observed lag of zero does not guarantee lossless forced failover.

#### sql-157 (#157): Failover groups

A failover group manages regional promotion for associated databases and provides stable listener names for clients. *(p. 34)*

```bash
az sql failover-group show \
  -g rg -s srv -n financefg \
  --query readWriteEndpoint
```

**Interpretation:** Test reconnection through the listener. Reconcile in-flight work separately after a connection breaks.

#### sql-158 (#158): Backup chains

A full backup provides a base. A differential contains changes since its base. Log backups replay later changes in sequence. *(p. 34)*

```sql
SELECT TOP (10) type,backup_finish_date,
 first_lsn,last_lsn FROM msdb.dbo.backupset
WHERE database_name=DB_NAME()
ORDER BY backup_finish_date DESC;
```

**Interpretation:** D, I and L denote full, differential and log. Prove the chain by restoring a separate copy.

#### sql-159 (#159): PITR and long-term retention

Point-in-time restore reconstructs a database within a recovery window. Long-term retention keeps selected backups for extended history. *(p. 34)*

```bash
az sql db restore -g rg -s srv -n app \
  --dest-name app_recovered \
  --time "2026-12-19T08:00:00Z"
```

**Interpretation:** Replace the timestamp with an available restore point. A restore creates a billable copy. Validate before cutover.

#### sql-160 (#160): Recovery drills

A drill rehearses promotion, client recovery, reconciliation and controlled failback. It measures service readiness beyond database connectivity. *(p. 34)*

```text
start_clock()
promote_test_replica()
reconnect_via_listener()
verify_read_write_and_balances()
record_elapsed_and_missing_ids()
```

**Interpretation:** Before failback, resynchronize the previous primary and make sure only one site owns writes.

### Interview Drills

- **`sql-16-q1` (p. 33):** A team requires zero data loss across zones. What must the design establish?
  - **Answer:** Define the failure scope, confirm synchronous durability for acknowledged writes and test failover. Independently test application reconnect and retry behaviour.
- **`sql-16-q2` (p. 34):** A release corrupts records in both regions. Should you promote the secondary?
  - **Answer:** Replication can copy logical mistakes. Restore an isolated pre-release point, identify affected records and reconcile valid later activity.

### Advanced Case: Recovery point validation

- **Symptom:** A replica is online but the last confirmed transfers are absent.
- **Diagnostic Check:** Compare the last durable business sequence at each site with the external acknowledgement ledger.
- **Decision & Trade-off:** Fence the old writer and reconcile missing requests against receipts before reopening. Do not use DNS readiness as proof of recovery.
- **Acceptance Test:** Measure missing committed IDs and total elapsed time until a verified write succeeds.

## sql-17 — Security and governance

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### sql-161 (#161): Authentication

SQL logins use database credentials. Windows uses integrated identity. Microsoft Entra supplies tokens, including tokens for Azure managed identities. *(p. 35)*

```sql
Server=tcp:srv.database.windows.net,1433;
Database=app;Encrypt=True;
Authentication=Active Directory Managed Identity;
```

**Interpretation:** The managed identity must be available to the host and mapped to a principal with appropriate database rights.

#### sql-162 (#162): Least privilege

Roles bundle permissions. Ownership chaining can allow a stored procedure to access objects with the same owner without direct grants to callers. *(p. 35)*

```sql
CREATE ROLE report_reader;
GRANT SELECT ON OBJECT::dbo.Pay
 TO report_reader;
ALTER ROLE report_reader ADD MEMBER analyst;
```

**Interpretation:** Prefer a restricted view when only a subset of columns is needed. Dynamic SQL can change permission checks.

#### sql-163 (#163): Transparent Data Encryption

TDE encrypts database files and associated backups at rest. Authorized queries still see readable data. *(p. 35)*

```sql
SELECT name,is_encrypted FROM sys.databases
WHERE database_id=DB_ID();
```

**Interpretation:** On self-managed SQL Server protect the required certificate and key backups. Prove recovery on a separate server.

#### sql-164 (#164): Always Encrypted

A supported client driver encrypts parameters and decrypts protected columns. Secure enclaves allow additional operations in a protected environment. *(p. 35)*

```sql
SELECT name,encryption_type_desc
FROM sys.columns WHERE object_id=
 OBJECT_ID('dbo.Customer')
 AND encryption_type IS NOT NULL;
```

**Interpretation:** Verify driver support, parameter types and key access. Deterministic encryption reveals repeated values.

#### sql-165 (#165): Row-Level Security

A security policy applies a predicate to rows. Filter predicates control visibility. Block predicates prevent disallowed writes. *(p. 35)*

```sql
CREATE SECURITY POLICY dbo.TenantPolicy
 ADD FILTER PREDICATE dbo.canRead(TenantId)
 ON dbo.Invoice WITH (STATE=ON);
```

**Interpretation:** Requires a trusted inline predicate function. Test reads and writes for two tenants, including pooled connection reuse.

#### sql-166 (#166): Dynamic Data Masking

Masking changes values displayed to users without UNMASK authority while preserving original storage. *(p. 36)*

```sql
CREATE TABLE Contact(
 Id int PRIMARY KEY,
 Email varchar(120) MASKED WITH
 (FUNCTION='email()'));
```

**Interpretation:** A restricted user sees a masked address. Restrict underlying query access too because predicates can reveal information.

#### sql-167 (#167): Safe dynamic SQL

Parameters keep data separate from statement syntax. For dynamic identifiers validate against an allowlist and apply QUOTENAME. *(p. 36)*

```sql
EXEC sys.sp_executesql
 N'SELECT Id FROM Pay WHERE AccountId=@a',
 N'@a int',@a=7;
```

**Interpretation:** Never concatenate untrusted values. Parameterize with matching types to preserve index access.

#### sql-168 (#168): Database auditing

Audit specifications select actions to record, such as role changes or access to sensitive tables. An audit target retains the evidence. *(p. 36)*

```sql
SELECT name,is_state_enabled
FROM sys.database_audit_specifications;
```

**Interpretation:** An enabled specification alone does not prove delivery. Generate an approved test event and verify its arrival.

#### sql-169 (#169): Private connectivity

A private endpoint assigns a private address to the service in a virtual network. Private DNS resolves the normal SQL hostname to that address. *(p. 36)*

```bash
Resolve-DnsName srv.database.windows.net
Test-NetConnection srv.database.windows.net -Port 1433
```

**Interpretation:** Check resolution from the app network and review public access separately. A TCP test is not a login test.

#### sql-170 (#170): Governance and retention

Classifications identify sensitive fields. Lineage traces copies. Retention and segregation of duties control lifecycle decisions and approval. *(p. 36)*

```sql
SELECT OBJECT_NAME(major_id) AS table_name,
 COL_NAME(major_id,minor_id) AS col,label
FROM sys.sensitivity_classifications;
```

**Interpretation:** Review downstream extracts and legal holds before applying a deletion policy. Labels alone enforce no retention.

### Interview Drills

- **`sql-17-q1` (p. 35):** Which control stops a database reader seeing a sensitive value in clear text?
  - **Answer:** Clarify the threat. TDE protects storage. Restrict query permissions and consider Always Encrypted where decryption keys must remain outside the database.
- **`sql-17-q2` (p. 36):** A private connection works from the app. Is public access disabled?
  - **Answer:** That test verifies one route. Independently inspect public network access, firewall exceptions, DNS resolution and the approved connection policy.

### Advanced Case: Pooled tenant context

- **Symptom:** A reused connection returns another tenant's records.
- **Diagnostic Check:** Alternate tenants through a one-connection pool and inspect principal and session context at checkout.
- **Decision & Trade-off:** Set and validate trusted tenant context for each logical use. Fail closed on missing context and restrict write predicates too.
- **Acceptance Test:** Cross-tenant reads and writes fail for alternating callers and a missing context.

## sql-18 — Data integration

Projects: [`project-02`](../projects-and-labs.md#project-02), [`project-04`](../projects-and-labs.md#project-04)

### Concepts

#### sql-171 (#171): Change Data Capture

CDC reads logged changes into capture tables. LSN intervals let consumers retrieve ordered inserts, updates and deletes. *(p. 37)*

```sql
DECLARE @lo binary(10)=
 sys.fn_cdc_increment_lsn(@last);
SELECT * FROM cdc.fn_cdc_get_all_changes_dbo_Pay(
 @lo,sys.fn_cdc_get_max_lsn(),'all');
```

**Interpretation:** Requires capture instance dbo_Pay. Check the retained minimum LSN before reading. Save the upper bound only after success.

#### sql-172 (#172): Change Tracking vs CDC

Change Tracking records changed keys and operations since a version. CDC preserves row-level changes when intermediate values matter. *(p. 37)*

```sql
SELECT c.Id,c.SYS_CHANGE_OPERATION,p.Amount
FROM CHANGETABLE(CHANGES dbo.Pay,@v) c
LEFT JOIN Pay p ON p.Id=c.Id;
```

**Interpretation:** The left join keeps deleted keys. Validate the minimum valid version and use a consistent synchronization snapshot.

#### sql-173 (#173): ETL vs ELT

ETL transforms before loading the destination. ELT lands source data first and transforms using destination compute. *(p. 37)*

```sql
INSERT INTO CleanPay(Id,Amount)
SELECT Id,TRY_CONVERT(decimal(19,2),RawAmt)
FROM Landing WHERE TRY_CONVERT(
 decimal(19,2),RawAmt) IS NOT NULL;
```

**Interpretation:** This is ELT. Capture rejected rows separately so failed conversions can be corrected and replayed.

#### sql-174 (#174): ADF copy throughput

A Copy activity coordinates reads and writes through an integration runtime. Source partitioning supplies parallel work and sink batches control write size. *(p. 37)*

```json
{"parallelCopies": 4,
 "source": {"type": "AzureSqlSource",
            "partitionOption": "DynamicRange"},
 "sink": {"type": "AzureSqlSink",
          "writeBatchSize": 10000}}
```

**Interpretation:** Supply datasets and a suitable partition column. Compare source CPU and sink log utilization as concurrency rises.

#### sql-175 (#175): Spark JDBC tuning

Spark partitions JDBC reads across connections. Fetch size controls read buffering. Batch size controls grouped writes. Pushdown reduces transferred data. *(p. 37)*

```python
df = spark.read.jdbc(url, "dbo.Pay",
 column="Id", lowerBound=1,
 upperBound=1000000, numPartitions=4,
 properties=props)
```

**Interpretation:** Bounds determine stride, not a row filter. Limit write partitions too so Spark cannot overload the database.

#### sql-176 (#176): Concurrent upserts

An upsert changes an existing row or inserts a missing one. Staging deduplicates the source before MERGE or separate statements. *(p. 38)*

```sql
BEGIN TRAN;
UPDATE Account WITH(UPDLOCK,SERIALIZABLE)
 SET Bal=@b WHERE Id=@id;
IF @@ROWCOUNT=0
 INSERT Account(Id,Bal) VALUES(@id,@b);
COMMIT;
```

**Interpretation:** Keep a unique key and add error handling from 100. Test two sessions racing for the same absent key.

#### sql-177 (#177): Reconciliation

Compare source and target over the same cutoff. Counts and totals catch broad discrepancies. Key-level checks locate individual differences. *(p. 38)*

```sql
SELECT Id,Amount FROM SourcePay
EXCEPT
SELECT Id,Amount FROM TargetPay;
```

**Interpretation:** Reverse the query to find extra rows. EXCEPT removes duplicates, so compare multiplicities separately.

#### sql-178 (#178): Expand and contract

Add a compatible field, make both application versions work, backfill in batches, switch reads and retire the old field later. *(p. 38)*

```sql
ALTER TABLE Customer ADD NewCode varchar(40);
UPDATE TOP (1000) Customer SET NewCode=Code
WHERE NewCode IS NULL AND Code IS NOT NULL;
```

**Interpretation:** Deploy dual writes before backfill. Verify parity and drain older clients before dropping anything.

#### sql-179 (#179): DACPAC and schema drift

A DACPAC models desired schema. SqlPackage compares it with a target. Drift is a divergence from the registered or expected baseline. *(p. 38)*

```sql
sqlpackage /Action:DeployReport \
 /SourceFile:app.dacpac \
 "/TargetConnectionString:$DB" \
 /OutputPath:plan.xml
```

**Interpretation:** Review table rebuilds and data-loss warnings in CI. A report generates a plan without applying the change.

#### sql-180 (#180): Online migration

Copy a consistent snapshot while writes continue. Replay later changes, pause source writes briefly and cut over at a verified position. *(p. 38)*

```text
snapshot, pos = consistent_export()
load(snapshot)
stream_from(pos)
fence_source_writes()
drain_and_verify(final_pos)
switch_clients()
```

**Interpretation:** After target writes begin, fallback requires reverse replication or another way to preserve new changes.

### Interview Drills

- **`sql-18-q1` (p. 37):** An incremental reader was offline longer than CDC retention. Can it resume?
  - **Answer:** Compare its next LSN with the retained minimum. Rebuild from a consistent baseline if the required interval is missing. Do not silently skip the gap.
- **`sql-18-q2` (p. 38):** A backfill finishes but old clients are still writing. Can you remove the old column?
  - **Answer:** Keep compatibility until every writer has migrated. Reconcile changes since the backfill and test rollback with the older client version.

### Advanced Case: Change feed retention gap

- **Symptom:** A consumer resumes after its stored LSN has expired.
- **Diagnostic Check:** Compare the next required position to the minimum retained LSN for each capture instance.
- **Decision & Trade-off:** Re-seed from a consistent snapshot with a known replay boundary. Skipping to the minimum silently discards changes.
- **Acceptance Test:** Compare keys, deletes and versions at the same high-water mark after catch-up.

## sql-19 — Distributed systems

Projects: [`project-01`](../projects-and-labs.md#project-01)

### Concepts

#### sql-181 (#181): CAP theorem

During a network partition a replicated service cannot guarantee both linearizable consistency and a successful response at every nonfailed node. *(p. 39)*

```text
if not can_reach_quorum():
    reject_write()
else:
    commit_via_consensus(change)
```

**Interpretation:** This choice sacrifices write availability on an isolated minority to prevent conflicting decisions.

#### sql-182 (#182): PACELC

During a partition consider availability versus consistency. Otherwise consider latency versus consistency, especially across distant regions. *(p. 39)*

```text
if requires_latest:
    return linearizable_read(key)
return local_replica.read(key)
```

**Interpretation:** Measure both cross-region latency and the tolerance for stale reads. A ledger and a catalog may choose differently.

#### sql-183 (#183): Consistency guarantees

Linearizable reads respect completed writes. Eventual consistency converges after updates stop. Session guarantees can preserve read-your-writes for one caller. *(p. 39)*

```text
token = write_and_get_position(change)
if replica.applied_position < token:
    return primary.read(key)
return replica.read(key)
```

**Interpretation:** Positions must be comparable in the same replication stream. This protects one session from reading behind its write.

#### sql-184 (#184): Consensus and quorums

A consensus protocol orders decisions across replicas. A leader coordinates work and overlapping majorities help preserve committed decisions across elections. *(p. 39)*

```python
nodes = 5
majority = nodes // 2 + 1
print(majority, nodes - majority)
```

**Interpretation:** Five voters need three for a majority and tolerate two unavailable voters. Arithmetic alone does not implement consensus.

#### sql-185 (#185): Two-phase commit

A coordinator asks participants to prepare, then records a durable commit or abort decision. Prepared participants can block if the decision is unavailable. *(p. 39)*

```text
votes = prepare_all(tx)
decision = commit_if_all_yes(votes)
persist_decision(tx, decision)
notify_until_acknowledged(tx, decision)
```

**Interpretation:** After a crash, recover the recorded decision. A prepared participant cannot simply assume abort on timeout.

#### sql-186 (#186): Sagas

A saga coordinates local transactions with compensating actions. An orchestrator directs steps or services react to events through choreography. *(p. 40)*

```text
hold = reserve(order)
result = charge_once(order.id)
if result == DECLINED:
    release_once(hold)
```

**Interpretation:** A timeout is an unknown outcome. Query payment status before releasing stock or charging again.

#### sql-187 (#187): Transactional outbox

A service records a business change and an event in one local transaction. A publisher later delivers committed events. *(p. 40)*

```sql
BEGIN TRAN;
UPDATE Orders SET State='Paid'
 OUTPUT inserted.Id INTO Outbox(OrderId)
 WHERE Id=@id AND State='Pending';
COMMIT;
```

**Interpretation:** Only a changed row emits an event. A crash after publication can cause redelivery, so deduplicate event IDs.

#### sql-188 (#188): CQRS and event sourcing

CQRS separates command and query models. Event sourcing keeps events as the authority and rebuilds state by replay. Either pattern can stand alone. *(p. 40)*

```sql
SELECT AccountId,SUM(Delta) AS Balance
FROM LedgerEvent WHERE Seq<=@version
GROUP BY AccountId;
```

**Interpretation:** This projection works for additive events. Maintain an applied version so readers can detect projection lag.

#### sql-189 (#189): Exactly-once effects

A consumer can turn repeated delivery into one durable business change by recording the event key in the same transaction as the change. *(p. 40)*

```sql
SET XACT_ABORT ON;
BEGIN TRAN;
INSERT Processed(EventId) VALUES(@event);
UPDATE Account SET Bal=Bal+@x WHERE Id=@id;
IF @@ROWCOUNT<>1 THROW 50001,'Missing',1;
COMMIT;
```

**Interpretation:** Require a unique EventId. Acknowledge only after commit or confirmation that the same event already committed.

#### sql-190 (#190): Distributed cache races

A delayed replica read can repopulate stale data after a cache invalidation. A monotonic version fence rejects older updates. *(p. 40)*

```text
on_commit(key, v):
    advance_fence_and_evict(key, v)
on_fill(key, row):
    atomic_put_if_current(key, row.version, row)
```

**Interpretation:** Keep the fence beyond eviction and compare versions atomically. Use an authoritative read for strict correctness.

### Interview Drills

- **`sql-19-q1` (p. 39):** A five-node cluster splits into groups of three and two. Who can accept consensus writes?
  - **Answer:** Only the group of three can form a majority, assuming it elects a valid leader. The smaller group may offer explicitly stale reads if the design permits.
- **`sql-19-q2` (p. 40):** The publisher sends an event then crashes before marking it sent. What happens?
  - **Answer:** Expect redelivery. A consumer must record its event ID atomically with the local effect. For external effects use the provider's idempotency support.

### Advanced Case: Outbox ordering

- **Symptom:** Two publishers deliver revision 9 before revision 8.
- **Diagnostic Check:** Replay the two events in reverse and inspect the consumer's per-entity version.
- **Decision & Trade-off:** For full state events reject older versions. For deltas buffer gaps and request missing predecessors.
- **Acceptance Test:** Reversed and duplicated delivery yields the same state as ordered delivery.

## sql-20 — Architecture interviews

### Concepts

#### sql-191 (#191): Payments at 50,000 requests/s

A payment service must distinguish unique transfers from retries. Partition independent work and preserve atomic ledger posting for each accepted request. *(p. 41)*

```text
with transaction():
    claim_unique(client, request_id, payload)
    post_balanced_entries(transfer)
    save_result_and_outbox()
```

**Interpretation:** At 20 ms average service time, 50,000 requests/s implies about 1,000 in flight. Load-test tail latency and retry bursts.

#### sql-192 (#192): Flash-sale inventory

A conditional update combines the availability check with the reservation. It avoids the race between separate reads and writes. *(p. 41)*

```sql
UPDATE Stock SET Qty=Qty-@n
WHERE Sku=@sku AND @n>0 AND Qty>=@n;
IF @@ROWCOUNT=0 THROW 50002,'Unavailable',1;
```

**Interpretation:** Require a unique SKU. Record a unique reservation in the same transaction and expire it exactly once.

#### sql-193 (#193): SaaS with 100,000 tenants

A catalog routes each tenant to a shared or dedicated database. Isolation, restore needs and noisy neighbours drive placement. *(p. 41)*

```sql
SELECT DatabaseName,RouteEpoch
FROM TenantRoute WHERE TenantId=@tenant;
```

**Interpretation:** Resolve the tenant from authenticated context. Reject stale route epochs when moving a large tenant to its own database.

#### sql-194 (#194): Double-entry ledger

Every posted journal balances signed debits and credits per currency. Corrections append reversing entries to preserve history. *(p. 41)*

```sql
SELECT JournalId,Currency FROM Entry
GROUP BY JournalId,Currency
HAVING SUM(SignedAmount)<>0 OR COUNT(*)<2;
```

**Interpretation:** Expect zero rows. Enforce balance inside the posting transaction and restrict edits to posted journals.

#### sql-195 (#195): Real-time fraud screening

A velocity feature measures recent activity for an account. A decision service combines it with other signals before authorizing a payment. *(p. 41)*

```sql
SELECT COUNT_BIG(*) AS recent FROM Pay
WHERE AccountId=@a AND Ts<@event
 AND Ts>=DATEADD(minute,-5,@event);
```

**Interpretation:** Index AccountId and Ts. At high throughput use deduplicated streaming state and define what happens when features are stale.

#### sql-196 (#196): Analytics at 10 TB per day

Land immutable change batches in object storage, validate and deduplicate them, then publish aggregates to a warehouse or reporting layer. *(p. 42)*

```sql
SELECT BatchId,COUNT(*) AS n,SUM(Amount)
FROM bronze.pay GROUP BY BatchId;
```

**Interpretation:** 10 decimal TB per day averages about 116 MB/s. Size for peaks, replay, compression and transformation overhead.

#### sql-197 (#197): From 100 ms to 30 seconds

A regression is a measurable slowdown against comparable traffic. Correlate deployment timing with plans, blocking, resource limits and client latency. *(p. 42)*

```sql
SELECT p.plan_id,r.runtime_stats_interval_id,
 r.avg_duration/1000.0 AS ms
FROM sys.query_store_plan p JOIN
 sys.query_store_runtime_stats r
 ON p.plan_id=r.plan_id WHERE p.query_id=@q;
```

**Interpretation:** A 300-fold rise warrants comparing equal parameters and load. If database time is unchanged, examine application waits.

#### sql-198 (#198): Online migration of 50 TB

A seed copy plus continuous change replay reduces the write outage. Catch-up succeeds only if sustained replay exceeds incoming changes. *(p. 42)*

```python
seed_hours = 50e12 / 500e6 / 3600
drain_hours = 2e12 / (300e6-200e6) / 3600
print(round(seed_hours,1), round(drain_hours,1))
```

**Interpretation:** Ideal figures are 27.8 and 5.6 hours for these decimal rates. Add validation, retries and a rehearsed cutover.

#### sql-199 (#199): From 1,000 to 100 million users

Scale from measured demand. Registered users determine storage differently from concurrent users, request rates and the active working set. *(p. 42)*

```python
active = 100_000_000 * 0.01
reads_per_sec = active * 6 / 60
print(reads_per_sec * (1 - 0.90))
```

**Interpretation:** With six reads per active user per minute and a 90% cache hit rate, about 10,000 reads/s reach storage.

#### sql-200 (#200): Regional failure and recovery

A resilient design defines who can write, what may be lost and when service can resume. Clients must survive endpoint changes and uncertain commits. *(p. 42)*

```text
fence_previous_writer()
confirm_recovery_point_with_owner()
promote_and_refresh_connections()
reconcile_pending_request_ids()
verify_balances_before_reopening()
```

**Interpretation:** Measure RPO and RTO during a regional drill. Refuse promotion if ownership is uncertain or loss exceeds the approved limit.

### Interview Drills

- **`sql-20-q1` (p. 41):** Which invariant matters most in a payment design interview?
  - **Answer:** Every accepted request maps to one balanced posting. Trace a retry after commit, a failed debit and a duplicate message. Explain which constraint protects each case.
- **`sql-20-q2` (p. 42):** What would make a 50 TB migration plan infeasible despite a fast seed copy?
  - **Answer:** If replay throughput is no greater than the source change rate, lag never drains under continuous load. Increase replay capacity or negotiate a write pause.

### Advanced Case: Ledger reversal design

- **Symptom:** A chargeback overwrites historical entries and breaks earlier statements.
- **Diagnostic Check:** Reconcile by journal, currency and original posting date before and after reversal.
- **Decision & Trade-off:** Append compensating entries linked to the original journal and reject duplicate reversal requests.
- **Acceptance Test:** Every posted journal balances per currency and the original statement still reproduces.
