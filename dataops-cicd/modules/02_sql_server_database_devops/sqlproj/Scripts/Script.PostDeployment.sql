/*
 Post-Deployment Script Template
 Executed AFTER SqlPackage applies computed schema changes.
 Keep seed/reference data strictly idempotent via MERGE or IF NOT EXISTS.
 Note: Table DDL ([dbo].[TransactionStatusLookup]) lives declaratively in dbo/Tables/ so it is tracked in model.xml.
*/
PRINT N'Running Post-Deployment reference data sync for environment: $(DeployEnvironment)';

MERGE INTO [dbo].[TransactionStatusLookup] AS target
USING (
    VALUES
        (1, 'PENDING'),
        (2, 'SETTLED'),
        (3, 'REVERSED'),
        (4, 'FAILED')
) AS source ([StatusCode], [StatusName])
ON target.[StatusCode] = source.[StatusCode]
WHEN MATCHED AND target.[StatusName] <> source.[StatusName] THEN
    UPDATE SET target.[StatusName] = source.[StatusName]
WHEN NOT MATCHED BY TARGET THEN
    INSERT ([StatusCode], [StatusName])
    VALUES (source.[StatusCode], source.[StatusName]);

INSERT INTO [dbo].[DeploymentAuditLog] ([DeployEnvironment], [Phase])
VALUES (N'$(DeployEnvironment)', N'POST_DEPLOY');
GO
