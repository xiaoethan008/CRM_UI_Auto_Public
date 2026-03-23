param(
    [string]$PythonCommand = "python"
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$allureResults = Join-Path $projectRoot "allure-results"
$allureReport = Join-Path $projectRoot "allure-report"
$historySource = Join-Path $allureReport "history"
$historyTemp = Join-Path $projectRoot ".allure-history-backup"

if (Test-Path $historyTemp) {
    Remove-Item -Path $historyTemp -Recurse -Force
}

if (Test-Path $historySource) {
    Copy-Item -Path $historySource -Destination $historyTemp -Recurse -Force
}

if (Test-Path $allureResults) {
    Remove-Item -Path $allureResults -Recurse -Force
}
New-Item -Path $allureResults -ItemType Directory -Force | Out-Null

& $PythonCommand -m pytest -v -s --alluredir="$allureResults"
if ($LASTEXITCODE -ne 0) {
    throw "pytest execution failed with exit code $LASTEXITCODE"
}

if (Test-Path $historyTemp) {
    New-Item -Path $allureResults -ItemType Directory -Force | Out-Null
    Copy-Item -Path $historyTemp -Destination (Join-Path $allureResults "history") -Recurse -Force
    Remove-Item -Path $historyTemp -Recurse -Force
}

& allure generate "$allureResults" -o "$allureReport" --clean
if ($LASTEXITCODE -ne 0) {
    throw "Allure report generation failed with exit code $LASTEXITCODE"
}

Write-Host "Allure report generated at: $allureReport"
