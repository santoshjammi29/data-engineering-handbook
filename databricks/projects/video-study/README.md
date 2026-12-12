# Spark and Databricks · 21 long-form lessons

[Channel](https://www.youtube.com/@DataEngineerWiki/videos) · [Cluster lab](../heavy-spark/README.md) · [Settlement lab](../settlement-lab/README.md) · [All 78 uploads](../settlement-lab/sources.md)

Each guide links the question preview, individual explanations and closing review. Try answering before opening the worked answers. Finish with the practice case and state what evidence would change your decision.

**Choose a route**

- **Heavy Spark jobs** · [Execution](11.md) → [Partitions](19.md) → [Skew](02.md) → [Memory](08.md) → [Tuning](06.md) → [Sizing](01.md) → [Cost](07.md)
- **Reliable pipelines** · [Architecture](14.md) → [Discovery](17.md) → [Transactions](09.md) → [Upserts](05.md) → [Recovery](15.md) → [Orchestration](03.md)
- **Platform design** · [Platform layers](18.md) → [Compute](13.md) → [Permissions](16.md) → [Ownership](10.md) → [Clustering](20.md) → [Migration](21.md) → [Deployment](04.md)
- **Interview** · [Ten connected cases](12.md)

## Video directory

| Lesson | Questions | Opening | Recap |
|---|---:|---|---|
| [01 · Sizing a cluster from stage evidence](01.md) | 7 | [0:56](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=56s) | [11:50](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=710s) |
| [02 · Diagnosing a single slow task](02.md) | 6 | [1:01](https://www.youtube.com/watch?v=z4DnZqdC_3E&t=61s) | [10:53](https://www.youtube.com/watch?v=z4DnZqdC_3E&t=653s) |
| [03 · Lakeflow pipelines and imperative jobs](03.md) | 7 | [1:32](https://www.youtube.com/watch?v=Ug1ywvx5j1w&t=92s) | [11:38](https://www.youtube.com/watch?v=Ug1ywvx5j1w&t=698s) |
| [04 · Deploying jobs through bundles](04.md) | 6 | [1:07](https://www.youtube.com/watch?v=Le8J5AicSs4&t=67s) | [11:09](https://www.youtube.com/watch?v=Le8J5AicSs4&t=669s) |
| [05 · Delta MERGE and write amplification](05.md) | 6 | [1:08](https://www.youtube.com/watch?v=-VuzGY8BvHk&t=68s) | [11:16](https://www.youtube.com/watch?v=-VuzGY8BvHk&t=676s) |
| [06 · Tuning Spark in evidence order](06.md) | 6 | [1:13](https://www.youtube.com/watch?v=43697ifE3zE&t=73s) | [11:13](https://www.youtube.com/watch?v=43697ifE3zE&t=673s) |
| [07 · Pricing a scheduled workload](07.md) | 7 | [1:03](https://www.youtube.com/watch?v=PK0vrcPT2MY&t=63s) | [11:20](https://www.youtube.com/watch?v=PK0vrcPT2MY&t=680s) |
| [08 · Finding the process that ran out of memory](08.md) | 6 | [1:02](https://www.youtube.com/watch?v=CumxIHRt5sw&t=62s) | [11:47](https://www.youtube.com/watch?v=CumxIHRt5sw&t=707s) |
| [09 · Why Delta needs a transaction log](09.md) | 7 | [1:10](https://www.youtube.com/watch?v=GLtWmy1KoqY&t=70s) | [11:27](https://www.youtube.com/watch?v=GLtWmy1KoqY&t=687s) |
| [10 · Managed and external table ownership](10.md) | 7 | [1:12](https://www.youtube.com/watch?v=fT35zzmMI5U&t=72s) | [11:25](https://www.youtube.com/watch?v=fT35zzmMI5U&t=685s) |
| [11 · PySpark execution and hidden cardinality](11.md) | 6 | [1:22](https://www.youtube.com/watch?v=kOCZOoKD4b4&t=82s) | [10:46](https://www.youtube.com/watch?v=kOCZOoKD4b4&t=646s) |
| [12 · Ten interview cases with worked answers](12.md) | 10 | [0:00](https://www.youtube.com/watch?v=PoL1tfXL-Nw&t=0s) | [12:44](https://www.youtube.com/watch?v=PoL1tfXL-Nw&t=764s) |
| [13 · Choosing a compute service](13.md) | 7 | [1:03](https://www.youtube.com/watch?v=Rm_Nd3hZHcY&t=63s) | [11:00](https://www.youtube.com/watch?v=Rm_Nd3hZHcY&t=660s) |
| [14 · Medallion boundaries and replay](14.md) | 6 | [1:14](https://www.youtube.com/watch?v=NIoO7j8gyds&t=74s) | [10:38](https://www.youtube.com/watch?v=NIoO7j8gyds&t=638s) |
| [15 · Time travel and safe restoration](15.md) | 6 | [1:10](https://www.youtube.com/watch?v=uxjd3udTRgM&t=70s) | [9:42](https://www.youtube.com/watch?v=uxjd3udTRgM&t=582s) |
| [16 · Unity Catalog access from root to object](16.md) | 6 | [0:52](https://www.youtube.com/watch?v=fw5TxRxmfBE&t=52s) | [10:27](https://www.youtube.com/watch?v=fw5TxRxmfBE&t=627s) |
| [17 · Auto Loader discovery, schema and restart](17.md) | 6 | [1:05](https://www.youtube.com/watch?v=wKVdAOyzWHQ&t=65s) | [10:49](https://www.youtube.com/watch?v=wKVdAOyzWHQ&t=649s) |
| [18 · The six layers of a Databricks failure](18.md) | 6 | [1:13](https://www.youtube.com/watch?v=yC4NsccYbb4&t=73s) | [10:29](https://www.youtube.com/watch?v=yC4NsccYbb4&t=629s) |
| [19 · How partition counts change through a job](19.md) | 7 | [1:06](https://www.youtube.com/watch?v=HmN0BJffB2k&t=66s) | [12:15](https://www.youtube.com/watch?v=HmN0BJffB2k&t=735s) |
| [20 · Liquid clustering and file skipping](20.md) | 7 | [0:57](https://www.youtube.com/watch?v=QWiEq684An0&t=57s) | [10:53](https://www.youtube.com/watch?v=QWiEq684An0&t=653s) |
| [21 · Liquid clustering versus established layouts](21.md) | 4 | [5:46](https://www.youtube.com/watch?v=sp-5ku4AqtU&t=346s) | [12:53](https://www.youtube.com/watch?v=sp-5ku4AqtU&t=773s) |

## When two lessons seem to disagree

| Question | How to decide |
|---|---|
| Should I add partitions or workers? | For broad spill test smaller partitions. For balanced work with queued tasks test more slots. For a single large ordered group reconsider the algorithm. |
| Does retrying duplicate data? | File discovery, table commit and external delivery each have separate progress records. Test a failure immediately after each commit. |
| Does a visible version guarantee recovery? | A log entry alone cannot supply missing data files or override retention enforcement. Test the target version before promising recovery. |
| Should every table migrate to liquid clustering? | Separate the default for a new table from the economics and dependencies of an existing one. Compare a representative workload and the migration cost. |

## Source and scope

The 12 December 2026 channel snapshot contains 21 long videos and 57 Shorts. These guides cover the long videos using English auto-captions. Times point to spoken sections and can be approximate. The questions are paraphrased. Answers, calculations and practice cases include original engineering interpretation. Visual-only slides were not independently verified. Lesson 12 reconstructs its answer key from the spoken cases. Lesson 21 uses the closing decision exercise as its recap.

### Runtime references

- [Spark SQL tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html)
- [Classic compute](https://learn.microsoft.com/en-us/azure/databricks/compute/configure)
- [Job compute](https://learn.microsoft.com/en-us/azure/databricks/jobs/compute)
- [Pipeline expectations](https://learn.microsoft.com/en-us/azure/databricks/ldp/expectations)
- [Auto Loader evolution](https://learn.microsoft.com/en-us/azure/databricks/ingestion/cloud-object-storage/auto-loader/schema)
- [MERGE matching](https://learn.microsoft.com/en-us/azure/databricks/delta/merge)
- [History and retention](https://learn.microsoft.com/en-us/azure/databricks/delta/history)
- [Clustering](https://learn.microsoft.com/en-us/azure/databricks/delta/clustering)
