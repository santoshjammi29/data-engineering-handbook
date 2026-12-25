# ⚡ The SQL Handbook

> **Navigation:** [Monorepo Hub](../README.md) · [80 Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [All 58 Visual Diagrams](../assets/whiteboards/README.md) · [dbt Handbook](dbt/README.md) · [Snowflake Track](snowflake/README.md) · [Topic Index](topics/README.md)

Practice SQL with exercises covering query execution, windows, data modeling, and performance troubleshooting.

### Quick Access: Interview Prep & Visual Diagrams

| Resource | Direct Links |
| :--- | :--- |
| **Tech Interview Prep** | [L1 Junior Analyst/DE](interview/01_junior_analyst_and_data_engineer.md) · [L2 Mid-Level DE](interview/02_mid_level_data_engineer.md) · [L3 Senior Distributed](interview/03_senior_distributed_data_engineer.md) · [**L4 Staff/Lakehouse + Talking Points**](interview/04_staff_and_lakehouse_architect.md) · [50 Flashcards](interview/05_flashcards_deck_50.md) |
| **Visual Diagrams** | [Track Diagrams Catalog](docs/whiteboard_diagrams/README.md) · [SQL Query Engine](../assets/whiteboards/sql_server_query_engine_optimization.webp) · [SCD Types](../assets/whiteboards/scd_types_lakehouse.webp) · [Kimball Star Schema](../assets/whiteboards/kimball_dimensional_star_schema.webp) · [Data Vault 2.0](../assets/whiteboards/data_vault_enterprise_architecture.webp) |

<a id="start-here"></a>

## Topics Directory at a Glance

| Learning progression | What you’ll find |
| --- | --- |
| **Foundations** · [Start with query execution order](labs/exercises/01_core_sql_fundamentals/001_logical_query_execution_order.sql) | Read the setup and expected result, then explain the order of filtering and aggregation. |
| **Practice** · [Practice window functions](labs/exercises/04_window_functions_mastery/038_gaps_and_islands_consecutive_streaks.sql) | Use the login data to reconstruct consecutive streaks. |
| **Design** · [Sketch a SQL architecture](../docs/shared/handbook_whiteboard_blueprints.md) | Explain the data flow and identify the bottleneck. |
| **Interview** · [Junior SQL questions](interview/01_junior_analyst_and_data_engineer.md) and [senior scenarios](interview/03_senior_distributed_data_engineer.md) | Answer aloud before reviewing the guidance. |
| **Project** · [Build a dbt project around sources](dbt/modules/01_project_structure_and_sources/README.md) | Connect SQL models to source definitions. |
| [Investigate a slow query](reference/runbooks/02_query_performance_and_execution_plan_tuning.md) | Read the plan and choose a change whose effect you can measure. |
| [Browse the exercise catalog](manifest.json) | Find exercises by module, topic, and file path. |
| **Snowflake** · [Virtual Warehouse FinOps & Dynamic Tables](snowflake/README.md) | Warehouse sizing math, Snowpipe Streaming vs Lakeflow, and runnable Snowpark + dbt lab. |
| **OLAP Engines** · [ClickHouse Internals vs DuckDB & Trino](docs/clickhouse_olap_internals_and_duckdb_comparison.md) | `MergeTree` sparse primary index, sharding, Materialized Views vs Projections, and join memory. |

<a id="find-a-topic"></a>

Explore the [concept index](topics/README.md), [exercise matrix](scripts/curriculum_matrix.md), or [dbt project guide](dbt/README.md).

<a id="run-your-first-query"></a>

<details>
<summary>Quickstart — run your first query</summary>

From the repository root, inspect exercise 001 and execute the fundamentals module.

```sh
python3 scripts/interactive_shell.py 001
python3 scripts/run_all_exercises.py --module 01_core_sql_fundamentals
```

Start an independent attempt for SQL-001, SQL-031 or SQL-038. The starter includes the problem and fixture.

```sh
python3 scripts/practice.py start SQL-038
python3 scripts/practice.py hint SQL-038 --step 1
python3 scripts/practice.py test SQL-038
```

See the [daily practice guide](docs/practice.md) for filtering, expected outputs, review and dialect selection. The [compatibility matrix](docs/audit/COMPATIBILITY_MATRIX.md) records the execution scope.

</details>

## Reference

[Detailed handbook](REFERENCE.md) · [Whiteboard diagrams](docs/whiteboard_diagrams/README.md) · [Machine-readable catalog](manifest.json) · [Contribution guide](CONTRIBUTING.md) · [License](LICENSE)
