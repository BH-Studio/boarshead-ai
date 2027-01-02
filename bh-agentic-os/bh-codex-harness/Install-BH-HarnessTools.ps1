#requires -Version 5.1
<#
.SYNOPSIS
Review the BH workstation. Add -Install to supply missing development tools.
.DESCRIPTION
Run this from a trusted Windows checkout. Windows PowerShell can bootstrap
PowerShell 7. The main checks run in a fresh process to contain PATH and
developer shell changes. See workstation/README.md for options and exit codes.
Browser setup includes the pinned offline axe-core UI scanner. Use -AxePath
to select a local copy or -SkipBrowser to omit the browser lab.
-WindowsClient opts into the SDL3, SDL3_ttf and DXC checks and permits
private vcpkg deployment of missing components when you add -Install.
.EXAMPLE
.\Install-BH-HarnessTools.ps1 -Install
#>
[CmdletBinding()]
param(
    [switch]$Install,
    [switch]$SkipBrowser,
    [switch]$ValidateWindows,
    [switch]$WindowsClient,
    [string]$WindowsClientRoot,
    [string]$DxcPath,
    [switch]$RelayTools,
    [switch]$SkipCodex,
    [switch]$SkipSmokeTests,
    [switch]$IncludeOptional,
    [string]$HarnessRoot = $PSScriptRoot,
    [string]$PythonPath,
    [string]$BrowserBasePython,
    [string]$AxePath,
    [string]$CodexPath,
    [string]$LlvmBin,
    [string]$ReportPath
)

$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT' -or ![Environment]::Is64BitProcess -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') {
    throw 'Use a native x64 Windows terminal.'
}
if (($Install -or $RelayTools) -and $PSHOME -match 'OpenAI\.CodexPrimaryRuntime') {
    throw 'Use a separate Windows terminal outside the embedded Codex runtime.'
}
if (($WindowsClientRoot -or $DxcPath) -and !$WindowsClient) { throw 'Use -WindowsClient with client dependencies.' }
if ($SkipBrowser -and $ValidateWindows) { throw 'Windows qualification requires the browser lab.' }
if ($SkipBrowser -and $AxePath) { throw 'Choose -SkipBrowser or -AxePath.' }
if ($SkipCodex -and $CodexPath) { throw 'Choose -SkipCodex or -CodexPath.' }
if ($ReportPath -and (Test-Path -LiteralPath $ReportPath)) { throw 'Choose an unused report filename.' }

function Find-BHShell {
    $paths = @("$PSHOME\pwsh.exe")
    $paths += @(Get-Command pwsh.exe -CommandType Application -All -ErrorAction SilentlyContinue | ForEach-Object Source)
    $paths += @(Get-ChildItem -Path "$env:ProgramFiles\PowerShell\*\pwsh.exe","$env:LOCALAPPDATA\Programs\PowerShell\*\pwsh.exe" -File -ErrorAction SilentlyContinue | ForEach-Object FullName)
    if (Get-Command Get-AppxPackage -ErrorAction SilentlyContinue) {
        foreach ($pkg in (Get-AppxPackage -Name 'Microsoft.PowerShell*' -ErrorAction SilentlyContinue)) {
            if ($pkg.InstallLocation) { $paths += "$($pkg.InstallLocation)\pwsh.exe" }
            $script:shellPresent = $true
        }
    }
    $found = foreach ($exe in ($paths | Select-Object -Unique)) {
        if (!(Test-Path -LiteralPath $exe -PathType Leaf) -or $exe -match 'OpenAI\.CodexPrimaryRuntime') { continue }
        $script:shellPresent = $true
        try {
            $result = & $exe -NoProfile -NonInteractive -Command 'if ([Environment]::Is64BitProcess) { $PSVersionTable.PSVersion.ToString() }' 2>$null
            if ($LASTEXITCODE -ne 0 -or $result -notmatch '^\d+\.\d+\.\d+') { continue }
            $number = [version]$Matches[0]
            if ($number -ge [version]'7.2') { [pscustomobject]@{Path=$exe; Version=$number} }
        } catch { continue }
    }
    return ($found | Sort-Object Version -Descending | Select-Object -First 1)
}

$shellPresent = $false
$shell = Find-BHShell
if (!$shell) {
    $keys = @('HKLM:\Software\Microsoft\PowerShellCore\InstalledVersions','HKCU:\Software\Microsoft\PowerShellCore\InstalledVersions')
    if ($shellPresent -or (Get-ChildItem -LiteralPath $keys -ErrorAction SilentlyContinue)) {
        Write-Warning 'Repair the installed PowerShell or expose its working x64 pwsh.exe (7.2+) on PATH. No additional copy installed.'
        exit 2
    }
    if (!$Install -or !(Get-Command winget.exe -CommandType Application -ErrorAction SilentlyContinue)) {
        Write-Warning 'PowerShell 7.2+ is required for the full review. Use -Install with Windows App Installer (WinGet) or provide pwsh.exe.'
        exit 2
    }
    Write-Host 'Installing the missing PowerShell runtime before the full review.'
    & winget.exe install --id Microsoft.PowerShell --exact --source winget --architecture x64 --silent --no-upgrade --accept-source-agreements --accept-package-agreements
    $shell = Find-BHShell
    if (!$shell) { Write-Warning 'Open a new PowerShell 7 terminal, check WinGet output and rerun.'; exit 2 }
}
$forward = @()
foreach ($entry in $PSBoundParameters.GetEnumerator()) {
    if ($entry.Value -is [switch]) {
        if ($entry.Value) { $forward += "-$($entry.Key)" }
    } else { $forward += @("-$($entry.Key)", $entry.Value) }
}
& $shell.Path -NoProfile -NonInteractive -File "$PSScriptRoot\workstation\Setup.ps1" @forward
exit $LASTEXITCODE
