function Codex-Candidates([string]$Python) {
    $probe=@'
import json,sys
sys.path.insert(0,sys.argv[1])
from codex_install import discover
print(json.dumps([str(p) for p in discover()]))
'@
    $r = Run-Capture $Python @('-I','-B','-c',$probe,$root)
    if ($r.Code) { throw 'Native CLI discovery failed. Check the checkout and use -CodexPath.' }
    $paths = @($r.Text | ConvertFrom-Json)
    $prefixes = @($codexPrefix,"$env:APPDATA\npm",$env:NPM_CONFIG_PREFIX)
    if ($node -and $npmCli) {
        $configured = Run-Capture $node @($npmCli,'prefix','--global','--offline','--no-update-notifier')
        if (!$configured.Code -and $configured.Text -match '^[A-Z]:\\') { $prefixes += $configured.Text }
    }
    $prefixes += @(Get-ChildItem -Path "$(Split-Path -Parent $lab)\*\codex" -Directory -ErrorAction SilentlyContinue | ForEach-Object FullName)
    $shims = @(Get-Command codex.cmd,codex.ps1 -CommandType Application,ExternalScript -All -ErrorAction SilentlyContinue | ForEach-Object Source)
    $prefixes += @($shims | ForEach-Object { Split-Path -Parent $_ })
    $seen = [bool]$shims.Count
    foreach ($prefix in ($prefixes | Where-Object { $_ } | Select-Object -Unique)) {
        $pkg = Join-Path $prefix 'node_modules\@openai'
        if (!(Test-Path -LiteralPath $pkg -PathType Container)) { continue }
        if (Test-Path -LiteralPath "$pkg\codex") { $seen = $true }
        $paths += @(Get-ChildItem -LiteralPath $pkg -Filter codex.exe -File -Recurse -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match 'x86_64-pc-windows-msvc|win32-x64' } | ForEach-Object FullName)
    }
    $paths += @(Get-ChildItem -Path "$HOME\.vscode*\extensions\openai.chatgpt-*\bin\*\codex.exe","$HOME\.local\bin\codex.exe" -File -ErrorAction SilentlyContinue | ForEach-Object FullName)
    $native = @($paths | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) } |
        ForEach-Object { (Resolve-Path -LiteralPath $_).Path } | Select-Object -Unique)
    return [pscustomobject]@{Paths=$native; Present=[bool]($native.Count -or $seen)}
}

function Codex-VersionOK([string]$Path,[string]$Python) {
    $code=@'
import sys
sys.path.insert(0,sys.argv[1])
from pathlib import Path
from codex_install import version_number,invoke
try:
    print(version_number(invoke(Path(sys.argv[2]),['--version'],sys.argv[1]).stdout.decode('utf8','replace')))
except (OSError,ValueError): sys.exit(2)
'@
    return ((Run-Capture $Python @('-I','-B','-c',$code,$root,$Path)).Code -eq 0)
}
function Resolve-BHCodex([bool]$Apply) {
    if ($SkipCodex) { Record 'Codex CLI preflight' SKIP 'Manual harness mode.' $false; return }
    try {
        if (!$verified) { throw 'A verified distribution is required.' }
        if ($CodexPath) {
            $selected = (Resolve-Path -LiteralPath $CodexPath).Path
            if ([IO.Path]::GetFileName($selected) -ne 'codex.exe') { throw 'Supply the path to a native codex.exe.' }
        } else {
            $inventory = Codex-Candidates $python
            if (!$inventory.Present -and $Apply) {
                if (!$npmCli) { throw 'Supply Node.js and npm first.' }
                $changes.Add('@openai/codex')
                Run-Checked $node @($npmCli,'install','--global','--prefix',$codexPrefix,
                    '--registry','https://registry.npmjs.org/','--no-audit','--no-fund','@openai/codex')
                $inventory = Codex-Candidates $python
            }
            $good = @($inventory.Paths | Where-Object { Codex-VersionOK $_ $python })
            if ($good.Count -gt 1) { throw ('Select one native CLI via -CodexPath. Candidates include ' + ($good -join ' | ')) }
            if (!$good.Count) {
                if ($inventory.Present) { throw 'Existing Codex installation detected. Repair it or select a compatible codex.exe with -CodexPath.' }
                throw 'Missing native Codex CLI. Run -Install or supply -CodexPath.'
            }
            $selected = $good[0]
        }
        $toolPaths['Codex']=$selected
        # Explicit path selection can be reused with install.py --codex.
        Record 'Codex native executable' PASS $selected
        $preflight=@'
import sys,json
sys.path.insert(0,sys.argv[1])
from codex_install import inspect
try:
    r=inspect(sys.argv[2]); print(json.dumps({'version':r['version'],'model':r['model'],'efforts':r['efforts']}))
except (ValueError,OSError) as e:
    print(str(e)); sys.exit(2)
'@
        $r=Run-Capture $python @('-I','-B','-c',$preflight,$root,$selected)
        if ($r.Code -eq 0) { Record 'Codex CLI preflight' PASS $r.Text }
        else { Record 'Codex CLI preflight' BLOCKED "Native CLI installed but compatibility/login unresolved: $($r.Text). Sign in with ChatGPT using reviewed codex.exe; rerun -CodexPath. No model call made." }
    } catch { Record 'Codex CLI preflight' BLOCKED $_.Exception.Message }
}
