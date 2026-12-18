# Module 09: End-to-End Exactly-Once Processing (2PC Sink)

[Previous module](../08_cdc_log_mining_and_debezium/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../10_stream_to_lakehouse_sinks/README.md)

![Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](../../../../assets/whiteboards/lakehouse_acid_concurrency.webp)
> *Architectural Blueprint: [Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](../../docs/whiteboard_diagrams/README.md#lakehouse-acid-concurrency). View full multi-persona breakdown and engine mechanisms in the master index.*

## 1. Two-Phase Commit Protocol
To achieve end-to-end exactly-once guarantees across streaming topologies:
1. **Pre-commit**: Flink coordinates with the external sink during checkpointing, creating a pending transaction.
2. **Commit**: When the JobManager confirms all operators successfully captured state, the sink commits the transaction.


## 2. Follow a failed checkpoint

Suppose checkpoint 41 has committed offsets through 499. The job reads records 500–549 and stages their output for checkpoint 42.

| Failure point | What recovery must do | What a downstream reader should see |
| --- | --- | --- |
| Before checkpoint 42 completes | Restore checkpoint 41, discard the uncommitted write, and replay from offset 500. | No output from the failed transaction. The replay makes the new records visible once. |
| After checkpoint 42 completes but before the sink acknowledges the commit | Recover the pending commit and retry it using the same transaction identity. | One committed copy of each effect, even if recovery repeats the commit request. |

This depends on a replayable source and a transactional or idempotent sink. Checkpointing alone covers Flink state. Side effects delivered to a separate endpoint need their own retry and deduplication design.

In a test environment, publish a fixed set of event IDs and interrupt the job at each boundary. After recovery, compare the expected ID set with the durable sink output and group by event ID to detect duplicates. Check the [checkpoint timeout runbook](../../runbooks/02_flink_backpressure_and_checkpoint_timeout_triage.md) if the run stalls before the commit.

[Flink fault tolerance](https://nightlies.apache.org/flink/flink-docs-stable/docs/learn-flink/fault_tolerance/)
