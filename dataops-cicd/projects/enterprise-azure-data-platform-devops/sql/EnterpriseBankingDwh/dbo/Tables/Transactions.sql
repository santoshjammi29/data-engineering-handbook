CREATE TABLE [dbo].[Transactions]
(
    [TransactionId]       BIGINT IDENTITY(1, 1) NOT NULL,
    [TransactionRef]      UNIQUEIDENTIFIER      NOT NULL,
    [AccountKey]          NVARCHAR(64)          NOT NULL,
    [CounterpartyKey]     NVARCHAR(64)          NULL,
    [PostingDate]         DATE                  NOT NULL,
    [CurrencyCode]        CHAR(3)               NOT NULL,
    [AmountMinorUnits]    BIGINT                NOT NULL,
    [SettlementStatus]    VARCHAR(20)           NOT NULL CONSTRAINT [DF_Transactions_Status] DEFAULT ('PENDING'),
    [SourceSystem]        VARCHAR(32)           NOT NULL,
    [IngestionBatchId]    UNIQUEIDENTIFIER      NOT NULL,
    [CreatedUtc]          DATETIME2(3)          NOT NULL CONSTRAINT [DF_Transactions_CreatedUtc] DEFAULT (SYSUTCDATETIME()),
    [UpdatedUtc]          DATETIME2(3)          NOT NULL CONSTRAINT [DF_Transactions_UpdatedUtc] DEFAULT (SYSUTCDATETIME()),

    CONSTRAINT [PK_Transactions] PRIMARY KEY CLUSTERED ([TransactionId] ASC),
    CONSTRAINT [UQ_Transactions_TransactionRef] UNIQUE NONCLUSTERED ([TransactionRef] ASC),
    CONSTRAINT [CK_Transactions_CurrencyCode] CHECK (LEN([CurrencyCode]) = 3),
    CONSTRAINT [CK_Transactions_Status] CHECK ([SettlementStatus] IN ('PENDING', 'SETTLED', 'REVERSED', 'REJECTED'))
);
GO

CREATE NONCLUSTERED INDEX [IX_Transactions_PostingDate_Status]
    ON [dbo].[Transactions] ([PostingDate] ASC, [SettlementStatus] ASC)
    INCLUDE ([AccountKey], [CurrencyCode], [AmountMinorUnits]);
GO
