# Spark clusters for heavy workloads on Azure Databricks

**DataEngineerWiki** · [21 long videos, 136 worked questions and 21 recaps](../video-study/README.md)

[Create compute](#create-compute) · [Size a stage](#size-a-stage) · [Tune a real plan](#tune-a-real-plan) · [Operate the job](operations.md) · [Video chapters](#video-chapters)

**A nightly settlement job has 400 cores. Half sit idle while tasks spill to disk. How can both be true?** A stage with 200 tasks can use at most 200 one-CPU slots at once. Each task still reads an average of 4 GB from an 800 GB shuffle. Idle cores on other machines cannot lend memory to a running task. First change the size of the work units, then measure how many machines the deadline requires.

This guide uses a large paper exercise and a separate small runnable experiment. The bundle starts two workers only when run. None of the large configurations below are deployment defaults.

## Create compute

### 1. Choose the operating model

| Workload | First candidate | What to verify |
|---|---|---|
| Scheduled batch with supported dependencies | Serverless jobs | Runtime features, networking, observability and cost per completed batch |
| Need specific VM memory, local disk or reproducible worker counts | Classic jobs compute | Policy, regional quota, boot time, disk and runtime |
| Interactive diagnosis | Isolated development compute with auto-termination | Avoid other notebooks distorting the benchmark |
| Continuous stateful stream | Evaluate Lakeflow enhanced autoscaling or measured fixed capacity | State movement, recovery time and backlog. Classic scale-down can be limited. |

On standalone Spark, a cluster manager such as Kubernetes or YARN allocates executors for an application. On multi-node classic Azure Databricks, the platform provisions a driver and one executor per worker. The runtime manages the Spark session. Do not create a second SparkContext in a notebook.

```mermaid
flowchart TD
    J[Job run] --> P{Policy and capacity}
    P -->|Approved| D[Driver and scheduler]
    P -->|Unavailable| E[Compute event log]
    D --> W1[Worker 1 executor]
    D --> W2[Worker 2 executor]
    W1 <-->|Shuffle blocks| W2
    W1 --> T[Delta output]
    W2 --> T
    D --> L[Run and stage metrics]
```

The scheduler sends tasks to executors. Workers read storage directly and exchange intermediate blocks. The driver plans work, tracks results and coordinates commits. A large collect can exhaust the driver even with many workers. A large hash table or sorted group can exhaust one executor while the driver is healthy.

### 2. Provision a bounded benchmark

**Workspace route.** In Jobs & Pipelines create a job, add a notebook task using [compare.py](compare.py) imported as a Databricks notebook, and choose new classic jobs compute. Select an approved policy, supported LTS runtime, standard access mode, Photon and two fixed workers. Use an allowed general-purpose Azure VM for the first run. Set a 30-minute job timeout and zero task retries for diagnosis. Save without scheduling. Confirm who pays for the run and which identity runs it.

**Version-controlled route.** [databricks.yml](databricks.yml) is a standalone development bundle outside the parent bundle's resource includes. Run from this directory with a configured Databricks CLI profile. Check that the workspace policy allows these node types, access mode, runtime and worker count. The policy and runtime have no invented fallback IDs.

```bash
databricks current-user me -p lab
databricks clusters spark-versions -p lab
databricks clusters list-node-types -p lab
databricks cluster-policies list -p lab
export BUNDLE_VAR_runtime='REPLACE_WITH_APPROVED_LTS_ID'
export BUNDLE_VAR_policy='REPLACE_WITH_JOB_POLICY_ID'
databricks bundle validate -t lab -p lab
# Deploy creates a workspace job. Run starts billable compute.
databricks bundle deploy -t lab -p lab
databricks bundle run -t lab -p lab shuffle_lab
```

The default node is Standard_D4ds_v5. Override BUNDLE_VAR_worker and BUNDLE_VAR_driver when required. Count the driver in quota and cost, but exclude it from worker slots. Check subnet address space, outbound access to required services, regional VM availability and policy limits before diagnosing Spark. A job stuck acquiring VMs has no Spark stage to optimize.

The job definition remains after a run. Its job compute terminates when the tasks using it finish. Check the run timeline and compute event log. For production, use an approved run-as identity, scoped permissions, a pinned code revision, notifications and a tested retry contract.

### 3. Understand the first action

The notebook generates rows across 16 input partitions. A window needs all payments for a merchant ordered by ID. Expect an exchange by merchant, a local sort, window evaluation, partial aggregation and a final reduction. Inspect the plan attached to the executed action in the SQL tab. A separately printed explain plan may lack final adaptive changes.

## Size a stage

Follow the [cluster-sizing walkthrough](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=163s). The following reconstruction uses decimal GB and MB, one available slot per worker core, balanced partitions, no retries and no competing jobs.

```bash
python3 size.py --gb 800 --tasks 200 --workers 50 --slots 8 --target-mb 250
```

| Workers | Slots | Tasks | Mean shuffle read | Ideal waves | Idle slots in last wave |
|---:|---:|---:|---:|---:|---:|
| 50 | 400 | 200 | 4,000 MB | 1 | 200 |
| 50 | 400 | 3,200 | 250 MB | 8 | 0 |
| 25 | 200 | 200 | 4,000 MB | 1 | 0 |
| 25 | 200 | 3,200 | 250 MB | 16 | 0 |

1. Divide total shuffle bytes by a trial partition size. Here 800,000 / 250 gives 3,200 initial partitions. This is a test point, not a Spark default.
2. For CPU-only work, estimate slots per executor as floor(available executor cores / spark.task.cpus). Sum across active executors. Resource profiles, concurrent jobs and autoscaling can change availability.
3. Divide actual tasks by slots and round up for ideal waves. If each balanced task takes 6 seconds, 16 waves suggest 96 seconds. One 180-second task already rules out a 120-second stage budget. The calculator cannot predict runtime.
4. Derive a trial size from the deadline. With 120 seconds, 6 seconds per wave and 3,200 tasks, 20 waves fit. That requires 160 slots or 20 eight-slot workers under ideal conditions. Benchmark 20 and 25 before choosing. Reserve time for startup, reads, writes, validation and recovery separately.
5. Confirm actual post-AQE tasks and bytes. More initial partitions can add scheduler overhead, and AQE may coalesce small ones. A hot key can still dominate one partition.

**Memory example.** A hypothetical 64 GiB worker with eight concurrent tasks has 8 GiB of physical RAM per slot before overhead. If measured usable working headroom is 24 GiB, the equal-share planning estimate is 3 GiB per task. It is not a hard allocation. Compressed input expands, a sort needs buffers, Python workers use separate memory, and a replicated hash table competes for space. Track peak process memory, GC time, spill and local disk together. Compare a memory-rich VM at equal slots only after checking partition sizes and join fan-out.

**Choosing a shape.** A CPU-bound stage with balanced tasks and little spill merits a core-count trial. For persistent broad spill, compare more memory per core. For high fetch wait, inspect network and shuffle locality. At equal total cores, fewer large workers reduce broadcast copies but increase the amount of work lost with one worker. Test both shapes at equivalent workload and total cost.

## Tune a real plan

Run [compare.py](compare.py) on classic compute. It generates one million synthetic rows without writing customer data. Each distribution is tested with 8 and 64 requested shuffle partitions. The window rank sum forces Spark to evaluate the ranking.

| Distribution | Largest merchant | Prediction |
|---|---:|---|
| Uniform | 100 | More partitions may reduce sort size but add launch overhead |
| Hot | 900,010 | Both partition counts keep the dominant ordered group together |

**Why 900,010?** The last 100,000 rows contain ten more payments with key zero. Each merchant with n payments contributes n(n+1)/2 to the sum of row numbers. [Offline tests](test_lab.py) check these counts independently. Run `python3 -m unittest -v` here with PyYAML installed.

For each action record the SQL execution ID, final exchanges, actual tasks, median and maximum shuffle read, spill, maximum task duration and rank sum. A million rows may produce no spill. Keep that result. Repeat in reverse order to expose warm-up effects. Do not infer production throughput from this fixture.

**A rewrite that removes the window.** If the consumer needs only the three summary statistics in the notebook, compute the same result from counts. Compare against the original within measure after facts is defined.

```python
groups = facts.groupBy("merchant").count()
summary = groups.agg(
    F.sum("count").alias("rows_seen"),
    F.sum(F.expr("(count * (count + 1)) DIV 2")).alias("rank_sum"),
    F.max("count").alias("largest_group"),
)
assert tuple(summary.first()) == expected
summary.explain("formatted")
```

The counts allow map-side partial aggregation before exchange. The rewrite avoids ranking every row. The integer expression is sized for this fixture. Check overflow before scaling it. If the business actually needs individual ranks, this rewrite loses information. Random salting also breaks merchant-wide ordering. An exact parallel alternative needs disjoint ordered ranges, local ranks and prefix counts of prior ranges with deterministic tie-breaking.

## Video chapters

| Decision | Direct lesson |
|---|---|
| Find the limiting stage | [Spark UI](https://www.youtube.com/watch?v=43697ifE3zE&t=90s) · [Partition counts](https://www.youtube.com/watch?v=HmN0BJffB2k&t=646s) |
| Choose workers | [Cores](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=230s) · [Memory](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=311s) · [VM shape](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=400s) |
| Scale and verify | [Autoscaling](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=532s) · [Post-run checks](https://www.youtube.com/watch?v=5xNgwP0VC1w&t=631s) |
| Diagnose stragglers | [Skew](https://www.youtube.com/watch?v=z4DnZqdC_3E&t=295s) · [OOM](https://www.youtube.com/watch?v=CumxIHRt5sw&t=590s) |
| Choose compute and cut waste | [Compute modes](https://www.youtube.com/watch?v=Rm_Nd3hZHcY&t=538s) · [Idle capacity](https://www.youtube.com/watch?v=PK0vrcPT2MY&t=314s) |

Continue with [production maintenance](operations.md), [financial replay safety](../settlement-lab/README.md) and the [full video index](../settlement-lab/sources.md).

Official references · [Azure compute configuration](https://learn.microsoft.com/en-us/azure/databricks/compute/configure) · [Jobs compute](https://learn.microsoft.com/en-us/azure/databricks/jobs/compute) · [Spark tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html)
