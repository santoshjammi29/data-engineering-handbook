# Module 04: Jinja2 Macros & Cross-Database Adapter Dispatch

[Previous module](../03_incremental_strategies_and_microbatch/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../05_snapshots_and_scd_type_2/README.md)

## 1. Adapter Dispatch Architecture
Enterprise dbt packages must execute cleanly across Snowflake, BigQuery, Databricks, and PostgreSQL. The `adapter.dispatch` pattern routes function calls to engine-specific SQL implementations:

```sql
{% macro generate_surrogate_key(field_list) %}
    {{ return(adapter.dispatch('generate_surrogate_key', 'dbt_handbook')(field_list)) }}
{% endmacro %}
```

![dbt searches the configured packages for a Snowflake or default macro implementation.](../../assets/diagrams/adapter_dispatch.webp)
