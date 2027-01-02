#requires -Version 7.2
# Offline regression checks. Use only temporary files and mocked package managers.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\Tools.ps1"
. "$PSScriptRoot\VisualStudio.ps1"
. "$PSScriptRoot\Labs.ps1"
. "$PSScriptRoot\Axe.ps1"
. "$PSScriptRoot\Codex.ps1"
$original = $env:Path
$BrowserBasePython = $null
$temp = Join-Path ([IO.Path]::GetTempPath()) "BH tools $([guid]::NewGuid())"
$null = New-Item -ItemType Directory -Path $temp
$attempts = [Collections.Generic.List[string]]::new()
$checks = [Collections.Generic.List[string]]::new()
$results = @{}
function Confirm([bool]$Condition, [string]$Label) {
    if (!$Condition) { throw "Failed: $Label" }
    $checks.Add($Label)
}
function Record($Name,$Status,$Detail,$Required=$true) { $results[$Name] = $Status }
function Install-WinGet($Id,$Override) {
    $attempts.Add("$Id $Override")
    if ($Id -eq 'Fixture.Missing') { $null = New-Item -ItemType File -Path "$temp\missing.exe" }
}
function Run-Checked { throw 'Unexpected package manager call' }
function Run-Capture($Tool,$Arguments) {
    if ($Tool -like '*broken.exe' -or $Tool -like '*wasm-ld.exe' -or $Tool -like '*powershell.exe') {
        return [pscustomobject]@{Code=1;Text=''}
    }
    if ($Tool -like '*python*.exe') {
        $v = if ($Tool -like '*python315.exe') { '3.15.1' } else { '3.12.9' }
        return [pscustomobject]@{Code=0;Text=(@{exe=$Tool;version=$v} | ConvertTo-Json -Compress)}
    }
    return [pscustomobject]@{Code=0;Text='6.21.0'}
}
try {
    $products = @()
    $toolPaths = [ordered]@{}
    foreach ($file in @('broken.exe','working.exe','python312.exe','python315.exe')) {
        $null = New-Item -ItemType File -Path "$temp\$file"
    }
    $spec = @{Name='Python';File='bh-fake-python.exe';Product='^Fixture';Id='Python.Python.3.13'
              Known=@("$temp\python312.exe","$temp\python315.exe")}
    $py = @(Resolve-BHTool $spec $true $true)
    Confirm ($py.Count -eq 2 -and $py[0].Version -eq [version]'3.15.1') 'Newest supported Python, no minor-version ceiling'
    $spec.Explicit = "$temp\nonexistent.exe"
    $null = Resolve-BHTool $spec $true $true
    Confirm ($results.Python -eq 'BLOCKED') 'Invalid explicit path blocks fallback'
    $aliasFolder = Join-Path $temp 'Microsoft\WindowsApps'
    $null = New-Item -ItemType Directory -Path $aliasFolder -Force
    $null = New-Item -ItemType File -Path "$aliasFolder\python.exe"
    $env:Path = "$aliasFolder;$env:Path"
    $products = @(Get-BHProducts | Where-Object { $_.DisplayName -like '*unresolved alias*' })
    $spec.Remove('Explicit')
    $spec.Known = @("$aliasFolder\python.exe")
    $spec.Product = '^Python Store runtime'
    $state = Find-BHTool $spec
    Confirm ($state.Present -and !$state.Candidates.Count) 'Unresolved Windows Store alias blocks an additional Python'
    $products = @()
    $env:Path = $original
    $spec = @{Name='Fixture';File='bh-absent.exe';Product='^Fixture';Id='Fixture.Missing';Known=@("$temp\broken.exe","$temp\working.exe")}
    $candidate = Resolve-BHTool $spec $true $true
    Confirm ($candidate.Exe -eq "$temp\working.exe") 'Probe alternatives after a broken first candidate'
    $spec.Known = @("$temp\broken.exe")
    $null = Resolve-BHTool $spec $true $true
    Confirm ($results.Fixture -eq 'BLOCKED') 'A damaged binary is not absent'
    $spec.Known = @("$temp\missing.exe")
    $products = @([pscustomobject]@{DisplayName='Fixture 2030'; InstallLocation=$null})
    $null = Resolve-BHTool $spec $true $true
    Confirm ($results.Fixture -eq 'BLOCKED') 'Registration blocks duplicate'
    $products = @()
    $null = Resolve-BHTool $spec $false $true
    $null = Resolve-BHTool $spec $true $false
    Confirm (!$attempts.Count) 'Audit and unrequested tools never install'
    $null = Resolve-BHTool $spec $true $true
    $null = Resolve-BHTool $spec $true $true
    Confirm ($attempts.Count -eq 1 -and $results.Fixture -eq 'PASS') 'Missing tool installed once, then reused'
    $attempts.Clear()
    $spec.Name = 'LLVM'
    $null = Resolve-BHTool $spec $true $true
    Confirm (!$attempts.Count -and $results.LLVM -eq 'BLOCKED') 'Missing linker does not trigger another LLVM'
    Install-BHVisualStudio ([pscustomobject]@{Tools=$true;SDK='10.0.99999.0'})
    Confirm (!$attempts.Count) 'Newer MSVC and SDK reused'
    Install-BHVisualStudio ([pscustomobject]@{Tools=$false;SDK='10.0.99999.0';Path=$null;CanInstall=$true})
    Confirm ($attempts.Count -eq 1 -and $attempts[0] -match 'BuildTools.*VC.Tools.x86.x64' -and $attempts[0] -notmatch 'Windows\d+SDK') 'Build tools without another SDK'
    Confirm ($attempts[0] -notmatch 'Component.Vcpkg') 'Standard build setup leaves vcpkg optional'
    Install-BHVisualStudio ([pscustomobject]@{Tools=$false;SDK='10.0.99999.0';Path=$null;CanInstall=$true}) $true
    Confirm ($attempts.Count -eq 2 -and $attempts[1] -match 'Component.Vcpkg') 'New Windows client workstation can include vcpkg'
    $new = [pscustomobject]@{Exe='new';playwright='conflict 2.0';Pillow='ready'}
    $exact = [pscustomobject]@{Exe='matching';playwright='ready';Pillow='ready'}
    $pins = @('playwright==1.62.0','Pillow==13.0.0')
    $held = $false
    try { Resolve-BHLabPython $temp $pins @($new) 'base' $true } catch { $held = $_.Exception.Message -match 'preserved' }
    Confirm $held 'No downgrade or second copy of new lab dependency'
    Confirm ((Resolve-BHLabPython $temp $pins @($new,$exact) 'base' $true) -eq 'matching') 'Existing compatible lab wins'
    function Codex-Candidates { [pscustomobject]@{Present=$true;Paths=@()} }
    function Run-Checked { $attempts.Add('npm') }
    $attempts.Clear()
    $CodexPath = $null
    $SkipCodex = $false
    $verified = $true
    $python = 'fake'
    $node = 'fake'
    $npmCli = 'fake'
    $codexPrefix = $temp
    Resolve-BHCodex $true
    Confirm (!$attempts.Count -and $results['Codex CLI preflight'] -eq 'BLOCKED') 'A CLI shim blocks a duplicate npm install'
    & {
        # Local synthetic file pin and mocked installer, scoped to this block.
        $lab = Join-Path $temp '1.6.1.4'
        $prior = Join-Path $temp '1.6.1\ui\axe-core'
        $later = Join-Path $temp '1.6.1.3\ui\axe-core'
        $source = Join-Path $temp 'sample.js'
        Set-Content -LiteralPath $source -Value 'fixture'
        $axeHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
        function Install-BHAxe($Destination) {
            $attempts.Add('axe-core')
            $null = New-Item -ItemType Directory -Path $Destination -Force
            Copy-Item -LiteralPath $source -Destination "$Destination\axe.min.js"
        }
        $held = $false
        try { Resolve-BHAxe $lab @() '' $false } catch { $held = $_.Exception.Message -like 'Missing axe-core*' }
        Confirm ($held -and !$attempts.Count) 'Missing axe-core never downloads during inventory'
        $null = New-Item -ItemType Directory -Path $later -Force
        Set-Content -LiteralPath "$later\package.json" -Value '{"name":"axe-core","version":"99.0.0"}'
        $held = $false
        try { Resolve-BHAxe $lab @($later) '' $true } catch { $held = $_.Exception.Message -match 'preserved' }
        Confirm ($held -and !$attempts.Count) 'Preserve newer axe-core and block a duplicate'
        $null = New-Item -ItemType Directory -Path $prior -Force
        Copy-Item -LiteralPath $source -Destination "$prior\axe.min.js"
        $places = @(Get-BHAxePackages $lab $temp '' '')
        $selected = Resolve-BHAxe $lab @($later,$prior) '' $true
        Confirm ($prior -in $places -and $later -in $places -and $selected -eq (Join-Path $prior 'axe.min.js') -and !$attempts.Count) 'Reuse previous release and detect four-part caches'
        Set-Content -LiteralPath "$prior\axe.min.js" -Value 'changed'
        $held = $false
        try { Resolve-BHAxe $lab @() "$prior\axe.min.js" $true } catch { $held = $_.Exception.Message -match 'verified' }
        Confirm ($held -and !$attempts.Count) 'Reject modified explicit scanner even when provisioning'
        $first = Resolve-BHAxe $lab @() '' $true
        $second = Resolve-BHAxe $lab @() '' $true
        Confirm ($attempts.Count -eq 1 -and $first -eq $second) 'Provision missing scanner once and reuse it'
    }
    # Compare both parameter surfaces without starting an installer.
    foreach ($file in @("$PSScriptRoot\..\Install-BH-HarnessTools.ps1","$PSScriptRoot\Setup.ps1")) {
        $metadata = (Get-Command -Name $file -CommandType ExternalScript).Parameters
        Confirm ($metadata['WindowsClient'].ParameterType -eq [switch] -and
                 $metadata['WindowsClientRoot'].ParameterType -eq [string] -and
                 $metadata['DxcPath'].ParameterType -eq [string]) "Client switches in $([IO.Path]::GetFileName($file))"
    }
    Write-Host "$($checks.Count) workstation regression checks passed."
} finally {
    $env:Path = $original
    Remove-Item -LiteralPath $temp -Recurse -Force
}
