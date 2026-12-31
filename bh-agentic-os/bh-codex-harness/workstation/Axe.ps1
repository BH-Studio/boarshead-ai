# Dot-sourced by Setup.ps1. Compare local files without executing third-party JS.
$axeVersion = '4.14.1'
$axeHash = '29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c'

function Get-BHAxePackages([string]$LabRoot, [string]$Distribution, [string]$NodeExe, [string]$Npm) {
    Join-Path $LabRoot 'ui\axe-core'
    $parent = Split-Path -Parent $LabRoot
    foreach ($entry in (Get-ChildItem -LiteralPath $parent -Directory -ErrorAction SilentlyContinue)) {
        if ($entry.Name -match '^\d+\.\d+\.\d+(\.\d+)?$' -and !$entry.LinkType) {
            Join-Path $entry.FullName 'ui\axe-core'
        }
    }
    # Check existing local and global npm locations without fetching metadata.
    $places = @($Distribution, (Get-Location).Path, "$env:APPDATA\npm", $env:NPM_CONFIG_PREFIX)
    if ($NodeExe -and $Npm) {
        foreach ($scope in @('--global','--no-global')) {
            $prefix = Run-Capture $NodeExe @($Npm,'prefix',$scope,'--offline','--no-update-notifier')
            if (!$prefix.Code -and $prefix.Text -match '^[A-Z]:\\') { $places += $prefix.Text }
        }
    }
    foreach ($place in ($places | Where-Object { $_ } | Select-Object -Unique)) {
        "$place\node_modules\axe-core"
    }
}

function Test-BHAxeFile([string]$File) {
    return ((Test-Path -LiteralPath $File -PathType Leaf) -and
        (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash -eq $axeHash)
}

function Install-BHAxe([string]$Destination) {
    # No npm installation hooks, config edits or global modules. Check the npm
    # archive integrity before parsing, then select only the three named files.
    $unpack = @'
import base64, hashlib, io, json, pathlib, sys, tarfile
root = pathlib.Path(sys.argv[1])
data = (root / 'axe.tgz').read_bytes()
expected = 'FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ=='
if base64.b64encode(hashlib.sha512(data).digest()).decode() != expected:
    raise SystemExit(2)
with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
    for name in ('axe.min.js', 'package.json', 'LICENSE'):
        member = archive.getmember('package/' + name)
        if not member.isfile():
            raise SystemExit(2)
        with archive.extractfile(member) as src, (root / name).open('xb') as dst:
            dst.write(src.read())
metadata = json.loads((root / 'package.json').read_bytes())
if metadata['name'] != 'axe-core' or metadata['version'] != sys.argv[2]:
    raise SystemExit(2)
'@
    $folder = Split-Path -Parent $Destination
    $null = New-Item -ItemType Directory -Path $folder -Force
    $stage = Join-Path $folder "stage-$([guid]::NewGuid())"
    $null = New-Item -ItemType Directory -Path $stage
    try {
        $changes.Add("axe-core@$axeVersion")
        $url = "https://registry.npmjs.org/axe-core/-/axe-core-$axeVersion.tgz"
        Invoke-WebRequest -Uri $url -OutFile "$stage\axe.tgz" -MaximumRedirection 0 -TimeoutSec 90
        $check = Run-Capture $python @('-I','-B','-c',$unpack,$stage,$axeVersion)
        if ($check.Code -or !(Test-BHAxeFile "$stage\axe.min.js")) {
            throw 'axe-core archive or JavaScript verification failed. Existing installations were preserved.'
        }
        Remove-Item -LiteralPath "$stage\axe.tgz"
        [IO.Directory]::Move($stage,$Destination)
    } finally {
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    }
}

function Resolve-BHAxe([string]$LabRoot, [string[]]$Packages, [string]$Explicit, [bool]$Apply) {
    if ($Explicit) {
        if (!(Test-BHAxeFile $Explicit)) { throw "Select a verified axe-core $axeVersion axe.min.js with -AxePath." }
        return (Resolve-Path -LiteralPath $Explicit).Path
    }
    $target = Join-Path $LabRoot 'ui\axe-core'
    $conflict = $null
    foreach ($pkg in ((@($target) + $Packages) | Select-Object -Unique)) {
        if (!(Test-Path -LiteralPath $pkg)) { continue }
        $js = Join-Path $pkg 'axe.min.js'
        if (Test-BHAxeFile $js) { return (Resolve-Path -LiteralPath $js).Path }
        # Only an identifiable older package outside our destination permits
        # installation. Preserve newer, unreadable and damaged copies.
        try {
            $metadata = Get-Content -LiteralPath "$pkg\package.json" -Raw | ConvertFrom-Json
            if ($pkg -ne $target -and $metadata.name -eq 'axe-core' -and
                $metadata.version -match '^\d+\.\d+\.\d+$' -and
                [version]$metadata.version -lt [version]$axeVersion) { continue }
        } catch { }
        $conflict = $pkg
    }
    if ($conflict) { throw "Existing axe-core at $conflict preserved. Select a verified $axeVersion file with -AxePath." }
    if (!$Apply) { throw "Missing axe-core $axeVersion. Use -Install or -AxePath." }
    Install-BHAxe $target
    $js = Join-Path $target 'axe.min.js'
    if (!(Test-BHAxeFile $js)) { throw 'Installed axe-core did not pass the release pin.' }
    return $js
}
