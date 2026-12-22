# dbt Mesh Producer–Consumer Project Starter

A minimal two-project **dbt Mesh** blueprint separating domain ownership (`sales_producer` → `finance_consumer`) with explicit contracts, model versioning, and public access boundaries.

## Architecture
- `producer/models/marts/fct_orders.sql` — public, versioned (`v1` & `v2`), contract-enforced order fact table owned by Sales.
- `producer/models/marts/schema.yml` — enforces `access: public`, `contract: { enforced: true }`, explicit column types, and grain uniqueness (`order_id`).
- `consumer/models/marts/rpt_daily_revenue.sql` — references producer via cross-project `ref('sales_producer', 'fct_orders', v=1)` without duplicating business logic.

## Local Verification (Zero Dependencies)
```bash
python3 sql/dbt/labs/dbt_mesh_producer_consumer/verify_mesh.py
```

## Production Commands (with `dbt-duckdb` or Databricks SQL)
```bash
cd sql/dbt/labs/dbt_mesh_producer_consumer/producer && dbt build
cd ../consumer && dbt build --select state:modified+ --defer
```
