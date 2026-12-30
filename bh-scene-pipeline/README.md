# BH Scene Pipeline

**v0.1.0 docking bay pilot · December 30, 2026 · Unreal Editor validation open**

Build a bay in Unreal Editor, prepare individual models in Blender and use the exported data in an engine-independent C++ simulation and a Three.js client. This folder is self-contained. The exporter and checks need no BH Codex Harness installation, MCP connection, model, persistent service or game server.

**Verified on Linux** — 37 automated tests passed. The original fixture and a real Blender 4.3.2 module with synthetic placements passed both the headless and browser checks. The two consumers agreed on the one-metre spawn edit, box hit and miss. All four rendered stripes stayed fixed. **Still open** — Unreal Editor 5.6, the route from Blender through Unreal, Windows and the Raventhorn GPU. See [measured results](docs/RESULTS.md) and the [roadmap](ROADMAP.md). This is a pilot build.

## Start here

Run commands from `bh-scene-pipeline`. Give every run a new output directory. The fastest check uses only Python 3.10+ and the standard library, with no downloads.

~~~shell
python -m bhscene --version
python verify.py --out out/offline
python -m bhscene inspect out/offline/bundles/base --pilot base --public
~~~

The first run creates base, repeat and edited sources, packages them, checks the exact file inventory and compares the revisions. It also pairs the old inventory with the edited scene and requires rejection. Open `out/offline/results.json` to see what ran. Unrequested consumers show `not run`. The original [pilot](PILOT.md) and [implementation brief](START-NEW-CHAT.md) define acceptance.

| Task | Entry point |
| --- | --- |
| Build the level, export the selected actors or run the real editor smoke test | [BH Scene Exporter for Unreal](docs/UNREAL.md) |
| Generate, validate or repair the individual module with Blender | [Blender background export](docs/BLENDER.md) |
| Inspect a bundle or write a new consumer | [File format, transforms, IDs and packaging rules](docs/FORMAT.md) |
| Render and measure the scene | [Three.js preview and browser tests](preview/README.md) |
| Reproduce the pilot on Windows or Linux | [Build and verify below](#build-and-verify) |
| Connect an approved game build to existing verification | [Game-owned verification](docs/INTEGRATION.md) |

## Build and verify

The C++17 reader uses [nlohmann/json 3.12.0](https://json.nlohmann.me/integration/) under the MIT license. The preparation script downloads the single header once and verifies the pinned SHA-256. To prepare offline, pass the path of that same header as an argument to `cpp/prepare.py`. The browser uses local Three.js 0.188.0 and Playwright 1.66.1 with Node.js 22+ and npm. The initial install needs network access or a prepared cache. Verification runs offline with loopback for the browser. The compiled reader runs independently and never loads GLBs.

### Raventhorn

Use **Developer PowerShell for Visual Studio** with the Desktop development with C++ workload, Windows SDK, Python, Node.js and npm. Use the Blender path for the build under test. A missing Blender executable or unbuilt reader skips those unit tests. Confirm the totals and skips before recording a pass.

~~~powershell
python --version
node --version
python cpp/prepare.py
if ($LASTEXITCODE) { throw "Header preparation failed" }
cl.exe /nologo /EHsc /std:c++17 /utf-8 /W4 /Ibuild\include cpp\reader.cpp /Fobuild\reader.obj /Febuild\bh-reader.exe
if ($LASTEXITCODE) { throw "Reader compilation failed" }
Push-Location preview
try {
    npm ci
    if ($LASTEXITCODE) { throw "npm install failed" }
    npx playwright install chromium --only-shell
    if ($LASTEXITCODE) { throw "Chromium install failed" }
} finally { Pop-Location }
$env:BLENDER_BIN = Join-Path $env:ProgramFiles "Blender Foundation\Blender 4.3\blender.exe"
if (!(Test-Path -LiteralPath $env:BLENDER_BIN)) { throw "Set BLENDER_BIN to the installed Blender executable" }
python -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw "Automated checks failed" }
python verify.py --out out/fixture --reader build/bh-reader.exe --browser
if ($LASTEXITCODE) { throw "Fixture verification failed" }
Get-Content out/fixture/results.json -Raw
~~~

For the hardware check, inspect `browser.base.renderer` and `browser.edited.renderer` in the result. A software renderer or withheld device name leaves GPU verification open. See the [browser guide](preview/README.md) for using installed Chromium. Check for skipped symlink tests on Windows when the account cannot create a link.

Generate the individual asset with the [Blender smoke test](docs/BLENDER.md), keeping its `$asset` variable in this shell. Then run the following.

~~~powershell
python verify.py --module $asset --out out/blender --reader build/bh-reader.exe --browser
if ($LASTEXITCODE) { throw "Blender module verification failed" }
~~~

Finally follow the [Unreal steps](docs/UNREAL.md) twice, first for the direct route and then with the Blender module. Each editor trial saves and reopens the level, captures two identical exports and a single marker edit, restores the marker and checks the captured data with both consumers. Keep the editor reports for each trial separate from the synthetic runs.

### Linux

Use Python 3.10+, a C++17 compiler, Node.js 22+ and a Chromium-capable host. Install Blender to include the real background tests.

~~~bash
set -e
python3 cpp/prepare.py
g++ -std=c++17 -Wall -Wextra -Wpedantic -Werror -I build/include cpp/reader.cpp -o build/bh-reader
(cd preview && npm ci && npx playwright install chromium --only-shell)
python3 -m unittest discover -s tests -v
python3 verify.py --out out/fixture --reader build/bh-reader --browser
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python adapters/blender/export_module.py -- --synthetic --out out/asset --save-source out/sample.blend
python3 verify.py --out out/blender --module out/asset --reader build/bh-reader --browser
~~~

### Inspect individual stages

~~~shell
python -m bhscene fixture out/authoring
python -m bhscene pack out/authoring out/candidate --pilot base --public
python -m bhscene validate out/candidate --pilot base --public
python -m bhscene inspect out/candidate
python -m bhscene compare out/fixture/bundles/base out/fixture/bundles/repeat out/fixture/bundles/edited --public
node preview/serve.mjs out/candidate
~~~

Open the printed local URL and stop the viewer with Ctrl+C. Use `--edited` on `fixture` and `--pilot edited` on `pack` for the changed spawn. Supply `--pin` to `validate` or `inspect` with the independently approved lowercase inventory SHA-256. To run a single headless probe on Windows after validation, use `build\bh-reader.exe out/candidate/scene.json base`. On Linux use `build/bh-reader out/candidate/scene.json base`. The optional final argument selects independent expected values. Omitting it prints observations only.

The CLI writes successful JSON to stdout. On a data failure it returns 1 and writes the first error as JSON to stderr. The pilot runner writes a private `results.json` and returns 0 for the requested checks, 1 on failure or 2 for a detected missing consumer dependency. Invalid command syntax also returns 2. Inspect the failed stage and error before interpreting a result. A failed candidate never replaces a previous bundle.

## Ownership and boundaries

Unreal owns the editable world and repeated placements. The direct route needs no Blender round trip. Blender owns model preparation, UVs, normals, pivot and the local box. The standalone pipeline owns the portable scene, validation, packaging and diagnostics. Games own approved content, budgets, rules, behavior and verification. The [BH Codex Harness](../bh-agentic-os/bh-codex-harness/) can check a game that consumes a pinned inventory.

Keep generated bundles, verification results and source projects separate. Fix the authoring data or exporter and regenerate. Only original synthetic fixtures belong in this public project. Keep licensed assets, studio projects, credentials, machine-specific paths, game code, captures and private reports outside the repository. Use `--public` for distribution eligibility and review the declared provenance independently. An export never publishes anything by itself.
