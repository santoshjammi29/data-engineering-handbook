# Module 09: Multi-Region Disaster Recovery (RTO < 1hr, RPO < 15min)

[Previous module](../08_zero_trust_security_and_governance/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../10_finops_and_cost_optimization/README.md)

![Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](../../../assets/whiteboards/lakehouse_bcdr_failover_architecture.webp)
> *Architectural Blueprint: [Lakehouse Disaster Recovery (BCDR) Cross-Region Failover & Split-Brain Prevention](../../docs/whiteboard_diagrams/README.md#lakehouse-bcdr-failover). View full multi-persona breakdown and engine mechanisms in the master index.*

## 1. Cross-Region Replication Topologies
- **Primary Region**: Active read/write cluster with automated transaction log writes.
- **Secondary Region**: Read-only warm replica receiving asynchronous object store replication (AWS S3 Cross-Region Replication, Azure GRS).
- **Split-Brain Prevention**: Single catalog master coordinates atomic commit leases.


## 2. Measure the recovery targets

Use one write path and its transaction log as the unit of recovery. Record the last commit accepted in the primary and the last commit that is both visible and readable in the standby. Data files, table metadata, and catalog access all have to work together.

For a drill, assume the primary stopped at 10:15, the standby can serve data through 10:04, and clients resume writes at 10:47. The observed recovery point is 11 minutes behind the failure. The observed recovery time is 32 minutes. Compare both values with the targets and include any data sources that must replay.

Before promoting the standby, fence the primary writer so it cannot accept writes if it comes back mid-recovery. Confirm one owner for writes, read representative partitions, then validate upstream offsets and downstream reconciliation. Use the [split-brain recovery runbook](../../reference/runbooks/01_cross_region_split_brain_conflict_resolution.md) if both regions accepted commits.
