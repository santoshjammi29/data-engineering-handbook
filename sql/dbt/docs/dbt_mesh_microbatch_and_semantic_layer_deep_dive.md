# dbt Mesh, Microbatch Incremental & Semantic Layer Deep Dive

Production architecture guide for scaling dbt across multiple domain teams with zero duplicate business logic, safe schema evolution, and low CI compute spend.

## 1. dbt Mesh Boundaries (`access` & `versions`)
- Default all mart models to `+access: private` inside their domain project.
- Promote only consumer-facing models to `access: public` with `contract: { enforced: true }`.
- Never rename or drop a column on a published model in place: introduce `v2` while serving `v1` until `deprecation_date`.

## 2. Microbatch Incremental Strategy (dbt 1.9+)
- Partitions large event tables into deterministic time batches (`event_time`, `batch_size: day`).
- Retries and backfills touch only the failed batch (`--event-time-start`, `--event-time-end`) instead of full table refreshes.
- Always configure a `lookback` window (e.g., `lookback: 2`) to catch late-arriving records safely.

## 3. Slim CI (`state:modified+ --defer`)
```bash
dbt build --select state:modified+ --defer --state ./prod-manifest/
```
- Compiles and runs only modified models and their direct downstream dependents.
- Defers unmodified upstream references straight to production tables, cutting CI wall-clock time and warehouse cost by 60–90%.

## 4. dbt Unit Tests vs Data Tests
- **Data tests** (`not_null`, `unique`, `accepted_values`, `relationships`): assert invariants on real warehouse rows after materialization.
- **Unit tests** (`unit_tests:`): mock small input rows to verify complex SQL transformations (window tie-breakers, SCD2 boundaries, currency rounding) deterministically before deploy.

## 5. Grain & Reconciliation Checklist
- Document the exact grain of every model (`1 row per order_id`).
- Add composite uniqueness tests whenever grain spans multiple keys (`order_id + line_number`).
- Reconcile gold monetary totals using `DECIMAL(18, 2)` — never `FLOAT`.
