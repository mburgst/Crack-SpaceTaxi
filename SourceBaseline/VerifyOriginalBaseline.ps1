param([string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot))
$ErrorActionPreference = 'Stop'
$binary = [System.IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'build/SpaceTaxi-original-baseline.prg'))
$load = $binary[0] + 256 * $binary[1]
$results = @()
foreach ($part in @('end','char','spri','inst','cmd','title','voice','voc','music')) {
    $original = [System.IO.File]::ReadAllBytes((Join-Path $ProjectRoot ('D64/taxi-' + $part + '.prg')))
    $address = $original[0] + 256 * $original[1]
    $different = 0
    for ($offset = 2; $offset -lt $original.Length; $offset++) {
        if ($binary[2 + $address - $load + $offset - 2] -ne $original[$offset]) { $different++ }
    }
    $results += [pscustomobject]@{ component=$part; address=('$' + $address.ToString('X4')); bytes=$original.Length-2; differences=$different }
}
$results | Format-Table -AutoSize
if (($results | Where-Object { $_.differences -ne 0 }).Count -gt 0) { throw 'Original component bytes differ.' }
Write-Host 'All nine resident original component payloads match.'
