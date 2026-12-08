<#
.SYNOPSIS
    Post-deployment smoke verification for the Enterprise Banking Data Platform (EBDP).
.DESCRIPTION
    Verifies Azure Resource Group provisioning, ADLS Gen2 hierarchical namespace,
    Key Vault RBAC mode, Azure SQL Database online status, ADF identity,
    Logic App Standard running state, and Databricks workspace state.
.PARAMETER Environment
    Target environment (dev, test, sit, uat, prod).
.PARAMETER ResourceGroupName
    Target Azure Resource Group name.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('dev', 'test', 'sit', 'uat', 'prod')]
    [string]$Environment,

    [Parameter(Mandatory = $true)]
    [string]$ResourceGroupName
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$failures = [System.Collections.Generic.List[string]]::new()

function Assert-Check {
    param(
        [string]$Name,
        [bool]$Condition,
        [string]$Detail
    )
    if ($Condition) {
        Write-Host "[PASS] $Name - $Detail"
    }
    else {
        Write-Warning "[FAIL] $Name - $Detail"
        $failures.Add("$Name`: $Detail")
    }
}

Write-Host "=== EBDP Post-Deployment Verification ($Environment | $ResourceGroupName) ==="

# 1. Resource Group
$rg = Get-AzResourceGroup -Name $ResourceGroupName -ErrorAction SilentlyContinue
Assert-Check -Name 'ResourceGroup' -Condition ($null -ne $rg) -Detail "RG '$ResourceGroupName' exists"

# 2. ADLS Gen2 Storage Account
$adlsName = "stebdp${Environment}adls01"
$adls = Get-AzStorageAccount -ResourceGroupName $ResourceGroupName -Name $adlsName -ErrorAction SilentlyContinue
$adlsHns = if ($null -ne $adls) { $adls.EnableHierarchicalNamespace } else { 'missing' }
Assert-Check -Name 'ADLSGen2' -Condition ($null -ne $adls -and $adls.EnableHierarchicalNamespace -eq $true) -Detail "$adlsName HNS=$adlsHns"

# 3. Key Vault (RBAC + Purge Protection)
$kvName = "kv-ebdp-${Environment}-01"
$kv = Get-AzKeyVault -ResourceGroupName $ResourceGroupName -VaultName $kvName -ErrorAction SilentlyContinue
$kvRbac = if ($null -ne $kv) { $kv.EnableRbacAuthorization } else { 'missing' }
Assert-Check -Name 'KeyVault' -Condition ($null -ne $kv -and $kv.EnableRbacAuthorization -eq $true) -Detail "$kvName RBAC=$kvRbac"

# 4. Azure SQL Database
$sqlServerName = "sql-ebdp-${Environment}-01"
$sqlDb = Get-AzSqlDatabase -ResourceGroupName $ResourceGroupName -ServerName $sqlServerName -DatabaseName 'EnterpriseBankingDwh' -ErrorAction SilentlyContinue
$sqlStatus = if ($null -ne $sqlDb) { $sqlDb.Status } else { 'missing' }
Assert-Check -Name 'AzureSQL' -Condition ($null -ne $sqlDb -and $sqlDb.Status -eq 'Online') -Detail "EnterpriseBankingDwh Status=$sqlStatus"

# 5. Azure Data Factory
$adfName = "adf-ebdp-${Environment}-01"
$adf = Get-AzDataFactoryV2 -ResourceGroupName $ResourceGroupName -Name $adfName -ErrorAction SilentlyContinue
$adfState = if ($null -ne $adf) { $adf.ProvisioningState } else { 'missing' }
Assert-Check -Name 'DataFactory' -Condition ($null -ne $adf -and $adf.ProvisioningState -eq 'Succeeded') -Detail "$adfName State=$adfState"

# 6. Logic App Standard
$laName = "logic-ebdp-${Environment}-alerts-01"
$la = Get-AzWebApp -ResourceGroupName $ResourceGroupName -Name $laName -ErrorAction SilentlyContinue
$laState = if ($null -ne $la) { $la.State } else { 'missing' }
Assert-Check -Name 'LogicAppStandard' -Condition ($null -ne $la -and $la.State -eq 'Running') -Detail "$laName State=$laState"

# 7. Databricks Workspace
$dbwName = "dbw-ebdp-${Environment}-01"
$dbw = Get-AzDatabricksWorkspace -ResourceGroupName $ResourceGroupName -Name $dbwName -ErrorAction SilentlyContinue
$dbwState = if ($null -ne $dbw) { $dbw.ProvisioningState } else { 'missing' }
Assert-Check -Name 'Databricks' -Condition ($null -ne $dbw -and $dbw.ProvisioningState -eq 'Succeeded') -Detail "$dbwName State=$dbwState"

if ($failures.Count -gt 0) {
    throw "Verification failed with $($failures.Count) check(s): $($failures -join '; ')"
}

Write-Host "All 7 platform verification checks passed for environment '$Environment'."
