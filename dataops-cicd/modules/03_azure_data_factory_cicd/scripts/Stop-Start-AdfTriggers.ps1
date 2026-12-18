<#
.SYNOPSIS
    Safely stops active Azure Data Factory triggers prior to ARM template deployment
    and selectively restarts them afterward.

.DESCRIPTION
    ARM template deployments fail when modifying an active (Started) ADF trigger.
    In -Action Stop mode, this script captures currently running triggers into a JSON
    manifest file and stops them cleanly. In -Action Start mode, it reads the manifest
    (or starts non-excluded triggers) so disabled/paused triggers remain stopped.

.PARAMETER ResourceGroupName
    Target Azure Resource Group containing the Data Factory.

.PARAMETER DataFactoryName
    Target Azure Data Factory instance name.

.PARAMETER Action
    Lifecycle operation: 'Stop' (pre-deployment) or 'Start' (post-deployment).

.PARAMETER StateManifestPath
    File path to persist/read the list of triggers that were active prior to deployment.

.PARAMETER ExcludeTriggers
    Optional array of trigger names that must NOT be restarted in the target environment.
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$ResourceGroupName,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$DataFactoryName,

    [Parameter(Mandatory = $true)]
    [ValidateSet('Stop', 'Start')]
    [string]$Action,

    [Parameter(Mandatory = $false)]
    [string]$StateManifestPath = './adf-active-triggers.json',

    [Parameter(Mandatory = $false)]
    [string[]]$ExcludeTriggers = @()
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "[$Action] Querying triggers in Data Factory '$DataFactoryName' (RG: '$ResourceGroupName')..."
$allTriggers = Get-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName

if ($Action -eq 'Stop') {
    $activeTriggers = @($allTriggers | Where-Object { $_.RuntimeState -eq 'Started' })
    $activeNames = @($activeTriggers | ForEach-Object { $_.Name })

    $manifestDir = Split-Path -Path $StateManifestPath -Parent
    if ($manifestDir -and -not (Test-Path -Path $manifestDir)) {
        New-Item -ItemType Directory -Path $manifestDir -Force | Out-Null
    }

    $activeNames | ConvertTo-Json -Depth 2 | Set-Content -Path $StateManifestPath -Encoding UTF8
    Write-Host "Recorded $($activeNames.Count) active trigger(s) to '$StateManifestPath'."

    foreach ($trigger in $activeTriggers) {
        if ($PSCmdlet.ShouldProcess($trigger.Name, 'Stop ADF Trigger')) {
            Write-Host "Stopping trigger '$($trigger.Name)'..."
            Stop-AzDataFactoryV2Trigger `
                -ResourceGroupName $ResourceGroupName `
                -DataFactoryName $DataFactoryName `
                -Name $trigger.Name `
                -Force | Out-Null
        }
    }
    Write-Host "Pre-deployment trigger stop complete."
}
elseif ($Action -eq 'Start') {
    if (-not (Test-Path -Path $StateManifestPath)) {
        Write-Warning "State manifest '$StateManifestPath' not found. No triggers will be auto-started."
        return
    }

    $rawJson = Get-Content -Path $StateManifestPath -Raw -Encoding UTF8
    $previouslyActive = @()
    if (-not [string]::IsNullOrWhiteSpace($rawJson)) {
        $parsed = $rawJson | ConvertFrom-Json
        if ($parsed -is [string]) {
            $previouslyActive = @($parsed)
        }
        elseif ($parsed) {
            $previouslyActive = @($parsed)
        }
    }

    $liveTriggerNames = @($allTriggers | ForEach-Object { $_.Name })

    foreach ($triggerName in $previouslyActive) {
        if ($ExcludeTriggers -contains $triggerName) {
            Write-Host "Skipping excluded trigger '$triggerName'."
            continue
        }
        if ($liveTriggerNames -notcontains $triggerName) {
            Write-Warning "Trigger '$triggerName' no longer exists in deployed factory; skipping start."
            continue
        }

        if ($PSCmdlet.ShouldProcess($triggerName, 'Start ADF Trigger')) {
            Write-Host "Starting trigger '$triggerName'..."
            Start-AzDataFactoryV2Trigger `
                -ResourceGroupName $ResourceGroupName `
                -DataFactoryName $DataFactoryName `
                -Name $triggerName `
                -Force | Out-Null
        }
    }
    Write-Host "Post-deployment trigger start complete."
}
