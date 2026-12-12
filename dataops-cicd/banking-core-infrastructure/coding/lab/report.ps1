param([Parameter(Mandatory)][string]$LogPath)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
try {
    $rows = @(Get-Content -LiteralPath $LogPath | ForEach-Object {
        $fields = $_.Trim() -split '\s+'
        if ($fields.Count -ne 4 -or $fields[2] -cnotin @('OK','ERROR')) {
            throw 'Invalid row'
        }
        [pscustomobject]@{ Service=$fields[1]; Status=$fields[2]; Job=$fields[3] }
    })
    if ($rows.Count -eq 0) { throw 'Empty log' }
    $failures = @($rows | Where-Object Status -CEQ 'ERROR')
    $jobs = @($failures | Select-Object -ExpandProperty Job | Sort-Object -CaseSensitive -Unique)
    "errors=$($failures.Count) affected_jobs=$($jobs.Count)"
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 2
}
