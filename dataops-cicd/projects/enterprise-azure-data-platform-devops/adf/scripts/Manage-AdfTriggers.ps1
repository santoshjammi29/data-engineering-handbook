<#
.SYNOPSIS
    Stops or restarts Azure Data Factory triggers safely around ARM template deployments.
.DESCRIPTION
    Azure Data Factory ARM deployments fail if an active trigger differs from the template
    definition. Pre-deployment stops active triggers; post-deployment removes orphaned
    triggers (optional) and starts triggers listed in the deployed ARM template.
.PARAMETER ResourceGroupName
    Target Azure Resource Group containing the Data Factory.
.PARAMETER DataFactoryName
    Target Azure Data Factory name.
.PARAMETER ArmTemplateFile
    Path to the compiled ARMTemplateForFactory.json (required for Start/Cleanup phase).
.PARAMETER Action
    Operation to execute: Stop or Start.
.PARAMETER DeleteOrphanedResources
    When specified during Start, removes triggers/pipelines present in target ADF but absent from ARM template.
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [string]$ResourceGroupName,

    [Parameter(Mandatory = $true)]
    [string]$DataFactoryName,

    [Parameter(Mandatory = $false)]
    [string]$ArmTemplateFile,

    [Parameter(Mandatory = $true)]
    [ValidateSet('Stop', 'Start')]
    [string]$Action,

    [Parameter(Mandatory = $false)]
    [switch]$DeleteOrphanedResources
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "[$Action] Managing triggers for Data Factory '$DataFactoryName' in '$ResourceGroupName'..."

$existingTriggers = Get-AzDataFactoryV2Trigger `
    -ResourceGroupName $ResourceGroupName `
    -DataFactoryName $DataFactoryName

if ($Action -eq 'Stop') {
    $startedTriggers = $existingTriggers | Where-Object { $_.RuntimeState -eq 'Started' }
    if (-not $startedTriggers) {
        Write-Host 'No active triggers found. Safe to proceed with ARM deployment.'
        return
    }

    foreach ($trigger in $startedTriggers) {
        if ($PSCmdlet.ShouldProcess($trigger.Name, 'Stop ADF Trigger')) {
            Write-Host "Stopping trigger: $($trigger.Name)"
            Stop-AzDataFactoryV2Trigger `
                -ResourceGroupName $ResourceGroupName `
                -DataFactoryName $DataFactoryName `
                -Name $trigger.Name `
                -Force | Out-Null
        }
    }
    Write-Host 'All active triggers stopped cleanly.'
    return
}

if ($Action -eq 'Start') {
    if (-not $ArmTemplateFile -or -not (Test-Path -Path $ArmTemplateFile)) {
        throw "ArmTemplateFile is required and must exist for Action='Start'. Provided: '$ArmTemplateFile'"
    }

    $armJson = Get-Content -Path $ArmTemplateFile -Raw | ConvertFrom-Json
    $templateTriggerNames = @(
        $armJson.resources |
        Where-Object { $_.type -eq 'Microsoft.DataFactory/factories/triggers' } |
        ForEach-Object {
            # Format: [concat(parameters('factoryName'), '/TriggerName')]
            if ($_.name -match "/([^/']+)'\]") { $Matches[1] }
        }
    )

    if ($DeleteOrphanedResources) {
        $orphans = $existingTriggers | Where-Object { $templateTriggerNames -notcontains $_.Name }
        foreach ($orphan in $orphans) {
            if ($PSCmdlet.ShouldProcess($orphan.Name, 'Remove Orphaned ADF Trigger')) {
                Write-Warning "Removing orphaned trigger not present in Git ARM template: $($orphan.Name)"
                Remove-AzDataFactoryV2Trigger `
                    -ResourceGroupName $ResourceGroupName `
                    -DataFactoryName $DataFactoryName `
                    -Name $orphan.Name `
                    -Force | Out-Null
            }
        }
    }

    $triggersToStart = Get-AzDataFactoryV2Trigger `
        -ResourceGroupName $ResourceGroupName `
        -DataFactoryName $DataFactoryName |
        Where-Object { $templateTriggerNames -contains $_.Name }

    foreach ($trigger in $triggersToStart) {
        if ($PSCmdlet.ShouldProcess($trigger.Name, 'Start ADF Trigger')) {
            Write-Host "Starting trigger: $($trigger.Name)"
            Start-AzDataFactoryV2Trigger `
                -ResourceGroupName $ResourceGroupName `
                -DataFactoryName $DataFactoryName `
                -Name $trigger.Name `
                -Force | Out-Null
        }
    }
    Write-Host 'Trigger reconciliation completed.'
}
