# Run from this script's location. Works in Windows PowerShell 5.1 and PowerShell 7.
$ErrorActionPreference = 'Stop'
$jsx = Join-Path $PSScriptRoot 'illustrator.jsx'
$target = Join-Path $PSScriptRoot 'boards.ai'
$log = Join-Path $PSScriptRoot 'ai-export.log'

foreach ($file in @($jsx, (Join-Path $PSScriptRoot 'scene.json'))) {
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
        throw "Missing input file: $file"
    }
}
if (Test-Path -LiteralPath $target) {
    throw "Refusing to overwrite boards.ai. Build to a new folder: $PSScriptRoot"
}

$illustrator = $null
try {
    if ($env:OS -ne 'Windows_NT' -or -not [Type]::GetTypeFromProgID('Illustrator.Application')) {
        throw 'Adobe Illustrator is not registered on Windows. Use the SVGs or run illustrator.jsx via File > Scripts > Other Script in Illustrator.'
    }
    try {
        $illustrator = New-Object -ComObject Illustrator.Application
    } catch {
        throw "Cannot start Illustrator via COM. Run illustrator.jsx in Illustrator manually. $($_.Exception.Message)"
    }
    $result = $illustrator.DoJavaScriptFile($jsx, [object[]]@('ip-boards-batch'))
    if ($result -notlike 'OK *' -or -not (Test-Path -LiteralPath $target -PathType Leaf) -or
        (Get-Item -LiteralPath $target).Length -eq 0) {
        throw "Illustrator export failed. $result See $log"
    }
    Get-Content -LiteralPath $log -Encoding UTF8
    Write-Output $target
} finally {
    if ($null -ne $illustrator) {
        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($illustrator)
    }
}
