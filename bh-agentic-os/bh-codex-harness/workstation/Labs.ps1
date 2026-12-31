# Package and browser discovery for the Windows workstation installer.
# No pip calls or directory creation in audit mode. Never provision a base Python.

function Get-BHLabPythonInfo([string]$Exe) {
    $code = @'
import importlib.metadata as meta, json, re, struct, sys
if sys.platform != 'win32' or sys.version_info < (3,12) or struct.calcsize('P') != 8 or not __debug__:
    raise SystemExit(2)
def inspect(name, pin):
    try:
        version = meta.version(name)
    except meta.PackageNotFoundError:
        return 'missing'
    if version != pin:
        # Only an unambiguously older stable release can be upgraded in place.
        if re.fullmatch(r'\d+(\.\d+)*', version) and tuple(map(int, version.split('.'))) < tuple(map(int, pin.split('.'))):
            return 'older ' + version
        return 'conflict ' + version
    try:
        if name == 'playwright':
            import playwright.sync_api
        elif name == 'Pillow':
            import PIL.Image
        else:
            from websockets.sync.client import connect
            if not callable(connect):
                return 'broken'
    except Exception:
        return 'broken'
    return 'ready'
print(json.dumps(dict(venv=sys.prefix != sys.base_prefix,
    playwright=inspect('playwright', '1.62.0'), Pillow=inspect('Pillow', '13.0.0'),
    websockets=inspect('websockets', '16.0'))))
'@
    $r = Run-Capture $Exe @('-I','-B','-c',$code)
    if ($r.Code -ne 0) { return $null }
    try {
        $result = ($r.Text -split '\r?\n')[-1] | ConvertFrom-Json -ErrorAction Stop
        $result | Add-Member -NotePropertyName Exe -NotePropertyValue $Exe
        return $result
    } catch { return $null }
}

function Resolve-BHLabPython {
    param([string]$Folder, [string[]]$Requirements, [object[]]$Inventory,
          [string]$Base, [bool]$Provision)
    $exe = Join-Path $Folder 'Scripts\python.exe'
    $current = $null
    $conflict = $null
    foreach ($py in $Inventory) {
        if ($py.Exe -eq $exe) { $current = $py }
        $complete = $true
        foreach ($pin in $Requirements) {
            $name = ($pin -split '==')[0]
            $status = $py.$name
            if ($status -ne 'ready') { $complete = $false }
            if ($status -like 'conflict*' -or $status -eq 'broken') {
                $conflict = "$pin required, found $status in $($py.Exe)"
            }
        }
        # A complete set wins even when another installation has a conflicting version.
        if ($complete) { return $py.Exe }
    }
    if ($conflict) { throw "$conflict. Existing packages preserved. Select a compatible environment or resolve the release pin." }
    if (!$Provision) { throw "Missing compatible $($Requirements -join ', '). Run -Install." }
    if (!$current) {
        if (Test-Path -LiteralPath $Folder) { throw "Incomplete environment at $Folder. Inspect before retrying." }
        if (!$Base) { throw 'No suitable installed base Python. Select a working x64 Python 3.12+.' }
        Run-Checked $Base @('-I','-B','-m','venv',$Folder)
        $current = Get-BHLabPythonInfo $exe
    }
    if (!$current -or !$current.venv) { throw "Refusing to install outside a verified virtual environment at $Folder." }
    foreach ($pin in $Requirements) {
        $name = ($pin -split '==')[0]
        if ($current.$name -eq 'broken' -or $current.$name -like 'conflict*') { throw "Resolve $name in $Folder before retrying." }
    }
    # Do not request packages that already meet the release contract.
    $missing = @($Requirements | Where-Object {
        $name = ($_ -split '==')[0]
        $current.$name -ne 'ready'
    })
    if (!$missing.Count) { return $exe }
    Run-Checked $exe (@('-I','-B','-m','pip','--isolated','install','--disable-pip-version-check',
        '--only-binary=:all:','--index-url','https://pypi.org/simple') + $missing)
    $checked = Get-BHLabPythonInfo $exe
    foreach ($pin in $Requirements) {
        $name = ($pin -split '==')[0]
        if (!$checked -or $checked.$name -ne 'ready') { throw "Cannot verify $pin in $Folder." }
    }
    return $exe
}

function Resolve-BHChromium([string]$Exe, [string[]]$Caches, [bool]$Provision) {
    # Ask the pinned driver for its expected build without opening a browser.
    $code = @'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    p.request.new_context().dispose()
    print(p.chromium.executable_path)
'@
    $oldPath = $env:PLAYWRIGHT_BROWSERS_PATH
    $oldGC = $env:PLAYWRIGHT_SKIP_BROWSER_GC
    try {
        $env:PLAYWRIGHT_SKIP_BROWSER_GC = '1'
        $env:PLAYWRIGHT_BROWSERS_PATH = $Caches[0]
        $result = Run-Capture $Exe @('-I','-B','-c',$code)
        if ($result.Code -ne 0 -or ![IO.Path]::IsPathFullyQualified($result.Text)) {
            throw 'Could not locate the browser expected by the pinned Playwright driver.'
        }
        $relative = [IO.Path]::GetRelativePath($Caches[0], $result.Text)
        if (!($relative -match '^chromium-(\d+)[\\/]')) { throw 'Unexpected Playwright browser layout. Verify the browser cache.' }
        $revision = [long]$Matches[1]
        $conflict = $null
        foreach ($cache in ($Caches | Select-Object -Unique)) {
            if (!$cache) { continue }
            if ($cache -eq '0') {
                # Playwright's hermetic layout is relative to the installed driver.
                $env:PLAYWRIGHT_BROWSERS_PATH = '0'
                $local = Run-Capture $Exe @('-I','-B','-c',$code)
                $env:PLAYWRIGHT_BROWSERS_PATH = $Caches[0]
                if ($local.Code -ne 0 -or !$local.Text.EndsWith($relative)) { throw 'Could not inspect hermetic browser cache.' }
                $cache = $local.Text.Substring(0, $local.Text.Length - $relative.Length)
            }
            if (!(Test-Path -LiteralPath $cache -PathType Container)) { continue }
            $cache = (Resolve-Path -LiteralPath $cache).Path
            $browser = Join-Path $cache $relative
            if (Test-Path -LiteralPath $browser -PathType Leaf) {
                return [pscustomobject]@{Chromium=$browser; Cache=$cache}
            }
            foreach ($entry in (Get-ChildItem -LiteralPath $cache -Filter 'chromium-*' -Directory)) {
                if ($entry.Name -match '^chromium-(\d+)$' -and [long]$Matches[1] -ge $revision) {
                    $conflict = $entry.FullName
                }
            }
        }
        if ($conflict) { throw "Found a newer or incomplete browser at $conflict. Supply a cache with Chromium revision $revision." }
        if (!$Provision) { throw "Missing Playwright Chromium revision $revision. Run -Install." }
        Run-Checked $Exe @('-I','-B','-m','playwright','install','chromium','--no-shell')
        if (!(Test-Path -LiteralPath $result.Text -PathType Leaf)) { throw 'Chromium executable missing after installation.' }
        return [pscustomobject]@{Chromium=$result.Text; Cache=$Caches[0]}
    } finally {
        $env:PLAYWRIGHT_BROWSERS_PATH = $oldPath
        $env:PLAYWRIGHT_SKIP_BROWSER_GC = $oldGC
    }
}

function Invoke-BHLabs {
    param([string[]]$Interpreters, [string]$LabRoot, [bool]$Browser, [bool]$Relay,
          [bool]$ProvisionBrowser, [bool]$ProvisionRelay)
    $output = [pscustomobject]@{ BrowserPython=$null; RelayPython=$null; Chromium=$null; Cache=$null }
    if (!$Browser -and !$Relay) { return $output }
    $parent = Split-Path -Parent $LabRoot
    $roots = @($LabRoot)
    if (Test-Path -LiteralPath $parent -PathType Container) {
        $roots += @(Get-ChildItem -LiteralPath $parent -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match '^\d+\.\d+\.\d+(\.\d+)?$' -and !$_.LinkType } | ForEach-Object FullName)
    }
    $candidates = @(foreach ($rootDir in ($roots | Select-Object -Unique)) {
        foreach ($kind in @('browser','relay')) {
            $exe = Join-Path $rootDir "$kind\Scripts\python.exe"
            if (Test-Path -LiteralPath $exe -PathType Leaf) { $exe }
        }
    })
    $basePython = $null
    $inventory = @(foreach ($exe in (($candidates + @($Interpreters)) | Where-Object { $_ } | Select-Object -Unique)) {
        $item = Get-BHLabPythonInfo $exe
        if ($item) {
            if (!$basePython -and $exe -in $Interpreters) { $basePython = $exe }
            $item
        }
    })
    if ($Browser) {
        try {
            $output.BrowserPython = Resolve-BHLabPython (Join-Path $LabRoot 'browser') @('playwright==1.62.0','Pillow==13.0.0') $inventory $basePython $ProvisionBrowser
            Record 'Browser packages' PASS "Playwright 1.62.0, Pillow 13.0.0 | $($output.BrowserPython)"
            $caches = @((Join-Path $LabRoot 'chromium'),$env:PLAYWRIGHT_BROWSERS_PATH,
                        (Join-Path $env:LOCALAPPDATA 'ms-playwright'))
            $caches += @($roots | ForEach-Object { Join-Path $_ 'chromium' })
            $match = Resolve-BHChromium $output.BrowserPython $caches $ProvisionBrowser
            $output.Chromium = $match.Chromium
            $output.Cache = $match.Cache
            Record 'Chromium' PASS $match.Chromium
        } catch { Record 'Browser lab' BLOCKED $_.Exception.Message }
    }
    if ($Relay) {
        try {
            $output.RelayPython = Resolve-BHLabPython (Join-Path $LabRoot 'relay') @('websockets==16.0') $inventory $basePython $ProvisionRelay
            Record 'Nakama relay tools' PASS "websockets 16.0 | $($output.RelayPython)"
        } catch { Record 'Nakama relay tools' BLOCKED $_.Exception.Message }
    }
    return $output
}
