-- dbt-Snowflake Incremental Silver Model Specification
-- Target: ANALYTICS.SILVER.FCT_ORDERS
-- Clustering: CLUSTER BY (order_date, customer_id) for micro-partition pruning

{{
  config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    merge_update_columns=['status', 'quantity', 'amount_usd', 'updated_at'],
    cluster_by=['TO_DATE(updated_at)', 'customer_id'],
    on_schema_change='append_new_columns',
    snowflake_warehouse='WH_TRANSFORM_M'
  )
}}

WITH bronze_filtered AS (
    SELECT
        TRIM(order_id) AS order_id,
        TRIM(customer_id) AS customer_id,
        UPPER(TRIM(status)) AS status,
        quantity::NUMBER(18, 0) AS quantity,
        unit_price::NUMBER(18, 2) AS unit_price,
        UPPER(TRIM(currency)) AS currency,
        ROUND(
            quantity * unit_price * CASE UPPER(TRIM(currency))
                WHEN 'USD' THEN 1.00
                WHEN 'EUR' THEN 1.10
                WHEN 'GBP' THEN 1.25
                ELSE NULL
            END,
            2
        ) AS amount_usd,
        updated_at::TIMESTAMP_NTZ AS updated_at,
        ingestion_seq::NUMBER(18, 0) AS ingestion_seq
    FROM {{ source('bronze', 'orders_raw') }}
    WHERE quantity > 0
      AND unit_price >= 0
      AND order_id IS NOT NULL
    {% if is_incremental() %}
      -- 2-hour lookback window catches late-arriving Snowpipe / Kafka events safely
      AND updated_at >= (
          SELECT DATEADD('hour', -2, COALESCE(MAX(updated_at), '1970-01-01'::TIMESTAMP_NTZ))
          FROM {{ this }}
      )
    {% endif %}
)

SELECT
    order_id,
    customer_id,
    status,
    quantity,
    unit_price,
    currency,
    amount_usd,
    updated_at,
    ingestion_seq
FROM bronze_filtered
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_id
    ORDER BY updated_at DESC, ingestion_seq DESC
) = 1;


-- Companion Declarative Alternative: Snowflake Dynamic Table (Zero dbt Scheduler Needed)
CREATE OR REPLACE DYNAMIC TABLE analytics.gold.daily_customer_revenue
  TARGET_LAG = '5 minutes'
  WAREHOUSE = WH_TRANSFORM_S
  REFRESH_MODE = AUTO
AS
SELECT
    TO_DATE(updated_at) AS order_date,
    customer_id,
    COUNT(*) AS order_count,
    SUM(amount_usd) AS total_revenue_usd
FROM analytics.silver.fct_orders
WHERE status != 'CANCELLED'
GROUP BY 1, 2;
