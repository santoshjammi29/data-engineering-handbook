/*
 Post-Deployment Script: EnterpriseBankingDwh
 Executed AFTER SqlPackage completes schema synchronization.
 Must remain strictly idempotent (use MERGE or IF NOT EXISTS).
*/
PRINT N'Executing Post-Deployment reference checks for $(DatabaseName) in environment $(EnvironmentName)...';

IF OBJECT_ID(N'[dbo].[DeploymentAuditLog]', N'U') IS NOT NULL
BEGIN
    INSERT INTO [dbo].[DeploymentAuditLog] ([EnvironmentName], [ReleaseVersion], [Phase])
    VALUES (N'$(EnvironmentName)', N'$(ReleaseVersion)', N'POST_DEPLOY');
END;
GO
