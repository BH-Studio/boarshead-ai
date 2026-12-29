# Preserve argument order, native output and nonzero status.
$ErrorActionPreference = 'Stop'
$pythonExe = if ($env:BH_PYTHON) { $env:BH_PYTHON } else { 'python' }
& $pythonExe -B (Join-Path $PSScriptRoot 'bh.py') @args
exit $LASTEXITCODE
