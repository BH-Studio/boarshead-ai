# Windows client guide

## Prepare the Windows toolchain

Use the Windows client profile only for an approved native player. Existing native and web projects keep their target names. A Windows build of a simulation or server can run without graphics. Game-specific packages, renderers and user settings stay in the game.

### 1. Preview the workstation

From a trusted full checkout, open PowerShell in bh-agentic-os/bh-codex-harness. Confirm the distribution. Check the inventory before provisioning. The preview can report missing capabilities, which you can resolve using the next step.

~~~powershell
python -B verify_release.py
if ($LASTEXITCODE) { throw 'Check the harness distribution' }
.\Install-BH-HarnessTools.ps1 -WindowsClient
~~~

Inspect the report. Verify the selected Visual Studio instance, x64 MSVC, Windows SDK, CMake, Ninja, SDL3, SDL3_ttf and DXC. Use -WindowsClientRoot for an existing development prefix and -DxcPath for a specific compiler. Apply the same options throughout. A conflicting installation needs review.

### 2. Supply missing tools

The optional install command can provision missing dependencies through the normal workstation installer and a pinned vcpkg manifest. The client smoke check loads the selected libraries and compiles a shader. Keep project dependencies under their own reviewed version policy.

~~~powershell
$report = Join-Path $env:TEMP "bh-client-$([guid]::NewGuid()).json"
.\Install-BH-HarnessTools.ps1 -WindowsClient -Install -ReportPath $report
if ($LASTEXITCODE) { throw 'Inspect the private setup report' }
Get-Content -LiteralPath $report -Raw | ConvertFrom-Json |
    Select-Object Ready, Blockers, Evidence
~~~

Record the report path. Reopen the terminal after provisioning. If vcpkg is missing from an existing Visual Studio installation, enable that component or supply a trusted standalone manager. See workstation/README.md for discovery and cache details.

> A compiler smoke check verifies a build path. Only a running graphical player can supply rendering evidence.

## Build the ship and gate lab

### 3. Create an isolated Release package

Open x64 Developer PowerShell in the harness folder. Use the JSON report path from page 105. Keep the source tree and output separate. The lab uses a reviewed CMake preset, MSVC, SDL GPU, DXC and two HLSL entry points. Its control test runs through CTest before staging.

~~~powershell
$path = Read-Host 'Private workstation JSON report'
$t = (Get-Content -Raw -LiteralPath $path | ConvertFrom-Json).Tools
if (!$t.Ninja -or !$t.DXC -or !$t.SDL3_DIR) { throw 'Check setup' }
$env:Path = (Split-Path -Parent $t.Ninja) + ';' + $env:Path
$lab = Join-Path $env:TEMP "bh-win-$([guid]::NewGuid())"
python -B examples/windows/run.py build --out $lab `
    --sdl $t.SDL3_DIR --dxc $t.DXC --cmake $t.CMake
if ($LASTEXITCODE) { throw 'Check the build or CTest output' }
Get-Content -LiteralPath "$lab/inventory.json"
~~~

Review the executable, SDL3.dll and both DXIL files against the intended sources, compiler, runtime and build output. Record the approved inventory digest from the build in a separate trusted location. Use the same staged package throughout one comparison.

### 4. Measure a graphical run

Use an unlocked disposable Windows session with a visible window and network access denied. The test uses a fresh directory and limits its process lifetime. Never use a personal game session for automation.

~~~powershell
$approved = Read-Host 'Approved inventory SHA-256 in lowercase'
$out = Join-Path $lab "capture-$([guid]::NewGuid())"
python -B examples/windows/run.py run --package "$lab/package" `
    --inventory "$lab/inventory.json" --sha256 $approved --out $out
if ($LASTEXITCODE) { throw "Inspect the player and captures in $out" }
Get-Content -LiteralPath "$out/summary.json"
~~~

> A changed runtime, extra file or stale shader invalidates the package. Rebuild and review the inventory before retesting.

## Read a Windows result

### 5. Trace the motion and display

At tick 0 the camera is at x = 0. At ticks 60 and 120 the camera has moved to x = 1 and x = 2. A fixed panel at (4, 3, -10) projects to (400, 120), (380, 120) and (360, 120) with a focal length of 200 pixels. The ship should stay in front of the camera while the panel moves left.

Open the three PPM files in the private output folder. Check the yellow panel, cyan hull and green speed bar. The bar spans 100 pixels at full speed. A frozen frame fails even when the state report is correct. These are GPU readbacks of the lab canvas. A display-latency claim needs independent timing at the physical display.

### 6. Compare control paths

The probe tests mapped virtual gamepad values separately from its scripted motion. For physical observations launch the same executable interactively.

~~~powershell
& "$lab/package/WindowsLab.exe"
if ($LASTEXITCODE) { throw 'Inspect the player diagnostic' }
~~~

Release held controls. Press and release Enter or the south face button. Strafe with A and D, move the mouse or use the left stick. Brake with Space or the south button. Press Esc while moving. Repeat after a focus change, minimization and removal of the active controller.

At 60 input intervals per second, keep flight blocked through eight neutral intervals. After nine, allow Resume only. Hold the button, release it, then press again. The first press must never trigger Brake. The input clock runs during a local pause while simulation time stays frozen.

### 7. Interpret the result

Exit 0 means the selected operation passed. A measured failure returns 1. An unavailable platform returns 2. A malformed result, launch or cleanup problem returns 3. Keep all errors visible in the return. Use the native playtest checklist to compare a clean and a deliberately broken case.

> A virtual gamepad confirms a controlled code path. Repeat the task with physical devices, identifying controller model, USB or Bluetooth and any emulation layer.

## Bring the checks into a game

### 8. Separate ownership and evidence

Use pages 98-104 to upgrade each authorized checkout. Preserve the project, targets, catalog and private bindings. Assign common build files once. Separate the desktop host, browser host, shared presentation, portable rules and protected expectations. Confirm exact framework deliveries before binding them. A planned module reserves an owner only.

Place the test bridge and known-good expectations under protected game paths. Pin the executable inventory, runner, content and required sidecars. Keep interactive controls out of public packages. Retain K13 version 1.0.0. Use the windows-client mode under native and a separate web check. Read Docs/Harness/WINDOWS.md for the adapter example.

### 9. Check cross-client motion

Use replay version 2 for simultaneous analog input. Supply all six axes, held actions, press and release edges, logical owner and control epoch. Review a predicted path separately from the implementations. Use fixed-clock schedules at 30, 60 and 144 frames per second. Compare both targets against the prediction and against each other.

For a short flight trial, proposed tolerances are 0.05 m in position, 0.01 m/s in velocity and 0.1 degrees in orientation. Require exact discrete states. Preserve the first differing field and tick. A correct simulation can still show stale text. Compare visible labels, camera, projected cues and control focus independently.

### 10. Measure hardware and player outcomes

For the flight comparison use 1920 by 1080, a 30-second warm-up and three 120-second samples at each load. Check 1, 5 and 20 visible hulls. Keep 40 for stress. Record how many ships actually simulate with sweeps. Compare frame, CPU, GPU and flight costs, stalls, missed frames and peak memory. Keep synchronized video timing distinct from submission timing.

Use the Windows evaluation checklist for offline telemetry, display recovery, resolution, text scaling, physical controllers and player studies. An unavailable observation remains open. Return the exact build and evidence, review findings and unresolved player decisions.

> Approval of a Windows design does not authorize game implementation, a framework delivery, a multiplayer provider or publication.
