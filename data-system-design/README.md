# The Data Engineering & Lakehouse System Design Handbook

Study a design, compare its trade-offs, then use a runbook to reason through a failure.

<a id="start-here"></a>

## Topics Directory at a Glance

| Learning progression | What you’ll find |
| --- | --- |
| **Foundations** · [Learn lakehouse design](modules/01_lakehouse_and_medallion_architecture/README.md) | Start with the write path and what each data layer guarantees. |
| **Design** · [Choose a table format](architectures/01_storage_format_tradeoff_matrix_delta_iceberg_hudi.md) | Compare formats against your write, read, and maintenance patterns. |
| **Practice** · [Trace a stateful deduplication example](streaming/modules/05_state_management_and_rocksdb/src/stateful_dedup.py) | Explain which state survives between input batches. |
| **Interview** · [Senior design questions](interview/01_senior_data_engineer.md) and [whiteboard blueprints](docs/whiteboard_diagrams/handbook_whiteboard_blueprints.md) | Sketch a design, then defend its trade-offs. |
| [Plan regional recovery](modules/09_multicloud_and_disaster_recovery/README.md) | Work through replication lag, recovery targets, and write ownership. |
| [Investigate a split-brain incident](runbooks/01_cross_region_split_brain_conflict_resolution.md) | Locate the competing writers and reconcile the committed state. |

Continue with the [topic index](topics/README.md), [streaming guide](streaming/README.md), or [interview practice](interview-preparation/README.md).

## Trace a recovery decision

Read the [active-active replication design](architectures/03_global_active_active_lakehouse_replication.md), then open the [split-brain runbook](runbooks/01_cross_region_split_brain_conflict_resolution.md). Identify which region can accept writes during recovery and what evidence lets the operator resume replication.

<a id="explore-locally"></a>

<details>
<summary>Quickstart — explore the catalog locally</summary>

From the repository root, run `python3 scripts/interactive_shell.py --list` to browse the catalog and `python3 scripts/run_tests.py` to check the handbook.

</details>

## Reference

[Detailed handbook](REFERENCE.md) · [Whiteboard diagrams](docs/whiteboard_diagrams/README.md) · [Machine-readable catalog](manifest.json) · [Contribution guide](CONTRIBUTING.md) · [License](LICENSE)
