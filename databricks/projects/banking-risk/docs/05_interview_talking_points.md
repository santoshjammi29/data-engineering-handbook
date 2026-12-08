# Senior Data Engineer Interview Playbook: Banking Risk & ALM

## 60-Second Elevator Pitch
"I architected an enterprise Lakehouse on Azure Databricks for a Tier-1 European bank, unifying Asset & Liability Management (ALM) and Credit Risk Analytics. We engineered a dynamic cash flow simulation engine evaluating millions of mortgage and commercial loan contracts across 6 European Central Bank interest rate shock scenarios using vectorized PyArrow Pandas UDFs over Photon compute. For IFRS 9 Expected Credit Loss, we deployed Lakeflow Declarative Pipelines with strict BCBS 239 data quality gates, and enabled Delta Lake 3.x Deletion Vectors to cut monthly ECL adjustment runtimes from 4.5 hours to 24 minutes. All data assets were governed under Unity Catalog with dynamic row-level security and automated column-level audit lineage."

## Key Defense Questions & Architectural Trade-offs

### Q1: Why not execute cash flow simulations in standard PySpark without Pandas UDFs?
**Answer**: Row-by-row PySpark loops or complex joins generate severe JVM serialization overhead and object allocation pressure when projecting 360 monthly amortizations across millions of contracts. By employing PyArrow Vectorized UDFs (Pandas UDFs), data is processed in contiguous memory blocks using NumPy/C vectorization directly on worker nodes, running 8x to 15x faster with zero JVM garbage collection stalls.

### Q2: How did Deletion Vectors resolve monthly IFRS 9 restatement bottlenecks?
**Answer**: Historically, Delta Lake used Copy-on-Write (CoW). A monthly restatement modifying 2% of loans forced the cluster to rewrite entire 512 MB Parquet files, creating severe I/O bottlenecks and ConcurrentAppendExceptions. Deletion Vectors switch writes to Merge-on-Read (MoR), recording invalidations in roaring bitmap files while leaving existing Parquet files untouched. This reduced merge runtime by 88% and eliminated write lock conflicts.

### Q3: How does Unity Catalog fulfill BCBS 239 requirements?
**Answer**: Principle 3 and Principle 6 of BCBS 239 require absolute data accuracy, integrity, and reconcilability from source contract to supervisory report. Unity Catalog tracks automated runtime lineage in `system.access.table_lineage`, capturing every upstream transformation. Combined with Delta Time Travel (`VERSION AS OF`), auditors can reconstruct the exact balance sheet state for any historical supervisory submission.
