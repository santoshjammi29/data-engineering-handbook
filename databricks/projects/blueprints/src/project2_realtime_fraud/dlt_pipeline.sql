-- =============================================================================
-- Project 2: Real-Time Payments Fraud Detection — Lakeflow Declarative Pipeline
-- Handbook: R11 azure-databricks-project-blueprints
-- Architecture: Kafka / Event Hubs → Lakeflow SDP (Bronze/Silver/Gold) → Async Egress
-- =============================================================================
-- Production Hardening:
--   - Uses DECIMAL(18,2) for monetary amounts (never DOUBLE/FLOAT).
--   - Uses Liquid Clustering (`CLUSTER BY`) instead of legacy Z-ORDER table props.
--   - Separates Streaming Table ingestion (`bronze`/`silver`) from Materialized
--     View windowed velocity aggregations (`gold`) so streaming pipelines never
--     fail on unbounded non-watermarked SQL window functions.
-- =============================================================================

-- ── BRONZE: Raw Payment Events + Watchlist Feed ──────────────────────────────
CREATE OR REFRESH STREAMING TABLE bronze_raw_transactions
COMMENT "Raw payment transactions from Azure Event Hubs / Kafka capture"
CLUSTER BY (event_time)
TBLPROPERTIES (
  "quality" = "bronze",
  "delta.enableChangeDataFeed" = "true"
)
AS SELECT
  body:transaction_id::STRING        AS transaction_id,
  body:account_id::STRING            AS account_id,
  body:card_number::STRING           AS card_number,
  body:merchant_id::STRING           AS merchant_id,
  body:amount::DECIMAL(18,2)         AS amount,
  body:currency::STRING              AS currency,
  body:event_time::TIMESTAMP         AS event_time,
  body:ip_address::STRING            AS ip_address,
  body:device_fingerprint::STRING    AS device_fingerprint,
  _rescued_data,
  current_timestamp()                AS _ingested_at,
  _metadata.file_path                AS _source_file,
  _metadata.file_modification_time   AS _batch_id
FROM STREAM read_files(
  "abfss://eventhub-capture@${storage_account}.dfs.core.windows.net/payments/",
  format => "avro",
  inferColumnTypes => "true",
  rescuedDataColumn => "_rescued_data"
);

-- ── SILVER: Cleansed & Contract-Validated Transactions ───────────────────────
CREATE OR REFRESH STREAMING TABLE silver_transactions (
  CONSTRAINT valid_transaction_id EXPECT (transaction_id IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT valid_account        EXPECT (account_id IS NOT NULL)     ON VIOLATION DROP ROW,
  CONSTRAINT valid_merchant       EXPECT (merchant_id IS NOT NULL)    ON VIOLATION DROP ROW,
  CONSTRAINT valid_amount         EXPECT (amount > 0)                 ON VIOLATION DROP ROW,
  CONSTRAINT valid_payload        EXPECT (_rescued_data IS NULL)      ON VIOLATION DROP ROW
)
COMMENT "Contract-validated payment transactions with CDF enabled for downstream joins"
CLUSTER BY (account_id, event_time)
TBLPROPERTIES (
  "quality" = "silver",
  "delta.enableChangeDataFeed" = "true",
  "delta.enableDeletionVectors" = "true"
)
AS SELECT
  transaction_id,
  account_id,
  card_number,
  merchant_id,
  amount,
  currency,
  event_time,
  ip_address,
  device_fingerprint,
  _ingested_at
FROM STREAM(LIVE.bronze_raw_transactions);

-- ── GOLD: Tumbling (1-min) & Sliding (5-min/1-min) Velocity Fraud Alerts ────
CREATE OR REFRESH MATERIALIZED VIEW gold_fraud_alerts
COMMENT "Windowed velocity and high-value fraud alerts for real-time AML monitoring"
CLUSTER BY (account_id, window_start)
TBLPROPERTIES (
  "quality" = "gold",
  "delta.enableChangeDataFeed" = "true"
)
WITH velocity_5m AS (
  SELECT
    account_id,
    window.start                             AS window_start,
    window.end                               AS window_end,
    COUNT(DISTINCT transaction_id)           AS txn_count_5m,
    CAST(SUM(amount) AS DECIMAL(18,2))       AS amount_sum_5m,
    CAST(MIN(amount) AS DECIMAL(18,2))       AS min_txn_amount,
    CAST(MAX(amount) AS DECIMAL(18,2))       AS max_txn_amount
  FROM LIVE.silver_transactions
  GROUP BY account_id, window(event_time, '5 minutes', '1 minute')
)
SELECT
  account_id,
  window_start,
  window_end,
  txn_count_5m,
  amount_sum_5m,
  CASE
    WHEN txn_count_5m >= 5 AND min_txn_amount <= 2.00 THEN 'CARD_TESTING'
    WHEN txn_count_5m > 20                            THEN 'HIGH_VELOCITY_COUNT'
    WHEN amount_sum_5m > 50000.00                     THEN 'HIGH_VELOCITY_AMOUNT'
    WHEN max_txn_amount > 10000.00 AND txn_count_5m >= 5 THEN 'LARGE_AMOUNT_BURST'
    ELSE 'PATTERN_ANOMALY'
  END AS fraud_signal_type,
  current_timestamp() AS alert_generated_at
FROM velocity_5m
WHERE
  txn_count_5m >= 5
  OR amount_sum_5m > 50000.00;
