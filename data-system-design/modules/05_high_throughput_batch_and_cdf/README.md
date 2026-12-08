# Module 05: High-Throughput Batch Topologies & Change Data Feed

[Previous module](../04_storage_optimization_and_clustering/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../06_realtime_event_driven_lakehouse/README.md)

![End-to-End Batch & Incremental Lakehouse Ingestion](../../../assets/whiteboards/lakehouse_ingestion_autoloader_architecture.webp)
> *Architectural Blueprint: [End-to-End Batch & Incremental Lakehouse Ingestion](../../docs/whiteboard_diagrams/README.md#lakehouse-ingestion-autoloader). View full multi-persona breakdown and engine mechanisms in the master index.*

## 1. Incremental Consumption via CDF
Change Data Feed (CDF) tracks row-level changes (`insert`, `update_preimage`, `update_postimage`, `delete`) in the transaction log. Downstream pipelines consume only mutated rows without re-scanning historical terabytes.
