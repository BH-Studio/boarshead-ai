# Vesper flight deck · UI pilot

Open [index.html](index.html) locally to try the exercise. The [interface](flight.css) uses HTML controls over an original, deterministic [canvas scene](flight.js). The exercise is synthetic. No account, model, game server or studio project is required.

## Try it yourself

1. Press **A** or **D** to bank, **Space** to fire and **H** to take a hit. The hull value and segmented bar should fall together. The buttons also work with a pointer.
2. Press **Esc** or click **Menu**. Navigate with **Tab**, **Shift+Tab**, **Up** and **Down**. Choose **Settings**. Toggle **High contrast** with Space. Confirm that the pulse count stays fixed.
3. Move to **HUD scale**, press **Right**, then return twice with **Esc**. Focus should be on **Fire**. At 0% hull or zero ammunition, choose **Restart exercise** from the menu.
4. Reload and inspect settings again. Browsers may restrict storage on file URLs. The automated test uses a consistent, isolated origin for this check.
5. For a hardware trial, connect a standard-mapped controller, press a button to activate it and try its menu button, D-pad, confirm and back. Check focus visibility and contrast against both bright and dark scenery. Inspect larger text, localization and the accessibility tree on actual target devices.

## Run the automated pilot

From the harness directory, use the private JSON path printed by the [Windows tools installer](../../workstation/README.md). The pinned versions are Playwright 1.62.0, Pillow 13.0.0 and axe-core 4.14.1. Use the same reviewed Chromium binary as the [browser exercise](../playtest/README.md).

~~~powershell
$reportPath = Read-Host 'Full path of the completed workstation report'
$tools = (Get-Content -Raw -LiteralPath $reportPath | ConvertFrom-Json).Tools
$out = Join-Path $env:TEMP ('bh-ui-' + [guid]::NewGuid().ToString('N'))
& $tools.BrowserPython -B examples/ui/run.py --browser $tools.Chromium --axe $tools.Axe --out $out
if ($LASTEXITCODE) { throw 'Review the UI pilot results before proceeding.' }
Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json')
~~~

On any supported browser host, use an isolated Python with the same packages and absolute paths for the browser, output folder and local axe.min.js. Omitting `--axe` runs the interaction checks and records `axe_checked=false`. A run without the scanner gives no accessibility audit result. The pilot rejects a mismatched scanner digest before launch.

## What the runner measures

The [runner](run.py) fulfills requests for exactly three synthetic assets in memory, intercepting requests for `https://pilot.invalid/` in an offline context. Each case has isolated storage. The [UI helper](../../project-template/Tools/BH/ui_check.py) drives clicks, hover, key presses, page reload and controller intents. The controller shim calls the same action handler as hardware polling. The hardware mapping, physical device and operating system remain separate checks.

Each case has nine checkpoints and 28 observations. A clean run, an independent repeat, portrait and ultrawide cover 960 × 540, 390 × 844 and 1260 × 540 CSS pixels. The optional scanner adds three observations to each of those four cases, for the initial HUD, flight menu and adjusted settings. Inspect unresolved axe rules in `audits` even when no violations were reported.

| Deliberate defect | Required failed observations |
| --- | --- |
| Text remains at 100% while actual hull drops to 90 | `impact.text` |
| Restart button overlaps Settings | `menu.spacing` |
| Restart button loses its accessible name | `menu.restart`, `menu.spacing` because the second target cannot be resolved |
| Focus returns to Menu instead of Fire | `resume.focus` |
| Pressing Space in the dialog fires a pulse | `preferences.shots` |
| Preferences disappear on reload | `reload.contrast`, `reload.scale` |

The pilot requires this exact failure matrix and zero failures on all four clean cases. After Chromium closes, it checks 90 PNGs against the trace digests and viewport sizes, verifies trace membership and recomputes verdicts. Exit 0 indicates the expected matrix, 1 a measured mismatch, 2 a missing prerequisite or invalid CLI argument and 3 an execution or evidence error. Keep the fresh output outside the checkout.

These captures support human review. Geometry checks cover named controls only. Canvas pixels, player comprehension, touch ergonomics and hardware latency require separate evidence. The [combat exercise](../combat/README.md) measures the rendered bar independently. For a real milestone, bind a reviewed, game-owned runner to the approved build and preserve the matching evidence.
