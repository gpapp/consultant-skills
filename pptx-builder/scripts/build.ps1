$ErrorActionPreference = "Stop"
if (-not $env:UV_PROJECT_ENVIRONMENT) {
    $defaultVenv = Join-Path $env:USERPROFILE ".venvs\BRAIN_<client>"
    if (Test-Path $defaultVenv) { $env:UV_PROJECT_ENVIRONMENT = $defaultVenv }
}
Push-Location $PSScriptRoot
try {
    $python = if ($env:UV_PROJECT_ENVIRONMENT) {
        Join-Path $env:UV_PROJECT_ENVIRONMENT "Scripts\python.exe"
    } else {
        "python.exe"
    }
    & $python -m pptx_builder @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
