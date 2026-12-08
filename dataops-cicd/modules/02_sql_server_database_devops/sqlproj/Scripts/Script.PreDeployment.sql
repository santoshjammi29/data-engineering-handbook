/*
 Pre-Deployment Script Template
 Executed BEFORE SqlPackage applies computed schema changes.
 Must be strictly idempotent and avoid breaking active transactional workloads.
*/
PRINT N'Starting Pre-Deployment checks for environment: $(DeployEnvironment)';

IF OBJECT_ID(N'[dbo].[DeploymentAuditLog]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[DeploymentAuditLog]
    (
        [AuditId]          INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        [DeployEnvironment] NVARCHAR(32)     NOT NULL,
        [Phase]            NVARCHAR(32)      NOT NULL,
        [ExecutedAtUtc]    DATETIME2(3)      NOT NULL DEFAULT (SYSUTCDATETIME())
    );
END;

INSERT INTO [dbo].[DeploymentAuditLog] ([DeployEnvironment], [Phase])
VALUES (N'$(DeployEnvironment)', N'PRE_DEPLOY');
GO
