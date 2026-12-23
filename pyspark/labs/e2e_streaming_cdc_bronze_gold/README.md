# E2E Project 2: Streaming CDC Bronze → Silver → Gold Pipeline

Production-grade **Debezium / Event Hubs CDC** ingestion pattern implementing deterministic sequence-ordered deduplication, delete tombstones, quarantine routing, and idempotent Gold aggregation.

```mermaid
flowchart LR
  CDC["Kafka / Event Hubs CDC"] --> Bronze["Bronze (Immutable Append)"]
  Bronze -->|"Dedupe by (id, ts, seq)"| Silver["Silver (Latest State + Tombstones)"]
  Bronze -->|"Invalid PK / Nulls"| DLQ["Quarantine / DLQ"]
  Silver -->|"Exclude DELETEs"| Gold["Gold Fact (DECIMAL 18,2)"]
```

## Run Local Verification (Zero Dependencies)
```bash
python3 pyspark/tests/test_e2e_projects.py
```
