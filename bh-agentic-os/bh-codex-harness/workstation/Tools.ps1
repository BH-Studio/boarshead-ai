# Local probes use argv directly, including on PowerShell 7.2.
function Run-Capture([string]$Tool, [string[]]$Arguments) {
    $p = [Diagnostics.Process]::new()
    try {
        $start = $p.StartInfo
        $start.FileName = $Tool
        $start.UseShellExecute = $false
        $start.RedirectStandardInput = $true
        $start.RedirectStandardOutput = $true
        $start.RedirectStandardError = $true
        $start.StandardOutputEncoding = [Text.Encoding]::UTF8
        foreach ($argument in $Arguments) { $start.ArgumentList.Add($argument) }
        $null = $p.Start()
        $p.StandardInput.Close()
        $stdout = $p.StandardOutput.ReadToEndAsync()
        $stderr = $p.StandardError.ReadToEndAsync()
        if (!$p.WaitForExit(90000)) {
            $p.Kill($true)
            throw 'Probe timed out.'
        }
        $null = $stderr.GetAwaiter().GetResult()
        return [pscustomobject]@{Code=$p.ExitCode; Text=$stdout.GetAwaiter().GetResult().Trim()}
    } catch { return [pscustomobject]@{Code=126; Text='Local probe could not finish.'} }
    finally { $p.Dispose() }
}
function Run-Checked([string]$Tool,[string[]]$Arguments) {
    if (!$Tool) { throw 'Executable missing.' }
    & $Tool @Arguments | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "Local command failed (exit $LASTEXITCODE): $([IO.Path]::GetFileName($Tool))." }
}

function Use-BHDirectory([string]$Directory) {
    $env:Path = (@($Directory) + @($env:Path.Split(';') | Where-Object { $_ -and $_ -ne $Directory })) -join ';'
}

function Install-WinGet([string]$Id, [string]$Override) {
    if (!$Install -or !$provision) { throw 'No installation during inventory.' }
    if (!$winget) { throw "WinGet unavailable. Repair Windows App Installer to install $Id." }
    $options = @('install','--id',$Id,'--exact','--source','winget','--architecture','x64',
                 '--silent','--no-upgrade','--accept-source-agreements','--accept-package-agreements')
    if ($Override) { $options += @('--override',$Override) }
    Write-Host "Installing missing package $Id. Approve any required UAC prompt." -ForegroundColor Cyan
    $changes.Add($Id)
    & $winget @options | Out-Host
    $exitCode = $LASTEXITCODE
    $env:Path = @($env:Path,[Environment]::GetEnvironmentVariable('Path','Machine'),
                  [Environment]::GetEnvironmentVariable('Path','User')) -join ';'
    if ($exitCode) { Write-Warning "WinGet returned $exitCode for $Id. Checking the files again." }
}

# Check machine and per-user installations as well as portable tools. Never
# treat an unreadable registration or an incomplete suite as a missing product.
function Get-BHProducts {
    $keys = @('HKLM:\Software','HKLM:\Software\WOW6432Node','HKCU:\Software')
    foreach ($key in $keys) {
        Get-ItemProperty -Path "$key\Microsoft\Windows\CurrentVersion\Uninstall\*" -ErrorAction SilentlyContinue |
            Where-Object { $_.PSObject.Properties['DisplayName'] } | Select-Object DisplayName,InstallLocation
    }
    # An ordinary python.exe Store alias can be a download stub. If Windows
    # cannot distinguish it from a runtime, require manual selection.
    $appx = Run-Capture "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" @(
        '-NoProfile','-NonInteractive','-Command',
        'Get-AppxPackage -Name PythonSoftwareFoundation.Python.3* -ErrorAction Stop | ForEach-Object { $_.InstallLocation }')
    if ($appx.Code) {
        if (Get-Command python.exe -CommandType Application -All -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -match '\\Microsoft\\WindowsApps\\python\.exe$' }) {
            [pscustomobject]@{DisplayName='Python Store runtime (unresolved alias)';InstallLocation=$null}
        }
    } elseif ($appx.Text) {
        foreach ($folder in ($appx.Text -split '\r?\n')) {
            [pscustomobject]@{DisplayName='Python Store runtime';InstallLocation=$folder}
        }
    }
}

function Get-BHPythonPaths {
    if ($BrowserBasePython) { $BrowserBasePython }
    foreach ($bin in @("$env:LOCALAPPDATA\Python\bin","$env:USERPROFILE\.pyenv\pyenv-win\versions\*")) {
        Get-Item -Path "$bin\python.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName
    }
    foreach ($base in @("$env:LOCALAPPDATA\Programs\Python",$env:ProgramFiles,"$env:LOCALAPPDATA\Python")) {
        Get-ChildItem -LiteralPath $base -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match '^Python3\d+|^pythoncore-3\.' } | ForEach-Object { "$($_.FullName)\python.exe" }
    }
    foreach ($key in @('HKCU:\Software\Python','HKLM:\Software\Python')) {
        foreach ($entry in (Get-Item -Path "$key\*\*\InstallPath" -ErrorAction SilentlyContinue)) {
            $base = $entry.GetValue('')
            if ($base) { "$base\python.exe" }
            $entry.GetValue('ExecutablePath')
        }
    }
    foreach ($launcher in (Get-Command py.exe -CommandType Application -All -ErrorAction SilentlyContinue)) {
        $list = Run-Capture $launcher.Source @('-0p')
        foreach ($line in ($list.Text -split '\r?\n')) {
            if ($line -match '([A-Z]:\\.+\\python\.exe)\s*$') { $Matches[1] }
        }
    }
}

function Get-BHToolSpecs([string[]]$VsPaths) {
    $cmake = @()
    $ninja = @()
    $llvm = @()
    foreach ($v in $VsPaths) {
        $cmake += "$v\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
        $ninja += "$v\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"
        $llvm += "$v\VC\Tools\Llvm\x64\bin\clang++.exe"
    }
    foreach ($base in @($env:ProgramFiles,"$env:LOCALAPPDATA\Programs")) {
        $cmake += "$base\CMake\bin\cmake.exe"
        $llvm += "$base\LLVM\bin\clang++.exe"
    }
    $clang = if ($LlvmBin) { "$LlvmBin\clang++.exe" }
    $spec = @(
        @{Name='Git'; File='git.exe'; Id='Git.Git'; Product='^Git( version |$)'; Known=@("$env:ProgramFiles\Git\cmd\git.exe","$env:LOCALAPPDATA\Programs\Git\cmd\git.exe")}
        @{Name='Python'; File='python.exe'; Id='Python.Python.3.13'; Product='^Python (Store runtime|\d+\.\d+)'; Known=@(Get-BHPythonPaths); Explicit=$PythonPath}
        @{Name='Node'; File='node.exe'; Id='OpenJS.NodeJS.LTS'; Product='^Node\.js\b'; Known=@("$env:ProgramFiles\nodejs\node.exe","$env:LOCALAPPDATA\Programs\nodejs\node.exe","$env:NVM_SYMLINK\node.exe")}
        @{Name='LLVM'; File='clang++.exe'; Id='LLVM.LLVM'; Product='^LLVM\b'; Known=$llvm; Explicit=$clang}
        @{Name='CMake'; File='cmake.exe'; Id='Kitware.CMake'; Product='^CMake\b'; Known=$cmake}
        @{Name='Ninja'; File='ninja.exe'; Id='Ninja-build.Ninja'; Product='^Ninja( Build|$)'; Known=$ninja}
        @{Name='GitHub CLI'; File='gh.exe'; Id='GitHub.cli'; Product='^GitHub CLI\b'; Known=@("$env:ProgramFiles\GitHub CLI\gh.exe")}
    )
    return $spec
}

function Test-BHExecutable([string]$Name, [string]$Exe) {
    if ($Name -eq 'Python') {
        $code = @'
import sys, struct, json
assertions = __debug__ and sys.version_info >= (3,12)
if not assertions or sys.platform != "win32" or struct.calcsize("P") != 8:
    sys.exit(2)
print(json.dumps(dict(exe=sys.executable,version=".".join(map(str,sys.version_info[:3])))))
'@
        $r = Run-Capture $Exe @('-I','-B','-c',$code)
        if ($r.Code) { return }
        $obj = $r.Text | ConvertFrom-Json
        return [pscustomobject]@{Exe=$obj.exe; Version=[version]$obj.version; Extra=$null}
    }
    $r = Run-Capture $Exe @('--version')
    if ($r.Code -or $r.Text -notmatch '\d+\.\d+(?:\.\d+){0,2}') { return }
    $number = [version]$Matches[0]
    $dir = Split-Path -Parent $Exe
    $extra = $null
    if ($Name -eq 'Node') {
        $npm = @("$dir\node_modules\npm\bin\npm-cli.js","$env:APPDATA\npm\node_modules\npm\bin\npm-cli.js")
        $npm += @(Get-Command npm.cmd -All -CommandType Application -ErrorAction SilentlyContinue |
            ForEach-Object { "$(Split-Path -Parent $_.Source)\node_modules\npm\bin\npm-cli.js" })
        foreach ($cli in ($npm | Select-Object -Unique)) {
            if (!(Test-Path -LiteralPath $cli -PathType Leaf)) { continue }
            $n = Run-Capture $Exe @($cli,'--version')
            if (!$n.Code -and $n.Text -match '^\d+\.\d+') { $extra = $cli; break }
        }
        if (!$extra) { return }
    }
    if ($Name -eq 'LLVM') {
        foreach ($linker in @('lld-link','wasm-ld')) {
            if ((Run-Capture "$dir\$linker.exe" @('--version')).Code) { return }
        }
        $targets = Run-Capture $Exe @('--print-targets')
        if ($targets.Code -or $targets.Text -notmatch '(?m)^\s*wasm32\s') { return }
    }
    return [pscustomobject]@{Exe=$Exe; Version=$number; Extra=$extra}
}

function Find-BHTool([hashtable]$Spec) {
    $file = $Spec.File
    $registered = @($products | Where-Object { $_.DisplayName -match $Spec.Product })
    $paths = @($Spec.Known) + @("$env:LOCALAPPDATA\Microsoft\WinGet\Links\$file","$env:ProgramFiles\WinGet\Links\$file",
        "$HOME\scoop\shims\$file","$env:ProgramData\chocolatey\bin\$file")
    $paths += @(Get-Command $file -CommandType Application -All -ErrorAction SilentlyContinue | ForEach-Object Source)
    foreach ($key in @('HKCU:','HKLM:')) {
        $app = Get-Item -LiteralPath "$key\Software\Microsoft\Windows\CurrentVersion\App Paths\$file" -ErrorAction SilentlyContinue
        if ($app) { $paths += $app.GetValue('') }
    }
    foreach ($item in $registered) {
        $base = $item.InstallLocation
        if ($base) { $paths += @("$base\$file","$base\cmd\$file","$base\bin\$file") }
    }
    if ($Spec['Explicit']) { $paths = @($Spec.Explicit) }
    $files = @(foreach ($p in $paths) {
        if (!$p -or $p -match 'OpenAI\.CodexPrimaryRuntime') { continue }
        if ($Spec.Name -eq 'Python' -and $p -match '\\Microsoft\\WindowsApps\\[^\\]+\.exe$') { continue }
        if (Test-Path -LiteralPath $p -PathType Leaf) { (Resolve-Path -LiteralPath $p).Path }
    })
    $good = @(foreach ($p in ($files | Select-Object -Unique)) {
        try { Test-BHExecutable $Spec.Name $p } catch { Write-Verbose "Probe failed for $p" }
    })
    $sorted = @($good | Sort-Object Version -Descending)
    return [pscustomobject]@{
        Candidates=$sorted
        Present=[bool]($Spec['Explicit'] -or $files.Count -or $registered.Count -or
            ($Spec.Name -eq 'Python' -and $BrowserBasePython))
    }
}

function Resolve-BHTool([hashtable]$Spec, [bool]$Apply, [bool]$Required) {
    $name = $Spec.Name
    try {
        $state = Find-BHTool $Spec
        if ($Apply -and $Required -and !$state.Present) {
            Install-WinGet $Spec.Id
            if ($name -eq 'Python') { $Spec.Known = @(Get-BHPythonPaths) }
            $state = Find-BHTool $Spec
        }
        if (!$state.Candidates.Count) {
            $help = switch ($name) {
                Python { 'Select x64 Python 3.12+ with -PythonPath.' }
                Node { 'Repair npm in your existing Node.js installation.' }
                LLVM { 'Select a full LLVM bin with clang++, lld-link, wasm-ld and wasm32 via -LlvmBin.' }
                default { 'Repair the existing tool or its PATH.' }
            }
            if ($state.Present) { throw "Existing or specified tool is unusable. $help" }
            throw "Missing $($Spec.Id). Run -Install or check WinGet."
        }
        $best = $state.Candidates[0]
        $toolPaths[$name] = $best.Exe
        Use-BHDirectory (Split-Path -Parent $best.Exe)
        Record $name PASS "$($best.Version) | $($best.Exe)" $Required
        return $state.Candidates
    } catch { Record $name BLOCKED $_.Exception.Message $Required }
}
