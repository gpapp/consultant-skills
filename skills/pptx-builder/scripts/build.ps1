$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    if ($env:UV_PROJECT_ENVIRONMENT) {
        $candidates = @(
            (Join-Path $env:UV_PROJECT_ENVIRONMENT "Scripts\python.exe"),
            (Join-Path $env:UV_PROJECT_ENVIRONMENT "bin\python")
        )
        $python = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
        if (-not $python) {
            throw "UV_PROJECT_ENVIRONMENT is set but contains no Python: $env:UV_PROJECT_ENVIRONMENT"
        }
    } else {
        $python = "python"
    }
    & $python -m pptx_builder @args
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
