# Three.js combat and HUD exercise

Try the installed [browser driver](../../project-template/Docs/Harness/BROWSER.md) in a disposable, offline Three.js r160 scene. The [runner](run.py) uses real Playwright key events and independently measures screenshots. The [client](client.js) exposes deterministic ticks for the fixture. No game, account, model call or server is needed.

## Run

Follow the [browser setup](../playtest/README.md) for an isolated interpreter with Playwright 1.62.0, Pillow 13.0.0 and a reviewed full Chromium executable. Reuse the paths below. Start in the harness distribution. The full repository supplies the approved Three.js file. A standalone copy can use `--three FULL_PATH` for the identical pinned bytes.

~~~powershell
$out = Join-Path $env:TEMP ('bh-combat-' + [guid]::NewGuid().ToString('N'))
& $py -B examples/combat/run.py --browser $browser --out $out
if ($LASTEXITCODE) { throw 'Inspect the private combat evidence' }
Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json')
~~~

Use a fresh private folder outside the repository. The Windows validator with a browser also runs the [original scene](../playtest/README.md) and [flight exercise](../flight/README.md). The latter covers focus loss, thrust release, pointer lock, reacquisition and roll.

## Read a clean run

| Checkpoint | Stimulus | Evidence |
| --- | --- | --- |
| start | Focus the canvas | Both hull bar and hull value start at 100. Two rounds are available. |
| move | Hold D for two ticks and release | Ship x advances 32, camera x advances 16. The pink marker moves from pixel 96 to 112, the stationary blue target from 224 to 208. |
| fire | Press Space and advance once | One round remains. The projectile is active. The tracer is yellow. |
| hidden | Press V | The tracer disappears while the shot stays active at the same tick. |
| impact | Advance once | Hull falls to 90. Exactly one hit turns the target orange. The green bar is 90 pixels wide. |
| detach | Press H | The bar disappears. Damage remains committed. |
| attach | Press H again | The first restored bar shows 90 without waiting for a new hit. |
| idle | Advance once | There is still exactly one hit. |
| restart | Press R | Restore tick, camera, ship, ammunition, hull and HUD. Keep input history in the test trace. |

Each case starts in a fresh context. Its nine frames supply 36 checks covering input, state, camera and pixels. The runner closes the browser before re-reading the case traces and 63 PNG files. Check `summary.json`, each case's `trace.json` and the matching `frame-ID.png` files together.

| Case | Required failed labels |
| --- | --- |
| clean, repeat | None |
| frozen | Only pixels from move through idle. State advances. |
| camera | Camera and pixels from move through idle. |
| lost | State and pixels from impact through idle. Hiding the visual incorrectly cancels the hit. |
| stale | Only attach.pixels and idle.pixels. |
| restart | Only restart.state. The old ammunition count survives. |

Exit 0 requires the exact matrix. A mismatch exits 1, a missing dependency or invalid CLI selection exits 2, and an invalid run exits 3. Keep output private. Hashes detect changes against the runner's retained digests. An independent game check requires a trusted adapter, pinned build and approved K13 plan.

This synthetic JavaScript scene uses a scheduled hit, orthographic projection and software rendering. It tests neither C++ integration nor collision geometry, live networking, physical input or hardware performance. Compare the separate [C++ fleet controls](../fleet/README.md) and [native/Wasm replay](../gameplay/README.md).
