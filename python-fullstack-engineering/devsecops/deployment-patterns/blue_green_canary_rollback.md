# Blue-Green, Canary & Automated Rollback Patterns

| Pattern | Mechanism | Banking Use Case | Rollback Speed |
| :--- | :--- | :--- | :--- |
| **Blue-Green** | Maintain idle green stack alongside active blue; flip gateway traffic atomically after smoke tests | Regulatory reporting portals, major runtime upgrades | Instant (< 10s traffic flip) |
| **Canary** | Shift traffic progressively (`10% -> 25% -> 50% -> 100%`) gated by Prometheus/Azure Monitor SLOs | Core payment status APIs, fraud scoring microservices | Automatic (< 30s on error-budget burn) |
| **Expand-Contract DB** | Add nullable column -> dual-write -> backfill -> switch reads -> drop old column in later release | Any Alembic/PostgreSQL schema change | Safe backward-compatible rollback |

## Automated Rollback Triggers

- HTTP `5xx` error rate > `0.1%` over 5 minutes
- `p99` API latency > `250 ms` for 3 consecutive evaluation windows
- Reconciliation control gate (`CTRL-10`) variance != `0.00`
