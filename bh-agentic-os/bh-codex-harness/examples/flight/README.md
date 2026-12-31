# Three.js flight controls · 1.6.1.3

Run this optional synthetic pilot to check browser input, orientation and visible roll separately. The client runs in a same-origin frame on an offline page in Chromium. The pilot opens a clean browser context for each case. It uses Playwright keyboard and mouse operations, the browser's focus and pointer-lock APIs, Three.js r160 and software WebGL.

## Run the pilot

Start in the harness distribution. Use the [browser pilot setup](../playtest/README.md) for Python 3.12+, an isolated environment with Playwright 1.62.0 and Pillow 13.0.0, and a reviewed full Chromium executable. Reuse the interpreter and browser paths from that setup. The full studio clone includes the approved Three.js file and license. A standalone copy requires `--three FULL_PATH` to the same pinned asset. The pilot checks the approved LF bytes before launching the client.

~~~powershell
$out = Join-Path $env:TEMP ('bh-flight-' + [guid]::NewGuid().ToString('N'))
& $py -B examples/flight/run.py --browser $browser --out $out
if ($LASTEXITCODE -ne 0) { throw 'Keep the private run and inspect the failure.' }
(Get-Content (Join-Path $out 'summary.json') -Raw | ConvertFrom-Json).cases
~~~

Use a fresh output directory outside the repository. Setup downloads are separate. The pilot runs offline and calls no models. A failed browser launch, denied pointer lock, incomplete interaction or unexpected assertion prevents success. Use a supported host to repeat the entire pilot if a required capability is unavailable.

## Read the evidence

1. With the flight canvas focused, hold W and click an outside control in the parent page. Release W outside the client. Confirm the client window lost focus and cleared thrust on blur even though it never saw the key release.
2. Click the canvas to acquire pointer lock. Q rolls a quarter turn about +Z. E reverses that turn. X asks the client to release the pointer. Click to reacquire and press X again. Inspect trusted event order and check that the final lock was released.
3. Compare the quaternion and all three direction vectors before, during and after roll. The forward vector stays unchanged. The bright pink marker must move from the top to the left and back. The pilot checks its center and area in three 256 × 256 PNG screenshots.
4. Compare the failed assertions for each case against the following table. A pass requires all of the listed failures, no others and successful cleanup. The clean repeat uses a fresh context.

| Case | Expected failed assertions |
| --- | --- |
| clean | None |
| stuck | `blur-release` |
| reversed | `roll-state`, `roll-frame` |
| frozen | `roll-frame` |
| repeat | None |

Keep the output private. Each case has a `trace.json` with state, events and frame hashes alongside `start.png`, `roll.png` and `end.png`. After browser closure the pilot rechecks each trace, session and PNG. The final `summary.json` records the session, capabilities, executable and client digests, renderer, package versions, trace digests and failed assertions by case.

## Scope

The pilot measures real frame focus transitions and pointer lock in a test client. It uses instrumented state and automated browser events. It does not exercise OS application switching, a physical keyboard or mouse, the browser's Escape shortcut, real flight physics, GPU performance or a production build. Verify each independently on a named game build and target. These diagnostic files cannot grant game acceptance.
