#requires -Version 7.2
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
    [string]$HarnessRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$PythonPath,
    [string]$BrowserBasePython,
    [string]$AxePath,
    [string]$CodexPath,
    [string]$LlvmBin,
    [string]$ReportPath
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
if (!$IsWindows -or ![Environment]::Is64BitProcess) { throw 'Use 64-bit PowerShell 7.2+ on Windows.' }
if (($WindowsClientRoot -or $DxcPath) -and !$WindowsClient) { throw 'Use -WindowsClient with client dependencies.' }
if ($SkipBrowser -and $ValidateWindows) { throw '-ValidateWindows requires browser dependencies.' }
if ($SkipBrowser -and $AxePath) { throw 'Choose -SkipBrowser or -AxePath.' }
if ($SkipCodex -and $CodexPath) { throw 'Choose -SkipCodex or -CodexPath, not both.' }
if (($Install -or $RelayTools) -and $PSHOME -match 'OpenAI\.CodexPrimaryRuntime') { throw 'Run provisioning from normal installed PowerShell 7 outside the Codex app sandbox.' }
if ($ReportPath -and (Test-Path -LiteralPath $ReportPath)) { throw 'Report path already exists; select a new filename before proceeding.' }
$version='1.6.1.5'
$root=$null
if (Test-Path -LiteralPath $HarnessRoot -PathType Container) {
    foreach ($candidate in @($HarnessRoot,(Join-Path $HarnessRoot 'bh-agentic-os\bh-codex-harness'),(Join-Path $HarnessRoot 'bh-codex-harness'))) {
        if ((Test-Path -LiteralPath (Join-Path $candidate 'release.json') -PathType Leaf) -and (Test-Path -LiteralPath (Join-Path $candidate 'verify_release.py') -PathType Leaf)) { $root=(Resolve-Path -LiteralPath $candidate).Path; break }
    }
}
if (!$root) { throw 'Harness not found. Supply -HarnessRoot with the full boarshead-ai clone or distribution folder.' }
$release=Get-Content -Raw -LiteralPath (Join-Path $root 'release.json') | ConvertFrom-Json
if ($release.version -ne $version) { throw "This installer qualifies $version; found $($release.version). Use the installer matching the release." }
$lab=Join-Path $env:LOCALAPPDATA "BoarsHeadStudio\HarnessTools\$version"
$codexPrefix=Join-Path $lab 'codex'

. "$PSScriptRoot\Tools.ps1"
. "$PSScriptRoot\VisualStudio.ps1"
. "$PSScriptRoot\Labs.ps1"
. "$PSScriptRoot\Axe.ps1"
. "$PSScriptRoot\Codex.ps1"

function Record([string]$Name,[string]$Status,[string]$Detail,[bool]$Required=$true) {
    $record=[pscustomobject]@{Check=$Name;Status=$Status;Required=$Required;Detail=$Detail}; $rows.Add($record)
    $color=switch ($Status) { 'PASS' {'Green'} 'BLOCKED' {'Yellow'} 'FAIL' {'Red'} default {'Gray'} }
    Write-Host ('{0,-28} {1,-8} {2}' -f $Name,$Status,$Detail) -ForegroundColor $color
}

function Review-BHWorkstation([bool]$provision) {
    $rows = [Collections.Generic.List[object]]::new()
    $toolPaths = [ordered]@{}
    $evidence = [ordered]@{}
    $verified = $false
    $env:Path = $initialPath
    $env:PLAYWRIGHT_BROWSERS_PATH = $originalBrowserPath
    $apply = $provision -and $Install
    try {
        $pwsh = Join-Path $PSHOME 'pwsh.exe'
        Use-BHDirectory $PSHOME
        $toolPaths['PowerShell'] = $pwsh
        Record 'PowerShell x64' PASS "$($PSVersionTable.PSVersion) | $pwsh"
        $manager = Get-Command winget.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        $winget = $null
        if ($manager) {
            $check = Run-Capture $manager.Source @('--version')
            if (!$check.Code -and $check.Text -match '^v?\d+\.') {
                $winget = $manager.Source
                Record 'WinGet' PASS $check.Text $false
            }
        }
        if (!$winget) { Record 'WinGet' INFO 'Windows App Installer needed only for missing WinGet products.' $false }

        $vsInfo = Get-BHVisualStudio
        if ($apply -and $vsInfo.CanInstall) {
            try {
                if ($vsInfo.Path) { $changes.Add('Visual Studio components') }
                $needManager = $WindowsClient -and !$vsInfo.Path -and !$env:VCPKG_ROOT -and
                    !(Get-Command vcpkg.exe -CommandType Application -ErrorAction SilentlyContinue)
                Install-BHVisualStudio $vsInfo $needManager
                $vsInfo = Get-BHVisualStudio
            } catch { Record 'VS provisioning' BLOCKED $_.Exception.Message }
        }
        $vs = $vsInfo.Path
        if ($vsInfo.Tools) {
            $toolPaths['VisualStudio'] = $vs
            Record 'Visual Studio MSVC x64' PASS "$($vsInfo.Version) | $vs"
        } else { Record 'Visual Studio MSVC x64' BLOCKED $vsInfo.Reason }
        if ($vsInfo.SDK) { Record 'Windows SDK x64' PASS $vsInfo.SDK }
        else { Record 'Windows SDK x64' BLOCKED $vsInfo.Reason }

        # Inventory bundled tools again after any VS component changes.
        $products = @(Get-BHProducts)
        $interpreters = @()
        $npmCli = $null
        foreach ($spec in (Get-BHToolSpecs $vsInfo.Paths)) {
            $required = $spec.Name -ne 'GitHub CLI' -or $IncludeOptional
            $found = @(Resolve-BHTool $spec $apply $required)
            if (!$found.Count) { continue }
            if ($spec.Name -eq 'Python') {
                $interpreters = @($found | ForEach-Object Exe | Select-Object -Unique)
            } elseif ($spec.Name -eq 'Node') {
                $npmCli = $found[0].Extra
                Record 'npm' PASS ((Run-Capture $found[0].Exe @($npmCli,'--version')).Text)
            }
        }
        $node = $toolPaths['Node']
        $git = $toolPaths['Git']
        $python = $toolPaths['Python']
        $llvm = $null
        if ($toolPaths['LLVM']) {
            $llvm = Split-Path -Parent $toolPaths['LLVM']
            $tidy = Run-Capture "$llvm\clang-tidy.exe" @('--version')
            if (!$tidy.Code) { Record 'clang-tidy' PASS ($tidy.Text -split '\r?\n')[0] $false }
            else { Record 'clang-tidy' INFO 'Optional LLVM diagnostic unavailable.' $false }
        }
        if ($python) {
            $verify = Run-Capture $python @('-I','-B',"$root\verify_release.py")
            if (!$verify.Code) {
                Record 'Harness integrity' PASS 'Distribution verified.'
                $verified = $true
            } else { Record 'Harness integrity' FAIL 'Run verify_release.py and resolve distribution errors.' }
        } else { Record 'Harness integrity' BLOCKED 'Python 3.12+ required.' }
        Resolve-BHCodex $apply
        if ($WindowsClient) {
            try {
                if (!$verified -or !$vsInfo.Tools -or !$vsInfo.SDK) {
                    throw 'Verify the harness, MSVC and Windows SDK before checking Windows client dependencies.'
                }
                $clientArgs = @('-I','-B',"$root\workstation\windows_client.py",'--vs',$vs,
                    '--cache',(Join-Path $lab 'windows-client'))
                if ($WindowsClientRoot) { $clientArgs += @('--root',$WindowsClientRoot) }
                if ($DxcPath) { $clientArgs += @('--dxc',$DxcPath) }
                if ($apply) {
                    $clientArgs += '--install'
                    Write-Host 'Checking local client dependencies and provisioning any missing packages through vcpkg...'
                    if (!$SkipSmokeTests) {
                        if (!$toolPaths['CMake'] -or !$toolPaths['Ninja']) { throw 'Resolve CMake and Ninja first.' }
                        & "$vs\Common7\Tools\Launch-VsDevShell.ps1" -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Host
                        $clientArgs += @('--smoke','--cmake',$toolPaths['CMake'],'--ninja',$toolPaths['Ninja'])
                    }
                }
                $raw = & $python @clientArgs
                $clientExit = $LASTEXITCODE
                $client = $raw | ConvertFrom-Json
                foreach ($item in $client.changes) { $changes.Add($item) }
                foreach ($item in $client.tools.PSObject.Properties) { $toolPaths[$item.Name] = $item.Value }
                if ($clientExit -ne 0 -or $client.error) { throw "Client checks blocked. $($client.error)" }
                Record 'Windows client inventory' PASS "SDL $($client.tools.SDL3Version), TTF $($client.tools.SDL3_ttfVersion) | $($client.tools.DXC)"
                if ($apply -and !$SkipSmokeTests) {
                    if ($client.shader -cnotmatch '^[a-f0-9]{64}$') { throw 'Missing shader build result.' }
                    $evidence['WindowsClientDXIL'] = $client.shader
                    Record 'Windows client build' PASS 'Release x64 build, DXIL and runtime probe completed. GPU validation is separate.'
                } else { Record 'Windows client build' SKIP 'Run -WindowsClient -Install without -SkipSmokeTests to check the build.' $false }
                if (Test-Path -LiteralPath "$env:SystemRoot\System32\D3D12SDKLayers.dll" -PathType Leaf) {
                    Record 'D3D12 debug layer' INFO 'System SDK layers present. Enable them in a separate debug run.' $false
                } else { Record 'D3D12 debug layer' INFO 'Optional. Check Windows Graphics Tools for debug sessions.' $false }
            } catch { Record 'Windows client' BLOCKED $_.Exception.Message }
        }

        $browser = $null
        $browserPython = $null
        if ($BrowserBasePython) {
            $base = Test-BHExecutable 'Python' (Resolve-Path -LiteralPath $BrowserBasePython).Path
            if (!$base) { throw 'Invalid -BrowserBasePython. Supply a working x64 Python 3.12+.' }
            $interpreters = @($base.Exe) + $interpreters
        }
        if ($SkipBrowser) { Record 'Browser lab' SKIP 'Browser excluded.' $false }
        $labs = Invoke-BHLabs $interpreters $lab (!$SkipBrowser) $true ($apply -and $verified) ($provision -and $verified -and ($Install -or $RelayTools))
        foreach ($key in @('BrowserPython','RelayPython','Chromium','Cache')) {
            if ($labs.$key) { $toolPaths[$key] = $labs.$key }
        }
        $browser = $labs.Chromium
        $browserPython = $labs.BrowserPython
        if ($labs.Cache) { $env:PLAYWRIGHT_BROWSERS_PATH = $labs.Cache }
        if (!$SkipBrowser) {
            try {
                $candidates = @(Get-BHAxePackages $lab $root $node $npmCli)
                $toolPaths['Axe'] = Resolve-BHAxe $lab $candidates $AxePath ($apply -and $verified)
                Record 'UI accessibility' PASS "axe-core $axeVersion | $($toolPaths['Axe'])"
            } catch { Record 'UI accessibility' BLOCKED $_.Exception.Message }
        } else { Record 'UI accessibility' SKIP 'Browser lab excluded.' $false }

        Use-BHDirectory $PSHOME
        if ($verified) {
            $three=Join-Path (Split-Path -Parent $root) 'benchmarks\bh-codex-harness\v1.3.0\three.min.js'
            $hashCheck='import pathlib,hashlib,sys; p=pathlib.Path(sys.argv[1]); sys.exit(0 if p.is_file() and hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()=="170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa" else 2)'
            if ((Run-Capture $python @('-I','-B','-c',$hashCheck,$three)).Code -eq 0) { Record 'Three.js fixture' PASS 'Pinned asset verified.' } else { Record 'Three.js fixture' BLOCKED 'Full repository fixture not present or altered.' }
            $readinessPython=if ($browserPython) { $browserPython } else { $python }
            $rArgs=@('-I','-B',(Join-Path $root 'readiness.py'),'--json'); if ($browser) { $rArgs+=@('--browser',$browser) }
            $r=Run-Capture $readinessPython $rArgs
            try {
                if ($r.Code -notin 0,2) { throw 'Official readiness checker failed.' }
                $state=$r.Text | ConvertFrom-Json
                foreach ($entry in $state.checks.PSObject.Properties) {
                    $required=($entry.Name -notin 'playwright','pillow','chromium' -or !$SkipBrowser)
                    if (!$required) { continue }
                    Record "Readiness: $($entry.Name)" $entry.Value.status $entry.Value.detail
                }
            } catch { Record 'Readiness checker' FAIL $_.Exception.Message }
        }
        if (!$verified) { Record 'Official readiness' BLOCKED 'Verified checkout required for link and browser checks.' }
        if ($provision -or (!$Install -and !$RelayTools)) {
            if ($Install -and !$SkipSmokeTests) {
                if ($verified -and $vsInfo.Tools -and $vsInfo.SDK -and $llvm -and $node -and $git) {
                    try {
                        $devShell=Join-Path $vs 'Common7\Tools\Launch-VsDevShell.ps1'
                        if (!(Test-Path -LiteralPath $devShell -PathType Leaf)) { throw 'Visual Studio developer shell is missing.' }
                        & $devShell -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Host
                        Use-BHDirectory $llvm; Use-BHDirectory (Split-Path -Parent $node)
                        $out=Join-Path $lab ('parity-'+[guid]::NewGuid().ToString('N'))
                        $null=New-Item -ItemType Directory -Path $lab -Force
                        $clang=Join-Path $llvm 'clang++.exe'
                        $controls=@(
                            @{Name='C++ diagnostics';Args=@('-B',(Join-Path $root 'examples\engineering\run.py'),'--compiler','clang++')},
                            @{Name='Native/Wasm parity';Args=@('-B',(Join-Path $root 'examples\parity\run.py'),'--out',$out,'--native-cxx',$clang,'--wasm-cxx',$clang,'--node',$node)},
                            @{Name='C++ fleet controls';Args=@('-B',(Join-Path $root 'examples\fleet\run.py'),'--compiler','clang++')}
                        )
                        foreach ($control in $controls) {
                            try {
                                Write-Host "Running $($control.Name)..."
                                Run-Checked $python $control.Args
                                if ($control.Name -eq 'Native/Wasm parity') { $summary=Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json') | ConvertFrom-Json; if ($summary.status -ne 'PASS' -or !$summary.clean_match -or !$summary.mutant_detected) { throw 'Parity evidence did not meet the release criteria.' }; $evidence['Parity']=$out }
                                Record $control.Name PASS 'Released positive and negative controls passed.'
                            } catch { Record $control.Name FAIL $_.Exception.Message }
                        }
                    } catch { Record 'Compiler smoke controls' FAIL $_.Exception.Message }
                } else { Record 'Compiler smoke controls' BLOCKED 'Resolve compiler, Visual Studio/SDK, Node, Git and release integrity first.' }
            } else { Record 'Compiler smoke controls' SKIP 'Run -Install without -SkipSmokeTests for native/Wasm/fleet controls.' $false }

            if ($ValidateWindows) {
                if ($verified -and $browser -and $toolPaths['Axe']) {
                    try {
                        $out=Join-Path $lab ('windows-'+[guid]::NewGuid().ToString('N'))
                        Run-Checked $browserPython @('-B',(Join-Path $root 'validate_windows.py'),'--browser',$browser,'--axe',$toolPaths['Axe'],'--out',$out)
                        $evidence['Windows']=$out
                        Record 'Windows qualification' PASS "Evidence: $out"
                    }
                    catch { Record 'Windows qualification' FAIL $_.Exception.Message }
                } else { Record 'Windows qualification' BLOCKED 'Run -Install with browser setup first.' }
            } else { Record 'Windows qualification' SKIP 'Run -ValidateWindows after provisioning for full offline Windows/browser qualification.' $false }
        }
    } catch { Record 'Installer' FAIL "$($_.Exception.Message) (line $($_.InvocationInfo.ScriptLineNumber))" }
    return [pscustomobject]@{ Checks=$rows.ToArray(); Tools=$toolPaths; Evidence=$evidence }
}

$initialPath = $env:Path
$originalBrowserPath = $env:PLAYWRIGHT_BROWSERS_PATH
$changes = [Collections.Generic.List[string]]::new()
Write-Host "BH Codex Harness $version | Workstation inventory" -ForegroundColor Cyan
$before = Review-BHWorkstation $false
$final = $before
if ($Install -or $RelayTools) {
    if ($before.Checks | Where-Object { $_.Status -eq 'FAIL' }) {
        Write-Warning 'Inventory failed. Correct the reported error before installing.'
    } else {
        Write-Host 'Provisioning missing tools and checking the result' -ForegroundColor Cyan
        $final = Review-BHWorkstation $true
    }
}
$blocked = @($final.Checks | Where-Object { $_.Required -and $_.Status -ne 'PASS' })
$report = [ordered]@{
    Timestamp=(Get-Date).ToString('o'); HarnessVersion=$version; HarnessRoot=$root
    Install=[bool]$Install; SkipBrowser=[bool]$SkipBrowser; SkipCodex=[bool]$SkipCodex
    WindowsClient=[bool]$WindowsClient
    SkipSmokeTests=[bool]$SkipSmokeTests; Ready=($blocked.Count -eq 0)
    Tools=$final.Tools; Evidence=$final.Evidence; Blockers=$blocked; Before=$before.Checks
    RequestedProducts=$changes.ToArray(); Checks=$final.Checks
}
if (!$ReportPath) { $ReportPath = Join-Path $env:TEMP "BH-HarnessInstall-$([guid]::NewGuid()).json" }
$report | ConvertTo-Json -Depth 8 | Out-File -LiteralPath $ReportPath -Encoding utf8 -NoClobber
Write-Host "Report: $ReportPath"
if ($Install) { Write-Host 'After installing tools, reopen your terminal and editors. Use the reported executable paths if needed.' }
if ($blocked.Count) { Write-Host "HOLD: $($blocked.Count) requested checks need attention." -ForegroundColor Yellow; exit 2 }
Write-Host 'PASS: requested workstation checks completed. No live model or multiplayer calls.' -ForegroundColor Green
exit 0
