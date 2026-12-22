-- Source-to-Target Zero-Variance Reconciliation (PySpark / Spark SQL / DBSQL)
-- Grain check: verifies distinct primary keys AND exact DECIMAL(18,2) monetary totals.

WITH src AS (
    SELECT
        txn_id,
        CAST(amount_eur AS DECIMAL(18, 2)) AS amount_eur
    FROM catalog_prod.silver.ledger_events
    WHERE status IN ('PAID', 'SETTLED')
      AND event_date = CURRENT_DATE() - INTERVAL 1 DAY
),
tgt AS (
    SELECT
        txn_id,
        CAST(amount_eur AS DECIMAL(18, 2)) AS amount_eur
    FROM catalog_prod.gold.fct_settled_ledger
    WHERE event_date = CURRENT_DATE() - INTERVAL 1 DAY
)
SELECT
    (SELECT COUNT(*) FROM src) AS src_rows,
    (SELECT COUNT(DISTINCT txn_id) FROM src) AS src_distinct_pks,
    (SELECT COUNT(*) FROM tgt) AS tgt_rows,
    (SELECT COUNT(DISTINCT txn_id) FROM tgt) AS tgt_distinct_pks,
    (SELECT COALESCE(SUM(amount_eur), CAST(0 AS DECIMAL(18, 2))) FROM src) AS src_total_eur,
    (SELECT COALESCE(SUM(amount_eur), CAST(0 AS DECIMAL(18, 2))) FROM tgt) AS tgt_total_eur,
    (SELECT COUNT(*) FROM src LEFT ANTI JOIN tgt ON src.txn_id = tgt.txn_id) AS missing_in_gold,
    (SELECT COUNT(*) FROM tgt LEFT ANTI JOIN src ON tgt.txn_id = src.txn_id) AS extra_in_gold;
