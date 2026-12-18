CREATE TABLE [dbo].[CustomerTransactions]
(
    [TransactionId]       BIGINT IDENTITY(1,1) NOT NULL,
    [AccountReference]    VARCHAR(36)          NOT NULL,
    [TransactionDateUtc]  DATETIME2(3)         NOT NULL,
    [CurrencyCode]        CHAR(3)              NOT NULL,
    [AmountMinorUnits]    BIGINT               NOT NULL,
    [StatusCode]          TINYINT              NOT NULL,
    [CreatedUtc]          DATETIME2(3)         NOT NULL CONSTRAINT [DF_CustomerTransactions_CreatedUtc] DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT [PK_CustomerTransactions] PRIMARY KEY CLUSTERED ([TransactionId] ASC)
);
GO

CREATE NONCLUSTERED INDEX [IX_CustomerTransactions_Account_Date]
    ON [dbo].[CustomerTransactions] ([AccountReference] ASC, [TransactionDateUtc] DESC)
    INCLUDE ([CurrencyCode], [AmountMinorUnits], [StatusCode]);
GO
