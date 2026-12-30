# Bind a deterministic browser gameplay check

Use [browser_check.py](../../Tools/BH/browser_check.py) inside a game-owned Playwright runner. This optional helper drives a focused keyboard surface, steps the test build, captures PNGs and compares four independent groups at each checkpoint. The game supplies its trusted local build, host bridge, reviewed scenario and image measurements. Only the launcher needs browser packages. Keep test instrumentation out of public builds.

## Choose a behavior

For example, one input should move the ship 32 world units and the following camera 16. A fixed landmark should move left by 16 pixels in this test projection. Record a starting frame to distinguish motion from an incorrect starting position. Put the following list in a protected UTF-8 file such as `Tools/Tests/Play/steps.json`.

~~~json
[
  {
    "id": "start", "actions": [],
    "input": {"events": "", "focused": true},
    "state": {"tick": 0, "x": 0},
    "camera": {"x": 0},
    "pixels": {"ship": 96, "target": 224}
  },
  {
    "id": "move", "actions": [["down", "d"], ["step", 2], ["up", "d"]],
    "input": {"events": "+KeyD -KeyD", "focused": true},
    "state": {"tick": 2, "x": 32},
    "camera": {"x": 16},
    "pixels": {"ship": 112, "target": 208}
  }
]
~~~

Use 2–32 uniquely named checkpoints. IDs start with a lowercase ASCII letter and contain up to 32 lowercase letters, digits or hyphens. Each checkpoint has at most 32 ordered action pairs. Use `down`, `up` or `press` with a lowercase ASCII letter, digit, `Space` or an arrow key such as `ArrowLeft`. Match each held key with one release. Use `step` with 1–256 ticks. A scenario requires keyboard input and at least one tick, with at most 4,096 ticks total. Commands, URLs and scripts have no place in these records.

Each measurement group is a flat object of 1–64 named values. Names start with an ASCII letter followed by letters, digits, underscores or hyphens, up to 64 characters total. Values must be booleans, strings up to 2,048 characters or integers strictly between −2⁵³ and 2⁵³. Convert continuous values to agreed units or quantized observations in the adapter. The helper compares exact values and types. Keep the plan and raw report each within 1 MiB.

## Supply a trusted bridge

1. Follow the [isolation and cancellation guide](RUNNERS.md). Pin a local build or reviewed inventory and validate the bytes actually loaded. Use a clean, offline context, blocked service workers, fixed viewport and device scale. Verify the browser path, digest, package versions and renderer capabilities. Reject page errors or lost WebGL contexts. Wait for assets and a complete starting frame, then focus the canvas.
2. Implement `advance(n)` for the exact number of simulation ticks, waiting for the corresponding render to complete. Implement `read()` returning only the measured `input`, `state` and `camera` dictionaries. Record trusted key events and actual consumed actions. Include the tick. Freeze the game clock between steps. The helper reads before and after each capture and rejects drift.
3. Implement `measure_png(data)` outside the client. Validate the decoded image format and dimensions. Return only measurements derived from those bytes. Check the projected ship, target, impact and HUD independently. Never populate a measurement from the expected answers. Confirm an intentionally frozen frame fails even when state advances.
4. Have the adapter close the context, browser and any other owned processes on every exit. Confirm cleanup and handle the lease if configured. Never report success for a launch failure, interrupted capture or incomplete shutdown.

This excerpt shows the game runner's call sequence. The game implements `owned_page`, a context manager that verifies the build and session, exposes the callbacks and confirms cleanup on exit. Keep the request and plan private to the trusted runner.

~~~python
import sys
from copy import deepcopy
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
import browser_check, common, targets
from game_bridge import owned_page, measure_png

def run():
    base = Path("Tools/Tests/Play")
    build = base / "player.inventory"
    steps = common.read(base / "steps.json")
    browser_check.validate(steps)
    request = targets.challenge(build, "web-play", ["keyboard", "exact-step", "png"])
    with owned_page(deepcopy(request), build) as host:
        raw, frames = browser_check.drive(host.page, steps, request,
                                          advance=host.advance, read=host.read)
    receipt = host.confirm_shutdown(common.digest(raw))
    return browser_check.publish(steps, request, receipt, build, raw, frames, measure_png)
~~~

Return the independently checked challenge fields plus `cleaned: true` and `report_sha256` in the receipt, following the [target protocol](TARGETS.md). A matching echo alone cannot establish execution. Map missing capabilities to exit 2 and invalid evidence or failed cleanup to exit 3 in the entry point. Propagate 0 for success and 1 for a measured failure, preserving all evidence.

## Connect the runner to K13

Use kind `observations`. Require every checkpoint with each of the four suffixes `.input`, `.state`, `.camera` and `.pixels`. The two checkpoints above need all eight labels with minimum 8. Use a protected [evidence declaration](EVIDENCE.md) naming the target and build. List exactly `report.dat`, `measurement.json` and one `frame-ID.png` per checkpoint, for example `frame-start.png` and `frame-move.png`. Keep each PNG within 16 MiB and the PNG set within 48 MiB. The overall evidence limits still apply.

Bind the reviewed runner from the game root. Supply all transitive inputs the runner loads. This example assumes the files already exist under the approved paths. The harness pins the **resolved executable**. On systems where a virtual environment uses symlinks, create a dedicated environment with `python -m venv --copies` and a directory outside the checkout. Install the approved browser dependencies there. Confirm the resolved Python can import Playwright and the image library with user packages disabled. Pass that interpreter’s absolute path in place of the second `python` below. Use a verified absolute Chromium path because the runner has a private home and cache.

~~~powershell
python -B Tools/BH/bh.py bind WebPlay python --timeout 120 --input Tools/BH/browser_check.py --input Tools/BH/targets.py --input Tools/BH/evidence.py --input Tools/BH/common.py --input Tools/Tests/Play/check.py --input Tools/Tests/Play/game_bridge.py --input Tools/Tests/Play/steps.json --input Tools/Tests/Play/lifecycle.json --evidence Tools/Tests/Play/web.evidence.json '--' -B Tools/Tests/Play/check.py
~~~

Inspect `measurement.json` for failed labels and measured pixels. The trace in `report.dat` binds the scenario, request, samples and image hashes. Retain both successful and failed frames. Repeat the approved scenario on the corrected build with a fresh receipt. Verify focus loss, pointer lock, timing, network authority and player feel separately. The distribution's `examples/combat` illustrates the driver with a synthetic scene and separate diagnostic files.
