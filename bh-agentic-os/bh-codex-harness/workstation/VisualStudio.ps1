# Dot-sourced by Install-BH-HarnessTools.ps1. Inventory never starts an installer.
function Get-BHWindowsSdk {
    $roots = @($env:WindowsSdkDir, (Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Windows Kits\10'))
    foreach ($key in @('HKLM:\SOFTWARE\Microsoft', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft')) {
        $roots += Get-ItemPropertyValue -LiteralPath "$key\Windows Kits\Installed Roots" -Name KitsRoot10 -ErrorAction SilentlyContinue
    }
    $found = foreach ($root in ($roots | Where-Object { $_ } | Select-Object -Unique)) {
        foreach ($dir in (Get-ChildItem -LiteralPath "$root\Include" -Directory -ErrorAction SilentlyContinue)) {
            $v = $dir.Name
            if ($v -notmatch '^10\.\d+\.\d+\.\d+$') { continue }
            # Check a matching set. A UCRT-only installation is not a Windows SDK.
            if ((Test-Path -LiteralPath "$root\Include\$v\um\Windows.h" -PathType Leaf) -and
                (Test-Path -LiteralPath "$root\Include\$v\ucrt\stdio.h" -PathType Leaf) -and
                (Test-Path -LiteralPath "$root\Lib\$v\um\x64\kernel32.lib" -PathType Leaf) -and
                (Test-Path -LiteralPath "$root\Lib\$v\ucrt\x64\ucrt.lib" -PathType Leaf)) { $v }
        }
    }
    $found | Sort-Object { [version]$_ } -Descending | Select-Object -First 1
}

function Test-BHVisualStudioTraces {
    # A missing/broken vswhere must not produce a parallel Build Tools installation.
    if ($env:VSINSTALLDIR -or $env:VCToolsInstallDir -or (Get-Command cl.exe -CommandType Application -ErrorAction SilentlyContinue)) { return $true }
    $cache = Join-Path ([Environment]::GetFolderPath('CommonApplicationData')) 'Microsoft\VisualStudio\Packages\_Instances'
    if (Get-ChildItem -LiteralPath $cache -Directory -ErrorAction SilentlyContinue) { return $true }
    foreach ($base in @('ProgramFiles','ProgramFilesX86')) {
        $folder = Join-Path ([Environment]::GetFolderPath($base)) 'Microsoft Visual Studio'
        if (Test-Path -Path "$folder\*\*\Common7" -PathType Container) { return $true }
    }
    foreach ($key in @('HKLM:\SOFTWARE\Microsoft', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft')) {
        if (Get-ItemProperty -Path "$key\Windows\CurrentVersion\Uninstall\*" -Name DisplayName -ErrorAction SilentlyContinue |
            Where-Object { $_.DisplayName -match '^(Microsoft )?Visual Studio (Build Tools|Community|Professional|Enterprise)\b' }) { return $true }
    }
    return $false
}

function Get-BHVisualStudio {
    $state = [pscustomobject]@{
        Path = $null; Paths = @(); Tools = $false; SDK = Get-BHWindowsSdk
        CanInstall = $false; Reason = ''; Version = $null
    }
    $where = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Microsoft Visual Studio\Installer\vswhere.exe'
    $instances = @()
    try {
        if (Test-Path -LiteralPath $where -PathType Leaf) {
            $query = Run-Capture $where @('-all','-prerelease','-products','*','-format','json','-utf8')
            if ($query.Code -ne 0 -or $query.Text -notmatch '^\s*\[') { throw 'Invalid Visual Studio inventory.' }
            $instances = @($query.Text | ConvertFrom-Json -ErrorAction Stop | Sort-Object { [version]$_.installationVersion } -Descending)
        }
        if (!$instances.Count) {
            if (Test-BHVisualStudioTraces) {
                $state.Reason = 'Existing Visual Studio or MSVC traces found. Repair discovery in Visual Studio Installer.'
            } else {
                $state.CanInstall = $true
                $state.Reason = 'Install Visual Studio Build Tools with x64 C++ support.'
            }
            return $state
        }
        $partial = $false
        foreach ($instance in $instances) {
            $root = ([string]$instance.installationPath).TrimEnd('\')
            if (!$instance.isComplete -or $instance.isRebootRequired -or
                $instance.productId -notmatch '^Microsoft\.VisualStudio\.Product\.(BuildTools|Enterprise|Professional|Community)$' -or
                $root -notmatch '^[A-Z]:\\[^"\r\n]+$' -or !(Test-Path -LiteralPath $root -PathType Container)) { continue }
            $state.Paths += $root
            $hasTools = $false
            foreach ($dir in (Get-ChildItem -LiteralPath "$root\VC\Tools\MSVC" -Directory -ErrorAction SilentlyContinue)) {
                $vc = $dir.FullName
                if (!(Test-Path -LiteralPath "$vc\bin\Hostx64\x64\cl.exe" -PathType Leaf)) { continue }
                if ((Test-Path -LiteralPath "$vc\bin\Hostx64\x64\link.exe" -PathType Leaf) -and
                    (Test-Path -LiteralPath "$vc\include\vector" -PathType Leaf) -and
                    (Test-Path -LiteralPath "$vc\lib\x64\libcmt.lib" -PathType Leaf) -and
                    (Test-Path -LiteralPath "$root\Common7\Tools\Launch-VsDevShell.ps1" -PathType Leaf)) {
                    $hasTools = $true
                    break
                }
                $partial = $true
            }
            # Prefer the newest usable instance over a newer IDE without C++.
            if (!$state.Path -or ($hasTools -and !$state.Tools)) {
                $state.Path = $root
                $state.Version = [version]$instance.installationVersion
                $state.Tools = $hasTools
            }
        }
        if ($state.Tools -and $state.SDK) {
            $state.Reason = 'Existing x64 MSVC and Windows SDK found.'
        } elseif (!$state.Path -or $instances.Count -ne 1 -or $state.Version.Major -lt 17 -or (!$state.Tools -and $partial)) {
            $state.Reason = 'Multiple, unsupported or incomplete instances. Select or repair the existing x64 C++ tools and SDK in Visual Studio Installer.'
        } else {
            $state.CanInstall = $true
            $state.Reason = "Add missing x64 C++ or SDK components to $($state.Path)."
        }
    } catch {
        $state.CanInstall = $false
        $state.Reason = 'Visual Studio discovery failed. Repair Visual Studio Installer before retrying.'
    }
    return $state
}

function Install-BHVisualStudio($State, [bool]$WithVcpkg=$false) {
    if ($State.Tools -and $State.SDK) { return }
    if (!$State.CanInstall) { throw $State.Reason }
    $add = @()
    if (!$State.Path) {
        $add += 'Microsoft.VisualStudio.Workload.VCTools'
        if ($WithVcpkg) { $add += 'Microsoft.VisualStudio.Component.Vcpkg' }
    }
    if (!$State.Tools) { $add += 'Microsoft.VisualStudio.Component.VC.Tools.x86.x64' }
    if (!$State.SDK) {
        # Older VS 2022 channels predate the 26100 kit.
        if ($State.Path -and $State.Version -lt [version]'17.12') { $add += 'Microsoft.VisualStudio.Component.Windows10SDK.19041' }
        else { $add += 'Microsoft.VisualStudio.Component.Windows11SDK.26100' }
    }
    $options = '--passive --norestart --add ' + ($add -join ' --add ')
    if (!$State.Path) {
        Install-WinGet 'Microsoft.VisualStudio.BuildTools' "--wait $options"
        return
    }
    $setup = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Microsoft Visual Studio\Installer\setup.exe'
    $signature = Get-AuthenticodeSignature -LiteralPath $setup
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch '(^|,\s*)O=Microsoft Corporation(,|$)') {
        throw 'Cannot verify Microsoft Visual Studio Installer. Repair it before retrying.'
    }
    Write-Host "Adding missing components to $($State.Path) via Visual Studio Installer. Approve its UAC prompt."
    # --wait is bootstrapper-only. setup.exe also requires a different working directory.
    $line = 'modify --installPath "{0}" {1}' -f $State.Path, $options
    $process = Start-Process -FilePath $setup -ArgumentList $line -WorkingDirectory ([Environment]::SystemDirectory) -Verb RunAs -PassThru -Wait
    if ($process.ExitCode -eq 3010) { throw 'Visual Studio requested a restart. Restart Windows and rerun inventory.' }
    if ($process.ExitCode -ne 0) { throw "Visual Studio Installer modify failed (exit $($process.ExitCode)). Check Visual Studio Installer." }
}
