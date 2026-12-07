<#
    Install the consultant skills pack on Windows.
    Thin wrapper around install.py; arguments pass through.
#>
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $Args
)

$ErrorActionPreference = 'Stop'
$script = Join-Path $PSScriptRoot 'install.py'

$python = $null
foreach ($candidate in @('python3', 'python')) {
    $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
    if ($cmd) { $python = $cmd.Source; break }
}

if ($python) {
    & $python $script @Args
    exit $LASTEXITCODE
}

$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) {
    & $py.Source -3 $script @Args
    exit $LASTEXITCODE
}

throw "Python 3 not found. Install Python 3.8+ or run: py -3 install.py"
