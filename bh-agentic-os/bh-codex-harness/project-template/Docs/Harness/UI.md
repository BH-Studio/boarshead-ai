# Test an approved game interface

Start with the [screen brief](UI-SPEC.md). In the game repository an approved adapter owns the browser session and the producer owns its binding. [ui_check.py](../../Tools/BH/ui_check.py) drives a stable Playwright page, measures the results, checks the evidence again and publishes named observations. It starts no services or model sessions.

## Choose independent assertions

For example, take a hit, verify the committed hull and displayed percentage, open the flight menu, inspect focus, check the layout and audit the dialog. The input must actually cause the transition. Add an initial checkpoint for the starting state. These data belong in a protected game-owned scenario.

~~~json
[
  {"id":"start","actions":[],"checks":{"full":["state","hull",100]}},
  {"id":"impact","actions":[["press","h"]],"checks":{
    "value":["state","hull",90],"text":["text","status","Hull","90%"]}},
  {"id":"menu","actions":[["press","Escape"]],"checks":{
    "first":["focus","button","Resume flight",true],
    "bounds":["inside","dialog","Flight menu",true],
    "spacing":["separate","button","Settings","button","Restart exercise",true],
    "audit":["axe",0]}}
]
~~~

- Give each checkpoint a unique ID and each check a unique key in that checkpoint. Use 1–32 lowercase ASCII letters, digits and hyphens, beginning with a letter. Use 1–32 checkpoints, 0–32 actions and 1–32 checks each. Limit the plan and trace to 1 MiB each.
- For a single control use `[operation, role, accessible name]`. Names are exact. Actions include `click`, `hover` and `tap`. For `fill` or `select` append the new string. For `drag` append the target role and name. A tap requires a touch-enabled browser context. `["reload"]` tests the actual page lifecycle.
- `press` takes a supported single key such as `Tab`, `Shift+Tab`, `Enter`, `Escape`, `Space` or `ArrowDown`. `pad` accepts up, down, left, right, confirm, back and menu through the trusted host callback. This exercises normalized actions. Record physical device tests separately.
- Append an expected boolean to `visible`, `focus`, `checked`, `enabled` or `inside`. Use `separate` with two targets and a boolean. For `text` or `value` append an exact string. For `state` specify a named field and a typed value supplied by an independent host callback. A missing target may satisfy an explicit absence check. Include a positive sighting for an element expected to disappear.
- `["axe",0]` requires zero reported violation rules. Use the reviewed local axe-core 4.14.1 script. Record incomplete rules from `metrics.audits` for manual investigation. Absence of a scan is no evidence of accessibility.

## Connect to the host

Adapt this call sequence to a game-owned trusted runner. The functions that load the pinned build, block external requests, establish an offline page, wait for stable frames, supply observed state and confirm process cleanup must be implemented by the host. Enforce a fixed approved viewport and scale factor 1, validate observed dimensions, reject unexpected pages and mark unexecuted inputs as errors. Do not provide scenario expectations to the client.

~~~python
from pathlib import Path
import common, targets, ui_check

def run(host, build, scenario, axe_file):
    steps = common.read(scenario)
    needs = ui_check.validate(steps)
    request = targets.challenge(build, "web-ui", sorted(needs))
    script = Path(axe_file).read_bytes() if "axe" in needs else None
    with host.open_verified(build, request) as session:
        raw, images = ui_check.drive(
            session.page, steps, request, read=session.read,
            pad=session.pad, axe=script,
            axe_sha256=ui_check.AXE_SHA256 if script else None)
    receipt = host.confirm_shutdown(common.digest(raw))
    return ui_check.publish(steps, request, receipt, build, raw, images)
~~~

Follow [target isolation](TARGETS.md) and [runner requirements](RUNNERS.md). The host independently verifies identity and returns the issued fields with `cleaned: true` and the SHA-256 of the exact trace after cleanup. The launcher must report missing capabilities as unavailable and invalid evidence or failed cleanup as errors. Never turn an exception into a passing sample.

## Bind and review

Use K13 kind `observations`. For the example, require minimum 7 and all seven labels `start.full`, `impact.value`, `impact.text`, `menu.first`, `menu.bounds`, `menu.spacing` and `menu.audit`. Use separate bindings for each approved layout. Pin the adapter, driver, helpers, test assets, scenario, scan script and environment inputs using the [binding procedure](BROWSER.md#connect-the-runner-to-k13) and a protected [evidence declaration](EVIDENCE.md). Declare `report.dat`, `measurement.json` and `frame-ID.png` for every checkpoint. Keep each PNG under 16 MiB and the set within 48 MiB. Keep private captures away from the game release.

The driver verifies trace identity, recorded observations and PNG integrity. Geometry checks compare rectangles. Covering another control with an unrelated layer, clipping by a parent, illegible colors and an incorrect graphical fill can escape those checks. Inspect representative captures and use [independent pixel measurements](BROWSER.md) for required rendering claims. Record supported hardware, real player judgments and any remaining limitations separately.
