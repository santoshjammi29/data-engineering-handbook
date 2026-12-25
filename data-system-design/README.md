# The Data Engineering & Lakehouse System Design Handbook

> **Navigation:** [Monorepo Hub](../README.md) · [80 Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [All 58 Visual Diagrams](../assets/whiteboards/README.md) · [Streaming & CDC](streaming/README.md) · [Interview Prep Hub](interview-preparation/README.md)

Study a design, compare its trade-offs, then use a runbook to reason through a failure.

### Quick Access: Interview Prep & Visual Diagrams

| Resource | Direct Links |
| :--- | :--- |
| **Tech Interview Prep** | [L1 Senior DE](interview/01_senior_data_engineer.md) · [L2 Lead Lakehouse](interview/02_lead_lakehouse_architect.md) · [L3 Principal Systems](interview/03_principal_systems_architect.md) · [**L4 Distinguished + Talking Points**](interview/04_distinguished_enterprise_architect.md) · [50 Flashcards](interview/05_flashcards_deck_50.md) |
| **Visual Diagrams** | [Track Diagrams Catalog](docs/whiteboard_diagrams/README.md) · [Delta vs Iceberg](../assets/whiteboards/delta_lake_vs_iceberg_architecture.webp) · [Iceberg Format](../assets/whiteboards/apache_iceberg_open_table_format.webp) · [Data Mesh](../assets/whiteboards/data_mesh_enterprise_architecture.webp) · [WAP Quarantine](../assets/whiteboards/data_quality_wap_quarantine_architecture.webp) · [Backfill Lifecycle](../assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp) |

<a id="start-here"></a>

## Topics Directory at a Glance

| Learning progression | What you’ll find |
| --- | --- |
| **Foundations** · [Learn lakehouse design](modules/01_lakehouse_and_medallion_architecture/README.md) | Start with the write path and what each data layer guarantees. |
| **Design** · [Choose a table format](reference/architectures/01_storage_format_tradeoff_matrix_delta_iceberg_hudi.md) | Compare formats against your write, read, and maintenance patterns. |
| **Modeling** · [OBT vs Star Schema vs Data Vault 2.0](docs/obt_vs_star_schema_vs_data_vault.md) | Benchmarked trade-offs across storage amplification, SCD2, Genie, and Direct Lake. |
| **Containers** · [Docker for Data Engineers Lab](labs/docker_for_data_engineers/README.md) | Multi-stage non-root Python 3.12 ETL worker + Postgres Compose stack and verifier. |
| **Practice** · [Trace a stateful deduplication example](streaming/modules/05_state_management_and_rocksdb/src/stateful_dedup.py) | Explain which state survives between input batches. |
| **Interview** · [Senior design questions](interview/01_senior_data_engineer.md) and [whiteboard blueprints](../docs/shared/handbook_whiteboard_blueprints.md) | Sketch a design, then defend its trade-offs. |
| [Plan regional recovery](modules/09_multicloud_and_disaster_recovery/README.md) | Work through replication lag, recovery targets, and write ownership. |
| [Investigate a split-brain incident](reference/runbooks/01_cross_region_split_brain_conflict_resolution.md) | Locate the competing writers and reconcile the committed state. |

Continue with the [topic index](topics/README.md), [streaming guide](streaming/README.md), or [interview practice](interview-preparation/README.md).

## Trace a recovery decision

Read the [active-active replication design](reference/architectures/03_global_active_active_lakehouse_replication.md), then open the [split-brain runbook](reference/runbooks/01_cross_region_split_brain_conflict_resolution.md). Identify which region can accept writes during recovery and what evidence lets the operator resume replication.

<a id="explore-locally"></a>

<details>
<summary>Quickstart — explore the catalog locally</summary>

From the repository root, run `python3 scripts/interactive_shell.py --list` to browse the catalog and `python3 scripts/run_tests.py` to check the handbook.

</details>

## Reference

[Detailed handbook](REFERENCE.md) · [Whiteboard diagrams](docs/whiteboard_diagrams/README.md) · [Machine-readable catalog](manifest.json) · [Contribution guide](CONTRIBUTING.md) · [License](LICENSE)
