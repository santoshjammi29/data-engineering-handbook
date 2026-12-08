# Module 02: Resilient Producers, Consumers & Cooperative Sticky Rebalance

[Previous module](../01_kafka_storage_and_partitioning/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../03_schema_registry_and_evolution/README.md)

![Enterprise Data Movement & Replication Strategy Decision Flow](../../../../assets/whiteboards/data_ingestion_strategy_matrix_architecture.webp)
> *Architectural Blueprint: [Enterprise Data Movement & Replication Strategy Decision Flow](../../docs/whiteboard_diagrams/README.md#data-ingestion-strategy-matrix). View full multi-persona breakdown and engine mechanisms in the master index.*

## 1. Idempotent Producer Mechanics
Setting `enable.idempotence=true` guarantees exactly-once delivery within a single session:
- The broker assigns a unique Producer ID (PID).
- Each batch receives a monotonic Sequence Number per partition.
- The broker de-duplicates any retransmitted batches automatically.
