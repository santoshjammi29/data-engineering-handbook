# 🚨 Production Runbook 11: Azure SQL Database Permission, Entra Identity & Network Failures

> **Incident Severity**: `SEV-1`  
> **Domain**: Database Security, Microsoft Entra ID & Private Networking  
> **Target Systems**: Azure SQL Database / SQL Managed Instance, Microsoft Entra External/Managed Identities, Private Endpoints, Azure SQL Firewalls  
> **Objective**: Diagnose and resolve `Login failed for user '<token-identified principal>'` (`18456`), missing contained database user mappings, Private Endpoint DNS/firewall blocks (`40613`/`40615`), and DACPAC-dropped database permissions.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Pipeline,<br/>ADF, or App Fails<br/>Connecting to Azure<br/>SQL Database"] --> ErrCode{"SQL Error Code /<br/>Symptom?"}

    ErrCode -->|"Cannot open server<br/>requested by login<br/>/ Client IP not<br/>allowed (40615)"| CheckNetwork["Step 1: Inspect<br/>Private Endpoint DNS,<br/>Public Network Access,<br/>and Firewall Rules"]
    ErrCode -->|"Login failed for user<br/>token-identified<br/>principal (18456)"| CheckEntraUser["Step 1: Verify Entra<br/>Admin Set and<br/>CREATE USER FROM<br/>EXTERNAL PROVIDER"]
    ErrCode -->|"The SELECT /<br/>EXECUTE permission<br/>was denied (229)"| CheckRoles["Step 1: Inspect<br/>sys.database_role_members<br/>and Check if DACPAC<br/>Dropped Users"]
    ErrCode -->|"Only Azure AD auth<br/>supported (40914 /<br/>18456)"| CheckAuthOnly["Step 1: Confirm SQL<br/>Auth Disabled and<br/>Switch Client to Entra<br/>Token Auth"]

    CheckNetwork --> FixDNS["Verify<br/>privatelink.database.windows.net<br/>DNS and Private Endpoint<br/>Subnet Route"]
    CheckEntraUser --> CreateUser["Create Contained Entra<br/>User with Correct<br/>Object ID / App Name"]
    CheckRoles --> GrantRole["Grant Scoped Schema<br/>Role and Exclude Users<br/>in publish.xml"]
    CheckAuthOnly --> UseMSI["Switch Connection<br/>String to Active<br/>Directory Managed<br/>Identity / Default"]
```

---

## 1. Incident Description

In enterprise Azure Data platforms, SQL Authentication (static username/password) is disabled in favor of **Microsoft Entra-only authentication** combined with **Managed Identities (MI)** for Azure Data Factory, Logic Apps, Databricks, AKS pods, and **Workload Identity Federation (WIF)** Service Principals for Azure DevOps pipelines, all communicating over **Azure Private Link**.

Connectivity and permission failures typically stem from four failure modes:
1. **Missing Contained Entra User**: The Managed Identity or Azure DevOps Service Principal has Azure RBAC on the subscription, which grants *control-plane* management only—not *data-plane* SQL access. Without `CREATE USER [<identity>] FROM EXTERNAL PROVIDER`, login fails (`18456`).
2. **DACPAC Accidentally Dropped Runtime Users**: Running `SqlPackage` with `DropObjectsNotInSource=true` without excluding `Users`/`RoleMembership` drops Managed Identity users that were created outside `.sqlproj`.
3. **Directory Readers / Identity Resolution Failure**: Creating an Entra user from SQL fails if the Azure SQL Server's system-assigned identity lacks **Directory Readers** permission (or equivalent Graph `User.Read.All` / `GroupMember.Read.All`).
4. **Private Link DNS or Firewall Block**: A runner resolves `myserver.database.windows.net` to a public IP instead of `10.x.x.x` (`privatelink.database.windows.net`), hitting `Public network access is disabled`.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production ETL (ADF/Databricks), Logic Apps, or live API services locked out of Azure SQL Database (`18456` / `40615` / `229`). | 15 minutes | PagerDuty + DBA & IAM On-Call |
| **`SEV-2` (High)** | CI/CD Azure DevOps deployment SP blocked from deploying DACPAC to Staging/Prod due to permissions or firewall. | 30 minutes | `#dataops-alerts` + Database Admin |
| **`SEV-3` (Medium)** | Individual engineer or Dev environment MI missing `db_datareader` on a non-prod database. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- `SqlClient` / `SqlPackage` / ADF Copy Activity fails with:
  - `Login failed for user '<token-identified principal>'.` (Error `18456`, State `1` or `132`)
  - `Server '<server>.database.windows.net' is configured to disallow SQL Authentication.`
  - `Reason: An instance-specific error occurred while establishing a connection to SQL Server. Client with IP address 'x.x.x.x' is not allowed to access the server.` (Error `40615`)
  - `Cannot open server '<server>' requested by the login. Public network access is disabled.`
  - `Msg 229: The EXECUTE permission was denied on the object 'usp_MergeOrders', database 'EnterpriseDW', schema 'dbo'.`

---

## 4. Immediate Containment

1. **Do NOT Enable Public Network Access `0.0.0.0/0` in Production**: Never open the Azure SQL Server to `Allow Azure services` (`0.0.0.0`) or `0.0.0.0-255.255.255.255` as a workaround; fix the Private Endpoint DNS or deploy from the VNet-injected self-hosted agent pool.
2. **Do NOT Re-Enable SQL Authentication**: Keep `enable_entra_only_authentication = true` enforced; fix the Managed Identity / Entra group mapping instead.
3. **Check Recent DACPAC Runs**: If permissions vanished immediately after a release, inspect the most recent `SqlPackage` log for `DROP USER` statements.

---

## 5. Diagnostic Commands

### SQL (Inspect Contained Entra Users, Roles & Active Connections)
```sql
-- 1. List all contained Entra database users/groups and their authentication types
SELECT
    dp.name AS principal_name,
    dp.type_desc,
    dp.authentication_type_desc,
    dp.sid,
    dp.create_date
FROM sys.database_principals dp
WHERE dp.type IN ('E', 'X') -- E = External User/App, X = External Group
ORDER BY dp.name;

-- 2. Inspect effective database role memberships
SELECT
    r.name AS role_name,
    m.name AS member_name,
    m.type_desc
FROM sys.database_role_members drm
JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
ORDER BY r.name, m.name;

-- 3. Verify explicit schema/object permissions (SELECT, INSERT, UPDATE, EXECUTE)
SELECT
    pr.name AS principal_name,
    pe.permission_name,
    pe.state_desc,
    OBJECT_SCHEMA_NAME(pe.major_id) + '.' + OBJECT_NAME(pe.major_id) AS object_name
FROM sys.database_permissions pe
JOIN sys.database_principals pr ON pe.grantee_principal_id = pr.principal_id
WHERE pr.type IN ('E', 'X');
```

### Azure CLI (Verify Entra Admin, Entra-Only Auth, Private Endpoints & Firewall)
```bash
# 1. Inspect Azure SQL Server Entra Admin, Entra-only auth, and Public Network Access
az sql server show \
  --resource-group "<RG_NAME>" \
  --name "<SQL_SERVER_NAME>" \
  --query "{name:name, publicAccess:publicNetworkAccess, entraAdmin:administrators.login, entraOnly:administrators.azureADOnlyAuthentication}" \
  -o json

# 2. Check Private Endpoint connections approved on the SQL Server
az network private-endpoint-connection list \
  --id "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.Sql/servers/<SQL_SERVER_NAME>" \
  --query "[].{Name:name, Status:properties.privateLinkServiceConnectionState.status, Endpoint:properties.privateEndpoint.id}" \
  -o table

# 3. Check Azure SQL firewall rules (should be empty in Private-Link-only Prod)
az sql server firewall-rule list --resource-group "<RG_NAME>" --server "<SQL_SERVER_NAME>" -o table
```

### Bash (Verify Private Link DNS Resolution from Self-Hosted Agent)
```bash
# Confirm FQDN resolves to private 10.x/172.x CNAME privatelink.database.windows.net, NOT public IP
nslookup <SQL_SERVER_NAME>.database.windows.net
dig +short <SQL_SERVER_NAME>.database.windows.net
nc -zv <SQL_SERVER_NAME>.database.windows.net 1433
```

### PowerShell (Test Entra Token Retrieval & SQL Connectivity from Agent)
```powershell
# Acquire an Azure SQL Entra access token via Az CLI / Managed Identity and verify connection
$token = az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv
$conn = New-Object System.Data.SqlClient.SqlConnection
$conn.ConnectionString = "Server=tcp:<SQL_SERVER_NAME>.database.windows.net,1433;Initial Catalog=<DB_NAME>;Encrypt=True;TrustServerCertificate=False;Connection Timeout=15;"
$conn.AccessToken = $token
$conn.Open()
$conn.State
$conn.Close()
```

---

## 6. Logs and Telemetry to Inspect

- **Azure SQL `SQLSecurityAuditEvents` (Log Analytics KQL)**:
  ```kusto
  AzureDiagnostics
  | where Category == "SQLSecurityAuditEvents"
  | where TimeGenerated > ago(2h)
  | where action_id_s in ("LGIF", "ALTR", "GDR") // Login failed, Alter, Grant/Deny/Revoke
  | project TimeGenerated, server_principal_name_s, database_principal_name_s, client_ip_s, statement_s, succeeded_s
  | order by TimeGenerated desc
  ```
- **Entra ID `AADServicePrincipalSignInLogs`**: Verify whether the Managed Identity or Service Principal successfully requested a token for resource `022907d3-0f1b-48f7-badc-1ba6abab6d66` (Azure SQL Database).

---

## 7. Root Cause Possibilities

1. **Missing Contained Database User**: The ADF Managed Identity, Logic App MI, or Azure DevOps WIF Service Principal was never created inside the target database (`CREATE USER ... FROM EXTERNAL PROVIDER`).
2. **DACPAC Dropped Runtime Users**: `SqlPackage` executed with `DropObjectsNotInSource=true` and `Users`/`RoleMembership` were not excluded (nor declared in `.sqlproj`).
3. **Non-Unique Entra Display Name Collision**: Two App Registrations share the same display name, causing `CREATE USER [app-name] FROM EXTERNAL PROVIDER` to fail; must use an Entra Security Group or explicit `OBJECT_ID` / `SID`.
4. **Private DNS Zone Link Missing**: The self-hosted agent VNet or ADF Managed VNet lacks a Virtual Network Link to `privatelink.database.windows.net`, resolving to public internet IP and failing with `40615`.

---

## 8. Recovery Steps

### Step 1: Provision Entra Group / Managed Identity User Idempotently (SQL)
Prefer **Entra Security Groups** over individual App names so group membership changes do not require DDL deployments:
```sql
-- Connect as Entra Admin Group member and create contained database users safely
IF DATABASE_PRINCIPAL_ID('sg-dataops-prod-writers') IS NULL
BEGIN
    CREATE USER [sg-dataops-prod-writers] FROM EXTERNAL PROVIDER;
END
ALTER ROLE [db_datareader] ADD MEMBER [sg-dataops-prod-writers];
ALTER ROLE [db_datawriter] ADD MEMBER [sg-dataops-prod-writers];
GRANT EXECUTE ON SCHEMA::[dbo] TO [sg-dataops-prod-writers];

-- Grant CI/CD deployment identity least-privilege DDL rights
IF DATABASE_PRINCIPAL_ID('sp-azdo-prod-deployer') IS NULL
BEGIN
    CREATE USER [sp-azdo-prod-deployer] FROM EXTERNAL PROVIDER;
END
ALTER ROLE [db_ddladmin] ADD MEMBER [sp-azdo-prod-deployer];
```

### Step 2: Prevent DACPAC from Dropping Runtime Entra Users
In `prod.publish.xml` (or `SqlPackage` flags):
```xml
<PropertyGroup>
  <ExcludeObjectTypes>Users;Logins;RoleMembership;Permissions</ExcludeObjectTypes>
  <DropObjectsNotInSource>False</DropObjectsNotInSource>
</PropertyGroup>
```

### Step 3: Repair Missing Private Endpoint or Managed Private Endpoint
- For **Self-Hosted Agent VNet**: Link the agent VNet to the hub `privatelink.database.windows.net` Private DNS Zone.
- For **ADF Managed VNet**: Create and **Approve** the Managed Private Endpoint targeting `<SQL_SERVER_NAME>`.

---

## 9. Validation Steps

- [ ] `nslookup <SQL_SERVER_NAME>.database.windows.net` from the agent/app subnet resolves to a private `10.x.x.x` IP.
- [ ] `Invoke-Sqlcmd` / `sqlpackage` / ADF `Test Connection` authenticates cleanly via Entra token without SQL passwords.
- [ ] `sys.database_principals` and `sys.database_role_members` confirm expected Entra groups and Managed Identities retain required roles.

---

## 10. Prevention Measures

- **Entra Group-Based SQL Access**: Map Azure SQL roles (`db_datareader`, `db_datawriter`, `db_executor`) to Entra Security Groups managed via Terraform/Entra PIM, rather than individual SPs.
- **Idempotent Permission Bootstrap**: Run an idempotent SQL bootstrap job after DB provisioning (`PostProvision`) and exclude `Users;RoleMembership` from application `.dacpac` publishes.
- **Enforce Private Link + Entra-Only Auth via Azure Policy**: Deny `publicNetworkAccess == Enabled` and SQL Auth on all production SQL servers.

---

## 11. Escalation Criteria

- Escalate to **Database Security & Cloud Network Architect (`SEV-1`)** if:
  - `CREATE USER ... FROM EXTERNAL PROVIDER` fails with Entra Directory Readers permission error (`Msg 33134`).
  - Hub Private DNS forwarding across peered spokes is resolving `database.windows.net` to public IPs.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Azure SQL Permission / Connectivity Incident
- **Incident ID**: INC-YYYY-XXXX
- **Server / Database**: `<sql_server>/<db_name>`
- **Failing Identity**: `<Managed Identity / WIF SP / Entra Group>`
- **Root Cause**: [Missing contained user / DACPAC user drop / Private DNS gap / Firewall]
- **Action Items**:
  1. [ ] Exclude `Users;RoleMembership;Permissions` in `prod.publish.xml` (or declare declaratively).
  2. [ ] Migrate direct SP access to Entra Security Group mapping.
```
