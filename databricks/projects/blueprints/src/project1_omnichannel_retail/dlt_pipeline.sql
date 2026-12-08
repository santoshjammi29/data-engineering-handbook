-- =============================================================================
-- Project 1: Omnichannel Retail Lakeflow Declarative Pipeline & Semantic Layer
-- =============================================================================
-- Covers:
--   1. Auto Loader streaming Bronze (`read_files` + `_rescued_data`)
--   2. Silver conformance with Data Quality expectations, Liquid Clustering,
--      Deletion Vectors, Change Data Feed (CDF), and DECIMAL monetary precision
--   3. Gold Star Schema tables with informational PK/FK constraints + CDF
--      (prerequisites for Databricks Lakebase UC Synced Tables)
--   4. Unity Catalog Metric View v1.1 (`WITH METRICS LANGUAGE YAML`) with
--      `NULLIF(..., 0)` zero-division guards and composable `MEASURE()` ratios
-- =============================================================================

-- ── 1. BRONZE: Incremental POS & E-Commerce JSON Ingestion ───────────────────
CREATE OR REFRESH STREAMING TABLE bronze_sales_raw (
  CONSTRAINT valid_payload EXPECT (_rescued_data IS NULL)
)
COMMENT "Raw omnichannel POS and e-commerce order events with file provenance"
TBLPROPERTIES (
  'quality' = 'bronze',
  'delta.enableChangeDataFeed' = 'true'
)
AS SELECT
  *,
  _metadata.file_name              AS _source_file_name,
  _metadata.file_path              AS _source_file,
  _metadata.file_modification_time AS _file_mod_ts,
  current_timestamp()              AS _ingested_at
FROM STREAM read_files(
  '/Volumes/retail_catalog/landing/pos_sales/',
  format => 'json',
  inferColumnTypes => 'true',
  schemaHints => 'unit_price DECIMAL(18,2), gross_amount DECIMAL(18,2), discount_amount DECIMAL(18,2)',
  rescuedDataColumn => '_rescued_data'
);

-- ── 2. SILVER: Conformed Sales Line Items with CDC + Liquid Clustering ───────
CREATE OR REFRESH STREAMING TABLE silver_sales_conformed (
  order_id           STRING        NOT NULL,
  line_item_id       STRING        NOT NULL,
  customer_id        STRING,
  product_id         STRING        NOT NULL,
  store_id           STRING        NOT NULL,
  order_date         DATE          NOT NULL,
  quantity           INT           NOT NULL,
  unit_price         DECIMAL(18,2) NOT NULL,
  gross_amount       DECIMAL(18,2) NOT NULL,
  discount_amount    DECIMAL(18,2) NOT NULL,
  currency           STRING        NOT NULL,
  event_timestamp    TIMESTAMP     NOT NULL,
  _ingested_at       TIMESTAMP     NOT NULL,
  CONSTRAINT valid_order_id      EXPECT (order_id IS NOT NULL)              ON VIOLATION FAIL UPDATE,
  CONSTRAINT positive_quantity   EXPECT (quantity > 0)                      ON VIOLATION DROP ROW,
  CONSTRAINT non_negative_price  EXPECT (unit_price >= 0 AND gross_amount >= discount_amount) ON VIOLATION DROP ROW,
  CONSTRAINT valid_currency      EXPECT (currency IN ('EUR', 'USD', 'GBP')) ON VIOLATION DROP ROW
)
COMMENT "Deduplicated, schema-enforced omnichannel sales line items"
CLUSTER BY (store_id, order_date)
TBLPROPERTIES (
  'quality' = 'silver',
  'delta.enableDeletionVectors' = 'true',
  'delta.enableChangeDataFeed' = 'true'
);

APPLY CHANGES INTO LIVE.silver_sales_conformed
FROM STREAM(LIVE.bronze_sales_raw)
KEYS (order_id, line_item_id)
APPLY AS DELETE WHEN operation = 'CANCEL'
SEQUENCE BY event_timestamp
COLUMNS * EXCEPT (operation, _source_file, _source_file_name, _file_mod_ts, _rescued_data);

-- ── 3. GOLD: Lakebase-Ready Dimension & Fact Tables (PK + CDF Enabled) ───────
-- Note: Informational PRIMARY KEY + `delta.enableChangeDataFeed = true` are
-- mandatory prerequisites for Triggered/Continuous Lakebase UC Synced Tables.
CREATE TABLE IF NOT EXISTS retail_catalog.gold.dim_products (
  product_id     STRING        NOT NULL,
  product_name   STRING        NOT NULL,
  category       STRING        NOT NULL,
  unit_price     DECIMAL(18,2) NOT NULL,
  is_active      BOOLEAN       NOT NULL,
  updated_at     TIMESTAMP     NOT NULL,
  CONSTRAINT dim_products_pk PRIMARY KEY (product_id)
)
USING DELTA
CLUSTER BY (category, product_id)
TBLPROPERTIES (
  'delta.enableChangeDataFeed' = 'true',
  'delta.enableDeletionVectors' = 'true'
);

CREATE OR REFRESH MATERIALIZED VIEW gold_fact_sales_daily
COMMENT "Daily retail sales fact table aggregated at store/product/currency grain"
CLUSTER BY (order_date, store_id)
AS SELECT
  order_date,
  store_id,
  product_id,
  currency,
  COUNT(DISTINCT order_id)                  AS order_count,
  SUM(quantity)                             AS units_sold,
  CAST(SUM(gross_amount) AS DECIMAL(18,2))  AS gross_revenue,
  CAST(SUM(discount_amount) AS DECIMAL(18,2)) AS total_discount,
  CAST(SUM(gross_amount - discount_amount) AS DECIMAL(18,2)) AS net_revenue
FROM LIVE.silver_sales_conformed
GROUP BY ALL;

-- ── 4. SEMANTIC LAYER: Unity Catalog Metric View v1.1 (YAML) ─────────────────
CREATE OR REPLACE VIEW retail_catalog.gold.mv_retail_sales_performance
WITH METRICS
LANGUAGE YAML
AS $$
version: 1.1
source: retail_catalog.gold.gold_fact_sales_daily
joins:
  - name: dim_products
    source: retail_catalog.gold.dim_products
    on: source.product_id = dim_products.product_id
dimensions:
  - name: order_month
    expr: DATE_TRUNC('MONTH', source.order_date)
    display_name: Order Month
    synonyms: ["month", "sales month"]
  - name: product_category
    expr: dim_products.category
    display_name: Product Category
    synonyms: ["category", "department"]
  - name: currency
    expr: source.currency
    display_name: Currency
measures:
  - name: net_revenue
    expr: SUM(source.net_revenue)
    display_name: Net Revenue
    comment: "Net sales revenue after discounts in transaction currency"
    synonyms: ["revenue", "net sales"]
    format:
      type: currency
      currency_code: USD
      decimal_places:
        type: exact
        places: 2
  - name: total_orders
    expr: SUM(source.order_count)
    display_name: Total Orders
  - name: avg_order_value
    expr: MEASURE(net_revenue) / NULLIF(MEASURE(total_orders), 0)
    display_name: Average Order Value
    comment: "Zero-division-safe AOV using NULLIF guard"
  - name: discount_rate
    expr: SUM(source.total_discount) / NULLIF(SUM(source.gross_revenue), 0)
    display_name: Discount Rate
$$;
