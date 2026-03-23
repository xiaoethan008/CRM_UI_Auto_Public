param(
    [string]$PythonCommand = ".\.venv\Scripts\python.exe"
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$wheelDir = Join-Path $projectRoot "vendor\wheels"
$browserDir = Join-Path $projectRoot "vendor\ms-playwright"

if (-not (Test-Path $PythonCommand)) {
    throw "Python executable not found: $PythonCommand"
}

if (-not (Test-Path $wheelDir)) {
    throw "Offline wheel directory not found: $wheelDir"
}

$wheelFiles = Get-ChildItem -Path $wheelDir -Filter *.whl | Select-Object -ExpandProperty FullName
if (-not $wheelFiles) {
    throw "No wheel files found in: $wheelDir"
}

& $PythonCommand -m pip install --no-index $wheelFiles
if ($LASTEXITCODE -ne 0) {
    throw "Offline package installation failed with exit code $LASTEXITCODE"
}

if (Test-Path $browserDir) {
    Write-Host "Repository-local Playwright browsers found at: $browserDir"
    Write-Host "Before running tests, set:"
    Write-Host '$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path .\vendor\ms-playwright)'
} else {
    Write-Warning "Repository-local Playwright browser cache was not found. Copy ms-playwright into vendor\ms-playwright or run playwright install on a connected machine."
}

Write-Host "Offline installation complete."
