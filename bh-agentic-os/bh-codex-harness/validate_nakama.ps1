#requires -Version 7.2
# Supervised local launcher. Does not provision a service or install dependencies.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ProfilePath,
    [Parameter(Mandatory)][string]$Endpoint,
    [Parameter(Mandatory)][string]$OutDirectory,
    [string]$Python = 'python',
    [switch]$ConfirmDisposable,
    [switch]$UseProcessKey
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$probe = Join-Path $PSScriptRoot 'project-template/Tools/BH/nakama_lan.py'
$exe = (Get-Command -Name $Python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
if (-not [IO.Path]::IsPathFullyQualified($OutDirectory) -or
    -not [IO.Path]::IsPathFullyQualified($ProfilePath) -or
    $OutDirectory.EndsWith('/') -or $OutDirectory.EndsWith('\')) {
    throw 'Supply absolute profile and output paths without a trailing separator.'
}
if ($UseProcessKey -and (-not $ConfirmDisposable -or -not $env:BH_NAKAMA_TEST_KEY)) {
    throw 'Process key mode needs confirmation and a privately supplied key.'
}
if ($ConfirmDisposable -and -not $UseProcessKey -and $env:BH_NAKAMA_TEST_KEY) {
    throw 'Choose one key source. Use a clean terminal for hidden input.'
}
$stampPath = "$OutDirectory.sha256"
if (Test-Path -LiteralPath $stampPath) { throw 'Choose a new private location.' }
$arguments = @('-I', '-B', $probe, '--profile', $ProfilePath, '--endpoint', $Endpoint, '--out', $OutDirectory)
if ($ConfirmDisposable) {
    $arguments += '--confirm-disposable'
    if (-not $UseProcessKey) {
        Write-Host 'Enter the approved development socket.server_key in this private window.'
        $arguments += '--prompt-key'
    }
}
# Only the Python program reads the key. Capture its redacted stdout without transcribing input.
$lines = @(& $exe @arguments)
$status = $LASTEXITCODE
$stamps = @($lines | Where-Object { $_ -cmatch '^Manifest SHA256 [a-f0-9]{64}$' })
if ($stamps.Count -ne 1) {
    Write-Error 'No trusted digest. Stop and inspect the private cleanup journal before any retry.' -ErrorAction Continue
    exit 3
}
$digest = $stamps[0].Split(' ')[2]
$dest = [IO.File]::Open($stampPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
try {
    $bytes = [Text.Encoding]::ASCII.GetBytes($digest + [Environment]::NewLine)
    $dest.Write($bytes, 0, $bytes.Length)
} finally { $dest.Dispose() }
Write-Host $stamps[0]
& $exe -I -B $probe --verify $OutDirectory --manifest-sha256 $digest
$checked = $LASTEXITCODE
if ($status -ne $checked -or $checked -notin @(0,2,3)) { exit 3 }
exit $checked
