-- =============================================================================
-- Project 3: Enterprise Metadata-Driven ADF + Databricks Control Plane (ctrl.*)
-- =============================================================================
-- Normalized 3-table Azure SQL control schema:
--   1. ctrl.table_config : Declarative source-to-gold ingestion metadata
--   2. ctrl.watermark    : High-watermark state (advanced strictly from extracted
--                          MAX(watermark_column), NEVER SYSUTCDATETIME()!)
--   3. ctrl.audit_log    : Per-run, per-table observability & SLA audit trail
--
-- Production Guardrails:
--   - Use 24-hour ISO-8601 UTC format (`yyyy-MM-ddTHH:mm:ssZ`, NEVER 12-hour `hh:mm:ss`).
--   - Advance watermarks ONLY with the exact `MAX(watermark_column)` returned by
--     the extraction notebook (prevents silently skipping in-flight rows committed
--     between extraction start and `SYSUTCDATETIME()`).
--   - Use parameterized queries for `adf_run_id` lookups (prevents SQL injection
--     and string-concatenation bugs).
-- =============================================================================

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'ctrl')
    EXEC('CREATE SCHEMA ctrl');
GO

-- 1. Declarative Table Configuration
CREATE TABLE ctrl.table_config (
    table_id            INT IDENTITY(1,1) PRIMARY KEY,
    source_system       VARCHAR(50)  NOT NULL,  -- e.g. 'azure_sql', 'postgres', 'adls_csv'
    source_schema_name  VARCHAR(100) NULL,
    source_table_name   VARCHAR(100) NOT NULL,
    source_file_format  VARCHAR(20)  NULL,      -- 'parquet', 'csv', 'json', NULL for JDBC
    source_path         VARCHAR(500) NULL,
    bronze_table_name   VARCHAR(200) NOT NULL,
    silver_table_name   VARCHAR(200) NOT NULL,
    gold_table_name     VARCHAR(200) NULL,
    load_type           VARCHAR(10)  NOT NULL CHECK (load_type IN ('FULL', 'APPEND', 'MERGE')),
    watermark_column    VARCHAR(100) NULL,
    merge_keys          VARCHAR(500) NULL,      -- Comma-separated PK columns for MERGE
    stage               VARCHAR(30)  NOT NULL CHECK (stage IN ('SOURCE_TO_SILVER', 'SILVER_TO_GOLD')),
    is_active           BIT          NOT NULL DEFAULT 1,
    created_utc         DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- 2. High-Watermark State Table (1:1 with ctrl.table_config)
CREATE TABLE ctrl.watermark (
    table_id                INT          PRIMARY KEY REFERENCES ctrl.table_config(table_id),
    watermark_value         VARCHAR(64)  NOT NULL DEFAULT '1900-01-01T00:00:00Z',
    last_updated_utc        DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- 3. Pipeline Run Audit Trail
CREATE TABLE ctrl.audit_log (
    audit_id            BIGINT IDENTITY(1,1) PRIMARY KEY,
    adf_run_id          VARCHAR(100) NOT NULL,
    table_id            INT          NOT NULL REFERENCES ctrl.table_config(table_id),
    stage               VARCHAR(30)  NOT NULL,
    status              VARCHAR(20)  NOT NULL CHECK (status IN ('IN_PROGRESS', 'SUCCESS', 'FAILED', 'SKIPPED')),
    records_written     BIGINT       NULL,
    max_watermark_seen  VARCHAR(64)  NULL,
    error_message       NVARCHAR(2000) NULL,
    start_time_utc      DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
    end_time_utc        DATETIME2(3) NULL
);
GO

CREATE INDEX IX_audit_log_run_status ON ctrl.audit_log (adf_run_id, status);
GO

-- 4. Safe Atomic Watermark Advancement Stored Procedure
-- Advances watermark ONLY if @extracted_max_watermark is non-null and strictly
-- greater than the stored watermark (idempotent on retries, zero missed rows).
CREATE OR ALTER PROCEDURE ctrl.usp_advance_watermark
    @table_id                INT,
    @extracted_max_watermark VARCHAR(64)
AS
BEGIN
    SET NOCOUNT ON;
    IF @extracted_max_watermark IS NULL OR LTRIM(RTRIM(@extracted_max_watermark)) = ''
        RETURN;

    UPDATE ctrl.watermark
    SET
        watermark_value  = @extracted_max_watermark,
        last_updated_utc = SYSUTCDATETIME()
    WHERE table_id = @table_id
      AND @extracted_max_watermark > watermark_value;
END;
GO

-- 5. Parameterized Run-Summary Query (for Logic Apps / Teams / PagerDuty Alerts)
-- Usage: EXEC ctrl.usp_get_run_summary @adf_run_id = '@{pipeline().RunId}';
CREATE OR ALTER PROCEDURE ctrl.usp_get_run_summary
    @adf_run_id VARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        @adf_run_id                                                   AS adf_run_id,
        COUNT(*)                                                      AS total_tables,
        SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)           AS succeeded_count,
        SUM(CASE WHEN status = 'FAILED'  THEN 1 ELSE 0 END)           AS failed_count,
        SUM(COALESCE(records_written, 0))                             AS total_records_written,
        MIN(start_time_utc)                                           AS run_start_utc,
        MAX(end_time_utc)                                             AS run_end_utc
    FROM ctrl.audit_log
    WHERE adf_run_id = @adf_run_id;
END;
GO
