# Operating a heavy Spark job

[Cluster creation and sizing](README.md) · [Azure Spark UI guide](https://learn.microsoft.com/en-us/azure/databricks/optimizations/spark-ui-guide/) · [Manage compute](https://learn.microsoft.com/en-us/azure/databricks/compute/clusters-manage)

## Before the first production run

Define the arrival deadline, eligible input snapshot, peak daily volume, expected key distribution, maximum backlog and authoritative control totals. Separate queue, provisioning, execution, retries and publication time in the run record. A 60-minute deadline with 10 minutes to start and 10 minutes to validate leaves 40 minutes for processing and retries.

Use the same code version and snapshot for each comparison. Start with fixed workers. Record the policy, runtime, driver, worker type, Photon setting, task concurrency and Spark configuration. Capture the plan and stage details before compute terminates. Configure approved log delivery and restrict access because query text and exceptions can contain sensitive values.

## Walk the critical path

1. Open the job run timeline. A dependency wait or a slow VM request belongs to a different owner than a slow SQL execution. Follow the chain that actually delays publication.
2. On classic compute open Spark UI → Jobs → the relevant job → Stages. Select the stage attempt that dominates elapsed time. Keep failed attempts separate. Parallel stage times can overlap.
3. Read Input, Shuffle Read, Shuffle Write and the task summary. Compare p50, p75 and max for duration and bytes. Sort the task table to verify whether the **same task** accounts for both maxima. Ignore misleading ratios when the median is zero.
4. In SQL / DataFrame inspect the executed physical plan. Find scan bytes, exchanges, join type, output cardinality and the first operator where work expands. Check whether AQE changed the initial strategy.
5. Correlate executor losses, GC, CPU, network and disk with the same interval. On serverless use available run metrics and query profiles. Classic executor settings and UI screens may be unavailable.

| Evidence | Test next | Verify the change |
|---|---|---|
| High scan bytes for a selective date | Check predicate type, columns read and file statistics. Compare layout on an isolated copy. | Files and bytes skipped, including maintenance cost |
| Thousands of tiny scan tasks | Measure file-open time and compact an eligible Delta copy. | Fewer opens with enough parallel reads |
| Large shuffle write before a join | Project unused columns out, filter early and preaggregate only at a valid grain. | Exchange bytes and output multiplicity |
| Broad spill across reducers | Increase initial shuffle partitions on a controlled run. Then test memory per core. | Post-AQE task sizes, disk spill, elapsed time |
| One reducer reads 80 GB, median 300 MB | Profile hot keys. Check AQE skew handling for an eligible join. | Smaller tail with equivalent results |
| Slow task with ordinary input | Inspect fetch wait, host health, retries and GC. | Tail follows host or data across attempts |
| Executor dies during broadcast | Check expanded build size and join hints. Compare a shuffle join. | Build memory and failed executor count |
| Driver dies after a successful stage | Inspect collect, toPandas, large plans and driver logs. | Bound returned results and recheck driver peak |
| Long output stage | Check final partition collapse, write distribution and commit latency. | Output files, commit time and downstream scan cost |

### Choose the right optimization

- **Scan partitions** come from input splits. A single unsplittable compressed file can serialize the first scan. Repartitioning later helps downstream work only. Change upstream file production if the scan dominates.
- **Shuffle partitions** determine exchange fan-out. On a supported Databricks runtime compare its automatic setting against the measured fixed baseline. On Apache Spark use an integer for spark.sql.shuffle.partitions. Inspect actual task counts after adaptive coalescing.
- **Join skew** can sometimes be split by AQE when relative and absolute thresholds are exceeded. A window requiring one complete ordered group has a different constraint. For a hot aggregation, combine partial sums and counts. For a hot join, replicate only matching small-side rows and salt the facts consistently. Validate duplicates and null keys.
- **Output layout** is separate from current task parallelism. Avoid coalesce(1) on a large result. Compare optimized writes and compaction using the next reader's scan cost.
- **Repeated work** can justify caching a reused intermediate when recomputation is expensive. Measure materialization plus subsequent actions against recomputation. Unpersist after the last consumer. A one-pass pipeline rarely recovers that cost.

## Fixed workers or autoscaling?

Suppose one stage sustains 16 tasks for 20 minutes and the next sustains 200 tasks for 40 minutes. At eight usable slots per worker, test two to 25 workers against the 25-worker fixed baseline. First verify quota and budget for the maximum plus driver. In a separate approved benchmark copy replace num_workers in the lab job with this mapping at the same indentation level.

```yaml
autoscale:
  min_workers: 2
  max_workers: 25
```

Measure the worker timeline against pending tasks. A short burst may finish before additional VMs join. If the starting floor delays every run, increase it or try fixed capacity. Never enable Spark Dynamic Allocation alongside Databricks autoscaling. They can issue competing allocation decisions. For critical deadlines, test an on-demand baseline before evaluating interruptible workers and include lost shuffle recomputation.

Compute the cost from observed billed intervals. A hypothetical fixed run at 25 workers for 60 minutes consumes 1,500 worker-minutes. An ideal instantaneous resize consumes 2 × 20 + 25 × 40 = 1,040 worker-minutes. The 460 difference excludes driver, provisioning, platform rates and retries. Compare actual cost per reconciled run before adopting the change.

## Maintain and recover

| When | Operator action | Decision |
|---|---|---|
| Every run | Check manifest, watermark or source offsets, duplicate keys, reconciliation, end time and cost. | Hold publication on failed controls even if compute succeeded. |
| Daily | Compare input-normalized shuffle, spill, retries, backlog and provisioning latency with similar runs. | Separate growth from a plan regression. |
| Weekly | Inspect VM quota, skew trends, small files, job overlap, idle time and scaling lag. | Benchmark one change against a pinned snapshot. |
| Runtime or dependency change | Clone the job in isolation. Replay representative, peak and malformed inputs. Compare schemas, totals, plans, performance and permissions. | Promote a canary only after the acceptance gates pass. |
| Recovery drill | Simulate worker loss in a test environment or inspect an existing failed attempt. Rehearse replay after sink commit. | Verify one business effect per event and record recovery time. |

**Example release gates.** For a 60-minute SLA require exact financial reconciliation, zero unapproved duplicates, p95 end-to-end under 60 minutes and cost within the agreed budget. Use enough representative runs to estimate p95. With only three trials report all three. An alert when remaining work exceeds time to deadline is more useful than a universal CPU threshold.

### Incident drill

A nightly run grows from 35 to 72 minutes after a release. Startup stays at five minutes. Median shuffle read stays near 300 MB but one task reads 80 GB. Adding workers does nothing. What next?

1. Preserve the failed run ID, source versions, job revision, output version and task attempt. Pause overlapping publication. Determine whether the sink committed.
2. Compare the affected exchange and key counts with the last good run. Check for a new default ID, missing dimension keys or a many-to-many join. A single default key can combine millions of unrelated records.
3. If the key is invalid, quarantine under the agreed contract and reconcile the excluded amount. If valid, select a join or aggregation strategy from the table above. Repeat on the same snapshot.
4. Roll back code and compute settings together if the canary fails. A runtime rollback does not undo table writes. Verify reader compatibility, streaming state compatibility and retained source data before resuming. Never clear a production checkpoint as a routine fix.
5. Replay only missing effects using [the Delta replay exercise](../settlement-lab/replay.sql). Check downstream aggregates and obtain reconciliation before reopening publication.

Further drills · [OOM triage](../../../pyspark/reference/runbooks/01_driver_and_executor_oom_triage.md) · [Spill](../../../pyspark/reference/runbooks/02_shuffle_spill_and_partition_sizing.md) · [Salting](../../../pyspark/reference/runbooks/03_data_skew_and_two_phase_salting.md) · [State recovery](../../reference/runbooks/03_streaming_checkpoint_and_rocksdb_state_corruption.md)
