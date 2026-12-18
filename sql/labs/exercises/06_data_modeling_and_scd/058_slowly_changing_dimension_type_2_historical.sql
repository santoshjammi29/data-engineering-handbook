-- ============================================================================
-- EXERCISE: 058_slowly_changing_dimension_type_2_historical.sql
-- MODULE:   06_data_modeling_and_scd
-- LEVEL:    Advanced
-- ENGINES:  SQLite (local fixture)
-- ----------------------------------------------------------------------------
-- BUSINESS CONTEXT:
--   SCD Type 2 (Historical Tracking): When customer address changes, previous
--   address must be preserved for historical sales tax audit compliance.
--   Each version has valid_from, valid_to, and is_current flag.
-- PROBLEM STATEMENT:
--   Execute an SCD Type 2 state transition: expire existing record and insert new active row.
-- PRODUCTION HARDENING NOTES:
--   1. Atomicity: Never split SCD2 expire + insert across non-atomic statements
--      outside a transaction (a crash in between leaves 0 active rows!). Wrap in
--      BEGIN TRANSACTION / COMMIT in RDBMS, or use a single-statement staged
--      UNION ALL `MERGE INTO` in Delta Lake / Databricks SQL.
--   2. Null-Safe Change Detection: Standard `!=` silently skips `NULL -> value`
--      and `value -> NULL` transitions! Always use `IS NOT` (SQLite),
--      `IS DISTINCT FROM` (ANSI/PostgreSQL/Snowflake), or `NOT (a <=> b)` (Spark/Databricks).
--   3. Audit Preservation: Never overwrite original `insert_timestamp` on updates.
-- ============================================================================

DROP TABLE IF EXISTS dim_customer_scd2;
CREATE TABLE dim_customer_scd2 (
    surrogate_key INT PRIMARY KEY,
    customer_id INT NOT NULL,
    customer_name VARCHAR(100) NOT NULL,
    state_code VARCHAR(2),
    valid_from TEXT NOT NULL,
    valid_to TEXT NOT NULL,
    is_current INT NOT NULL
);

INSERT INTO dim_customer_scd2 VALUES
(1, 101, 'Alice Smith', 'NY', '2023-01-01', '9999-12-31', 1),
(3, 102, 'Bob Rivera',  NULL, '2023-06-01', '9999-12-31', 1);

-- Atomic SCD Type 2 transition (expire + insert in one ACID transaction)
-- Uses SQLite null-safe `IS NOT` (ANSI: `IS DISTINCT FROM`, Databricks: `NOT (<=>)`).
BEGIN TRANSACTION;

-- Step 1: Expire old active row ONLY when tracked attribute genuinely changed (null-safe)
UPDATE dim_customer_scd2
SET valid_to = '2024-05-01', is_current = 0
WHERE customer_id = 101
  AND is_current = 1
  AND state_code IS NOT 'CA';

-- Step 2: Insert new active version
INSERT INTO dim_customer_scd2 VALUES
(2, 101, 'Alice Smith', 'CA', '2024-05-01', '9999-12-31', 1);

-- Step 3: Demonstrate NULL -> value transition (caught by `IS NOT`, missed by `!=`)
UPDATE dim_customer_scd2
SET valid_to = '2024-05-01', is_current = 0
WHERE customer_id = 102
  AND is_current = 1
  AND state_code IS NOT 'TX';

INSERT INTO dim_customer_scd2 VALUES
(4, 102, 'Bob Rivera', 'TX', '2024-05-01', '9999-12-31', 1);

COMMIT;

-- --- [SOLUTION QUERY] ---
SELECT 
    surrogate_key,
    customer_id,
    state_code,
    valid_from,
    valid_to,
    is_current
FROM dim_customer_scd2
WHERE customer_id = 101
ORDER BY valid_from ASC;

-- --- [VERIFICATION / ASSERTION] ---
-- ASSERT: ROW_COUNT = 2
-- ASSERT: COL[state_code] = NY
