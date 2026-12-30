# Docking bay preview and browser acceptance

The viewer is scoped to the two-asset [pilot](../PILOT.md). It serves one snapshot on a random IPv4 loopback port. Restart it after changing bundles. The grid, landmark dots, labels and collision overlays exist only in the viewer.

## Windows and Raventhorn

Use Node.js 22 or 24, npm and a WebGL 2 capable browser. The lockfile pins Three.js 0.188.0 and Playwright 1.66.1. From `bh-scene-pipeline`, after building the original fixture pair, run these PowerShell commands. The first setup downloads the packages and Playwright browser. Subsequent runs require no network beyond loopback.

```powershell
python -m bhscene validate out/fixture/bundles/base --pilot base
python -m bhscene validate out/fixture/bundles/edited --pilot edited
Set-Location preview
npm ci
npx playwright install chromium --only-shell
npm test -- ../out/fixture/bundles/base ../out/fixture/bundles/edited
npm start -- ../out/fixture/bundles/base
```

Open the printed loopback URL. Confirm the four blue modules have yellow stripes, with the stripe of module D on the opposite visible face from the other three. Toggle **Collision boxes** to check alignment and **Placement IDs** to inspect silhouettes. The pink dot marks spawn and the aqua dot marks dock. Stop the server with Ctrl+C, then run `npm start -- ../out/fixture/bundles/edited` to inspect the one-metre move. Substitute the corresponding Blender or Unreal bundle directories for each additional run. Keep all logs and captures private.

For a pinned run, set `BH_BASE_PIN` and `BH_EDITED_PIN` to separately approved lowercase SHA-256 hashes of the raw inventory files, then run from this same directory.

```powershell
if (-not $env:BH_BASE_PIN -or -not $env:BH_EDITED_PIN) { throw 'Missing approved pins' }
node verify.mjs ../out/fixture/bundles/base ../out/fixture/bundles/edited $env:BH_BASE_PIN $env:BH_EDITED_PIN
node serve.mjs ../out/fixture/bundles/base $env:BH_BASE_PIN
```

Without pins the browser checks internal consistency only. It recomputes the file-map revision and hashes the actual bytes supplied to JSON parsing and GLTFLoader. Run the offline validator first for full scene, geometry and eligibility checks. The preview accepts only the pilot filenames and local embedded resources.

## What the browser measures

`node verify.mjs BASE EDITED [BASE_PIN EDITED_PIN]` exits nonzero on any failed assertion. It prints JSON with browser version, WebGL renderer when exposed, source adapter, hashes, placements, landmarks, segment results, pixel measurements and elapsed milliseconds from server setup through first readback, excluding browser launch.

- The probe checks the five placed transforms, four shared module instances, local collision boxes, both marker coordinates within 1 mm, the first hit at (−3, 0, −1) and the miss at x = 0.
- The fixed 1280 × 1040 orthographic canvas covers 16 × 13 metres. The test copies the actual first rendered frame into a 2D canvas and reads pixel colours. It computes the reference projection independently from the camera basis and the authored expectations. Spawn must be within one pixel of (992, 130.4) before and (928, 101.6) after. All four stripe centroids must stay within two pixels of their reference locations and stay unchanged across the edit.
- Negative controls mirror the final module in the rendered scene, test the first frame against the edited expectation, supply the old pin, substitute the old inventory and replace a GLB response. The tests leave the bundles intact.

If Playwright cannot download its bundled browser, `BH_CHROMIUM` may point to a compatible installed Chromium executable. For a trusted local fixture on a machine without hardware WebGL, set `BH_SWIFTSHADER=1` in the test process to request software rendering. This opts into Chromium's unsafe SwiftShader flag for that browser process. Use hardware rendering on Raventhorn for a separate GPU check. A missing WebGL 2 context or a failed browser launch leaves the render test unverified.

For a separate Windows GPU trial use a full browser and a visible desktop. From the project root, run the following in a fresh PowerShell window. Use the actual Chromium executable if the installed Edge path differs.

~~~powershell
$env:BH_CHROMIUM = Join-Path ${env:ProgramFiles(x86)} "Microsoft\Edge\Application\msedge.exe"
if (!(Test-Path -LiteralPath $env:BH_CHROMIUM)) { throw "Select a full Chromium browser" }
$env:BH_HEADED = "1"
$env:BH_SWIFTSHADER = "0"
python verify.py --out out/gpu --reader build/bh-reader.exe --browser
if ($LASTEXITCODE) { throw "GPU trial failed" }
$result = Get-Content out/gpu/results.json -Raw | ConvertFrom-Json
$result.browser.base.renderer
$result.browser.edited.renderer
~~~

Record the actual browser version and both renderer strings. Require the intended hardware in both. Keep the desktop session visible during this trial. A browser launch failure is a missing capability until the renderer actually runs.

## API references

- [Three.js GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html), [WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html), [OrthographicCamera](https://threejs.org/docs/pages/OrthographicCamera.html) and [Ray](https://threejs.org/docs/pages/Ray.html)
- [Playwright browser installation](https://playwright.dev/docs/browsers)
