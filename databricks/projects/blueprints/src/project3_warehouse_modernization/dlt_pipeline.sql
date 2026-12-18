-- =============================================================================
-- Project 3: Legacy Warehouse Modernization — Controlled Cutover Lakeflow Pipeline
-- Handbook: R11 azure-databricks-project-blueprints
-- Strategy: Dual-run parity verification → wave cutover → Delta Time Travel rollback
-- =============================================================================
-- Production Hardening:
--   - Ranks ALL CDC events (including deletes `op = 'd'`) BEFORE filtering out
--     deleted keys (`WHERE rn = 1 AND cdc_operation != 'd'`). Filtering deletes
--     before ROW_NUMBER() resurrects deleted records as their prior update row!
--   - Uses COALESCE(after_state:customer_id, before_state:customer_id) because
--     Debezium delete tombstones populate `before` and leave `after` NULL.
--   - Uses DECIMAL(18,2) for `credit_limit` instead of DOUBLE.
-- =============================================================================

-- ── BRONZE: SQL Server CDC via Debezium ──────────────────────────────────────
CREATE OR REFRESH STREAMING TABLE bronze_legacy_cdc
COMMENT "CDC events from legacy SQL Server via Debezium Kafka connector"
CLUSTER BY (source_table, cdc_timestamp_ms)
TBLPROPERTIES (
  "quality" = "bronze",
  "delta.enableChangeDataFeed" = "true"
)
AS SELECT
  payload:before::STRING         AS before_state,
  payload:after::STRING          AS after_state,
  payload:op::STRING             AS cdc_operation,  -- c=create, u=update, d=delete, r=snapshot
  payload:ts_ms::BIGINT          AS cdc_timestamp_ms,
  payload:source.table::STRING   AS source_table,
  _rescued_data,
  current_timestamp()            AS _ingested_at
FROM STREAM read_files(
  "abfss://cdc-capture@${storage_account}.dfs.core.windows.net/debezium/",
  format => "json",
  rescuedDataColumn => "_rescued_data"
);

-- ── SILVER: Current Customer State (Delete-Safe CDC Deduplication) ───────────
CREATE OR REFRESH MATERIALIZED VIEW silver_customers_current
COMMENT "Current active state of customer dimension after delete-safe CDC ranking"
CLUSTER BY (customer_id)
AS
WITH ranked_cdc AS (
  SELECT
    COALESCE(after_state:customer_id::STRING, before_state:customer_id::STRING) AS customer_id,
    after_state:name::STRING               AS name,
    after_state:email::STRING              AS email,
    after_state:segment::STRING            AS segment,
    after_state:credit_limit::DECIMAL(18,2) AS credit_limit,
    cdc_operation,
    cdc_timestamp_ms,
    ROW_NUMBER() OVER (
      PARTITION BY COALESCE(after_state:customer_id::STRING, before_state:customer_id::STRING)
      ORDER BY cdc_timestamp_ms DESC
    ) AS rn
  FROM LIVE.bronze_legacy_cdc
  WHERE source_table = 'customers'
    AND _rescued_data IS NULL
)
SELECT
  customer_id,
  name,
  email,
  segment,
  credit_limit,
  cdc_timestamp_ms
FROM ranked_cdc
WHERE rn = 1
  AND cdc_operation != 'd';

-- ── GOLD: Parity Validation Metrics for Dual-Run Verification ────────────────
CREATE OR REFRESH MATERIALIZED VIEW gold_parity_audit
COMMENT "Dual-run parity metrics: compare legacy vs lakehouse row counts, totals & checksums"
AS SELECT
  'customers'                                          AS table_name,
  COUNT(*)                                             AS lakehouse_row_count,
  CAST(COALESCE(SUM(credit_limit), 0) AS DECIMAL(18,2)) AS total_credit_limit,
  SUM(CAST(xxhash64(customer_id, email, segment) AS BIGINT)) AS lakehouse_checksum,
  current_timestamp()                                  AS audit_timestamp
FROM LIVE.silver_customers_current;
