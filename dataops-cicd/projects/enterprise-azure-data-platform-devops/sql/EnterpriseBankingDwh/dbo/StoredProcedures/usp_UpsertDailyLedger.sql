CREATE PROCEDURE [dbo].[usp_UpsertDailyLedger]
    @PostingDate      DATE,
    @IngestionBatchId UNIQUEIDENTIFIER
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        ;WITH DailySummary AS (
            SELECT
                [PostingDate],
                [CurrencyCode],
                COUNT_BIG(*) AS [TransactionCount],
                SUM(CASE WHEN [SettlementStatus] = 'SETTLED' THEN [AmountMinorUnits] ELSE 0 END) AS [SettledAmountMinorUnits]
            FROM [dbo].[Transactions]
            WHERE [PostingDate] = @PostingDate
            GROUP BY [PostingDate], [CurrencyCode]
        )
        SELECT
            [PostingDate],
            [CurrencyCode],
            [TransactionCount],
            [SettledAmountMinorUnits],
            @IngestionBatchId AS [VerifiedBatchId],
            SYSUTCDATETIME()  AS [AuditedUtc]
        FROM DailySummary;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO
