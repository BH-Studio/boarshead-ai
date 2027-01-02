# Windows lab · A ship and a fixed gate

Use this small standalone player to check the Windows toolchain, SDL GPU on Direct3D 12, mapped virtual input and GPU readback. The lab lives in the distribution. Keep its probe mode out of games and public packages.

## Build a private candidate

Start at the harness root in **x64 Developer PowerShell** with MSVC, Ninja, CMake 3.24 or newer and Python 3.12+. Use the reviewed report from the [Windows workstation profile](../../workstation/README.md). The lab needs a shared SDL3 build with its imported CMake target, an x64 DXC toolchain, and an interactive desktop. Its status cues use geometry. SDL3_ttf is a separate workstation check.

~~~powershell
$report = Get-Content -Raw -LiteralPath (Read-Host 'Private workstation JSON report') | ConvertFrom-Json
$t = $report.Tools
if (!$t.SDL3_DIR -or !$t.DXC -or !$t.CMake -or !$t.Ninja) { throw 'Review workstation checks' }
$env:Path = (Split-Path -Parent $t.Ninja) + [IO.Path]::PathSeparator + $env:Path
$lab = Join-Path $env:TEMP "bh-win-$([guid]::NewGuid())"
python -B examples/windows/run.py build --out $lab --sdl $t.SDL3_DIR --dxc $t.DXC --cmake $t.CMake
if ($LASTEXITCODE) { throw 'Review CMake, controls and shader diagnostics' }
Get-Content -LiteralPath "$lab/inventory.json"
~~~

[run.py](run.py) chooses a fresh directory outside the checkout. The [preset](CMakePresets.json) uses its BH_WINDOWS_LAB environment variable for both build and staging. DXC compiles [two entry points](scene.hlsl) to Shader Model 6.0 and CMake stages exactly WindowsLab.exe, SDL3.dll, scene.vs.dxil and scene.ps.dxil. Resolve the compiler, import library, runtime dependencies, origin, versions and relevant notices before relying on a package. Retain its inventory digest separately after review. A changed package needs a fresh inventory and review.

## Run the scripted check

Use a fresh output directory with the same approved package. Keep the session unlocked and the window visible. Run in a disposable account with external access denied. Store raw frames and diagnostics privately.

~~~powershell
$approved = Read-Host 'Previously reviewed inventory SHA-256 in lowercase'
$out = Join-Path $lab "capture-$([guid]::NewGuid())"
python -B examples/windows/run.py run --package "$lab/package" --inventory "$lab/inventory.json" --sha256 $approved --out $out
if ($LASTEXITCODE) { throw "Review player, package and evidence in $out" }
Get-Content -LiteralPath "$out/summary.json"
~~~

The wrapper checks all four files, launches the owned player with a new session nonce and rechecks the package. The player uses the actual SDL backend name. It renders a perspective scene into a fixed RGBA8 canvas, blits to the window, downloads the same canvas and waits on a GPU fence before mapping. Each frame is a binary RGB PPM. Inspect report.json and all three images alongside the independent checks in the summary.

| Evidence | Expected observation |
| --- | --- |
| Anchor | At ticks 0, 60 and 120 the yellow panel centers near (400,120), (380,120) and (360,120). Its world center is (4,3,−10) with camera x of 0, 1 and 2 and a focal length of 200 pixels. |
| Hull and speed | The cyan hull remains visible below the reticle. The green bar is empty at rest and spans 100 pixels at full speed. |
| Recovery | Held movement interrupts the neutral count. Eight neutral intervals still block input. Nine permit only Resume. Holding South cannot leak into Brake. Release precedes fresh movement. |
| Virtual controller | A test-owned SDL virtual joystick changes Left X and South. The probe reads both through mapped gamepad calls and detaches the joystick. This check is separate from the scripted movement samples. |

Exit 0 requires the requested operation to succeed. Exit 1 from the measured run signals a failed assertion, 2 reports an unavailable platform and 3 reports an operational error. Run `python -B examples/windows/run.py --help` for the command list.

## Exercise a real device

Run `& "$lab/package/WindowsLab.exe"` in the same disposable session. Release controls, then press and release Enter or the south face button. Move laterally with A/D, relative mouse motion or the left stick. Brake with Space or South. The camera follows the ship. Press Esc to pause. Test focus loss, minimization and active pad removal, then resume. Close the window to exit. Only the first mapped pad is selected. Record the controller and connection path separately.

The lab covers one bounded horizontal movement and a small layered scene. The canvas stays at 640×360 and scales with letterboxing. A GPU error stops the run. Depth occlusion, six-axis flight, real device recovery, display latency, physical pad behavior, accessibility, network-attempt monitoring and performance on named hardware all require separate evidence. No application network service is needed.

## Portable control test

[controls_test.cpp](controls_test.cpp) exercises the input clock without SDL. CMake registers it as WindowsLabControls. For a separate C++17 check, compile the file with a local compiler and run the resulting executable outside the source tree. The control model must reject a held or premature Resume and require a fresh input after interruption.

The [SDL GPU shader conventions](https://wiki.libsdl.org/SDL3/SDL_CreateGPUShader), [swapchain rules](https://wiki.libsdl.org/SDL3/SDL_WaitAndAcquireGPUSwapchainTexture), [readback fence requirement](https://wiki.libsdl.org/SDL3/SDL_DownloadFromGPUTexture) and [virtual joystick API](https://wiki.libsdl.org/SDL3/SDL_AttachVirtualJoystick) explain the calls in [main.cpp](main.cpp).
