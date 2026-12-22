param(
    [switch]$ValidateOnly,
    [switch]$Headless,
    [int]$Port = 8501
)

$ErrorActionPreference = "Stop"

$PreferredPy = "C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe"
if (Test-Path $PreferredPy) {
    $PyExe = $PreferredPy
} else {
    $PyExe = "python"
}

$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Push-Location $RepoRoot
try {
    Write-Host "=== Banking Transaction Intelligence Dashboard Launcher ===" -ForegroundColor Cyan
    Write-Host "Using Python: $PyExe"

    $LaunchArgs = @("dashboard/launch_dashboard.py", "--port", "$Port")
    if ($ValidateOnly) { $LaunchArgs += "--validate-only" }
    if ($Headless) { $LaunchArgs += "--headless" }

    & $PyExe @LaunchArgs
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
