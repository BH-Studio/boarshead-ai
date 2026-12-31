# Optional browser pilot · BH 1.6.1.3

Exercise **input → WebAssembly state → rendered pixels** in Chromium. The fixture runs two synthetic K13 plans in separate temporary Git repositories. It never opens an existing game, contacts Codex, calls a model or grants acceptance. Normal harness installation and tests work without the browser dependencies.

## Run from the harness distribution

For Windows release qualification the [Windows validator](../../evaluations/WINDOWS-1.4.1.md) already includes this pilot when called with `--with-browser`. Use the procedure below for a standalone run.

Use a trusted checkout, Python 3.12+, Git, and a private output path outside the repo. Use a temporary environment with the pinned Playwright and Pillow packages. The companion [Three.js r160 build and MIT notice](https://github.com/BH-Studio/boarshead-ai/tree/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.3.0) are included in a full studio clone. In a standalone distribution add `--three FULL_PATH` to point to the same file. The runner converts CRLF to LF in memory, then requires the pinned SHA-256 before copying the approved bytes into the disposable game. It never changes the vendor file.

The following optional setup downloads browser test dependencies into an isolated environment. Skip the downloads if you have already provisioned them. No browser setup runs during harness installation.

~~~powershell
$lab = Join-Path $env:TEMP ('bh13-' + [guid]::NewGuid().ToString('N').Substring(0,8))
python -m venv --copies "$lab-env"
if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }
$py = Join-Path "$lab-env" 'Scripts/python.exe'
& $py -m pip install playwright==1.62.0 Pillow==13.0.0
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
$env:PLAYWRIGHT_BROWSERS_PATH = "$lab-browsers"
& $py -m playwright install chromium
if ($LASTEXITCODE -ne 0) { throw 'Browser installation failed' }
$browser = & $py -c "from playwright.sync_api import sync_playwright as p
with p() as driver:
    driver.request.new_context().dispose()
    print(driver.chromium.executable_path)"
if ($LASTEXITCODE -ne 0) { throw 'Browser path unavailable' }
~~~

Review the executable before use. You can also set `$py` and `$browser` to existing approved absolute paths and choose a new `$lab`. Keep each output directory private. The runner records and checks the selected browser digest before each launch. Different browser builds can render differently.

~~~powershell
$out = "$lab-results"
& $py -B examples/playtest/run_pilot.py --browser $browser --out $out
if ($LASTEXITCODE -ne 0) { throw 'Unexpected result. Retain the run and inspect the failure.' }
$report = Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json') | ConvertFrom-Json
$report.matrix.checks
$report.closure.phase
$final = Join-Path $out ('closure/runs/' + $report.closure.receipts[-1])
& $py -B examples/playtest/audit.py $final WebClean
if ($LASTEXITCODE -ne 0) { throw 'Local trace or frames could not be verified' }
~~~

On Linux or macOS, use the same Python scripts with an isolated Python executable, `--browser` pointing to a reviewed native Chromium executable and `--out` pointing to a new private directory. Create the environment with `python3 -m venv --copies`. Runner bindings resolve symlinks, which could otherwise leave the virtual environment.

## Read the two results together

Each browser check first tries the shot on ticks 0, 9 and 11 in a separate page. Both the clean and one-tick-late implementations pass that coarse test. The runner resets the scene before testing ticks 0, 9 and 10. Only the late implementation misses the tick 10 shot. The trace records both sequences.

The first plan intentionally includes three defects. Its expected overall phase is **FAILED**. The second plan runs only the clean scenario, repeats it at final closure, exports the local return and stops at **REVIEW**. The driver exits successfully only when the specific assertions, prerequisite behavior, trace repeatability and separate frame audit all match. A crash or generic nonzero exit cannot substitute for a reproduced defect.

| Check | Expected | What distinguishes it |
| --- | --- | --- |
| WebClean | PASS | Fire at tick 0, move while D is held, release, reject at 9 and fire at 10 |
| WebLate | FAIL | Only the tick 10 shot is wrongly denied |
| WebFrozen | FAIL | State moves but the pixel center stays at 119.5 instead of 209.5 |
| WebStuck | FAIL | The input event arrives but neither position nor pixels advance |
| RequiresLate | BLOCKED | No browser starts after the failed prerequisite |
| CleanRepeat | PASS | The clean trace matches byte for byte on this target |

The [scene](scene.js) instantiates a small import-free WASM module with integer step and firing functions. Three.js draws a 400 × 200 WebGL scene. The [runner](probe.py) records a fresh timeline and three PNGs, samples a scanline and emits only measured observations. The page is offline and uses software rendering. Use these settings only in this disposable fixture. No hardware performance, native C++ parity, network, editor or real game claim follows from this test.

## Evidence and limits

- `environment.json` identifies the fixture, executable and package versions. Each plan keeps its approved synthetic package, planning map and fresh receipts under `matrix/` or `closure/`. `summary.json` is written only after a successful exercise.
- The [auditor](audit.py) checks the trusted receipt's direct files, the trace digest in stdout and the three frame digests. The driver tests replacement and deletion on copies and inside the disposable game. It restores the original bytes before retaining evidence. Use the original run directory name when auditing a copy.
- The [coordinator](../../project-template/Docs/Harness/EVIDENCE.md) requires the three direct files, the manifest, the trace and all three PNGs for each completed browser check. The driver verifies that a replaced frame prevents return and a deleted frame prevents the final check. It repeats both commands after restoring the original. Old three-file receipts support only the separate diagnostic audit. The lab cannot authenticate the host or authorize a game release.
- Keep this legacy browser dependency confined to the experiment. For a real game, prepare a separately approved build-specific runner and clean and failing controls. Protect runner code and expectations from ordinary implementation edits, keep the app and scenarios offline unless an approved endpoint is required, and budget any independent or AI review separately.
