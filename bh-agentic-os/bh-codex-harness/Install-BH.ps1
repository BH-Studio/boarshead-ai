$ErrorActionPreference = 'Stop'
$pythonExe = if ($env:BH_PYTHON) { $env:BH_PYTHON } else { 'python' }
& $pythonExe -B (Join-Path $PSScriptRoot 'install.py') @args
exit $LASTEXITCODE
