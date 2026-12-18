CREATE TABLE [dbo].[TransactionStatusLookup]
(
    [StatusCode] TINYINT     NOT NULL CONSTRAINT [PK_TransactionStatusLookup] PRIMARY KEY,
    [StatusName] VARCHAR(32) NOT NULL
);
GO
