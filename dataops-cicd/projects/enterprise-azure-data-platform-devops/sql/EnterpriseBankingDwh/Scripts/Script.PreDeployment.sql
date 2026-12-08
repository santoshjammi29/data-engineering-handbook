/*
 Pre-Deployment Script: EnterpriseBankingDwh
 Executed BEFORE SqlPackage applies schema changes.
 Must remain strictly idempotent across repeated deployments.
*/
PRINT N'Starting Pre-Deployment checks for $(DatabaseName) in environment $(EnvironmentName)...';

IF OBJECT_ID(N'[dbo].[DeploymentAuditLog]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[DeploymentAuditLog]
    (
        [AuditId]        BIGINT IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [EnvironmentName] NVARCHAR(32)         NOT NULL,
        [ReleaseVersion]  NVARCHAR(64)         NOT NULL,
        [Phase]           NVARCHAR(32)         NOT NULL,
        [ExecutedUtc]     DATETIME2(3)         NOT NULL DEFAULT (SYSUTCDATETIME())
    );
END;

INSERT INTO [dbo].[DeploymentAuditLog] ([EnvironmentName], [ReleaseVersion], [Phase])
VALUES (N'$(EnvironmentName)', N'$(ReleaseVersion)', N'PRE_DEPLOY');
GO
