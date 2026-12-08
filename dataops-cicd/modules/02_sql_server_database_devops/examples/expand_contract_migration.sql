-- =============================================================================
-- Expand-and-Contract Zero-Downtime Migration Example (Azure SQL / SQL Server)
-- Scenario: Safely replace legacy column [AccountReference] VARCHAR(36)
--           with [CustomerAccountKey] CHAR(36) + [TenantPartitionCode] VARCHAR(16)
-- Why: Direct DROP/RENAME inside a DACPAC breaks running readers/writers and
--      cannot be automatically reversed by re-publishing an older DACPAC.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- RELEASE N (EXPAND): Additive, backward-compatible schema + throttled backfill
-- Deploy via DACPAC v1.4.0 (BlockOnPossibleDataLoss=True succeeds cleanly)
-- -----------------------------------------------------------------------------
-- 1. Add nullable target columns in dbo/Tables/CustomerTransactions.sql:
ALTER TABLE [dbo].[CustomerTransactions]
ADD
    [CustomerAccountKey]  CHAR(36)    NULL,
    [TenantPartitionCode] VARCHAR(16) NULL;
GO

-- 2. Keep legacy writers and new readers synchronized during transition window
CREATE OR ALTER TRIGGER [dbo].[TR_CustomerTransactions_DualWrite]
ON [dbo].[CustomerTransactions]
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF TRIGGER_NESTLEVEL() > 1 RETURN;

    UPDATE t
    SET
        t.[CustomerAccountKey]  = COALESCE(i.[CustomerAccountKey], LEFT(i.[AccountReference], 36), '00000000-0000-0000-0000-000000000000'),
        t.[TenantPartitionCode] = COALESCE(i.[TenantPartitionCode], 'DEFAULT_TENANT'),
        t.[AccountReference]    = COALESCE(i.[AccountReference], i.[CustomerAccountKey], '00000000-0000-0000-0000-000000000000')
    FROM [dbo].[CustomerTransactions] AS t
    INNER JOIN inserted AS i ON t.[TransactionId] = i.[TransactionId];
END;
GO

-- 3. Throttled batched backfill (avoids Azure SQL transaction log saturation / lock escalation)
DECLARE @BatchSize INT = 5000;
DECLARE @RowsAffected INT = 1;

WHILE @RowsAffected > 0
BEGIN
    UPDATE TOP (@BatchSize) [dbo].[CustomerTransactions]
    SET
        [CustomerAccountKey]  = COALESCE(LEFT([AccountReference], 36), '00000000-0000-0000-0000-000000000000'),
        [TenantPartitionCode] = COALESCE([TenantPartitionCode], 'DEFAULT_TENANT')
    WHERE [CustomerAccountKey] IS NULL;

    SET @RowsAffected = @@ROWCOUNT;
    WAITFOR DELAY '00:00:00.250'; -- Yield I/O & log throughput between batches
END;
GO

-- -----------------------------------------------------------------------------
-- RELEASE N+1 (CUTOVER): Switch ETL/Stored Procs/APIs to read new columns
-- Deploy via DACPAC v1.5.0; monitor for 7-14 days (safe rollback window)
-- -----------------------------------------------------------------------------
-- Application & stored procedures now read/write [CustomerAccountKey] & [TenantPartitionCode].
-- If a bug occurs in v1.5.0, rolling back app code to v1.4.0 continues working seamlessly.

-- -----------------------------------------------------------------------------
-- RELEASE N+2 (CONTRACT): Remove dual-write trigger and deprecated column
-- Deploy via DACPAC v1.6.0 ONLY after rollback window closes & PITR backup verified
-- NOTE: In DACPAC deployments with BlockOnPossibleDataLoss=True, the explicit
--       DROP COLUMN below MUST execute in Script.PreDeployment.sql (before
--       SqlPackage compares target vs model.xml), OR in an out-of-band pre-step
--       before publishing the Contract DACPAC that removes [AccountReference].
-- -----------------------------------------------------------------------------
IF OBJECT_ID(N'[dbo].[TR_CustomerTransactions_DualWrite]', N'TR') IS NOT NULL
    DROP TRIGGER [dbo].[TR_CustomerTransactions_DualWrite];
GO

-- Verify zero NULLs remain before enforcing NOT NULL constraint
IF EXISTS (SELECT 1 FROM [dbo].[CustomerTransactions] WHERE [CustomerAccountKey] IS NULL)
    THROW 50001, 'Contract aborted: NULL CustomerAccountKey rows remain.', 1;

ALTER TABLE [dbo].[CustomerTransactions]
ALTER COLUMN [CustomerAccountKey] CHAR(36) NOT NULL;
GO

-- Remove deprecated column explicitly in PreDeployment or controlled Contract release
-- (Never rely on implicit DACPAC drops with BlockOnPossibleDataLoss=False in PROD)
IF COL_LENGTH(N'[dbo].[CustomerTransactions]', N'AccountReference') IS NOT NULL
BEGIN
    -- Drop dependent legacy index first if present
    IF EXISTS (
        SELECT 1 FROM sys.indexes
        WHERE name = N'IX_CustomerTransactions_Account_Date'
          AND object_id = OBJECT_ID(N'[dbo].[CustomerTransactions]')
    )
        DROP INDEX [IX_CustomerTransactions_Account_Date] ON [dbo].[CustomerTransactions];

    ALTER TABLE [dbo].[CustomerTransactions]
    DROP COLUMN [AccountReference];
END;
GO
