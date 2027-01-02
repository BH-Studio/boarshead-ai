# Verify a Windows client

Use `native` for a packaged Windows player and `web` for its browser counterpart. Select mode `windows-client` in the [target challenge](TARGETS.md). No native client is implied by a headless server, a working C++ compiler or a platform declaration. A missing GPU or required physical controller blocks the corresponding claim.

## Assign a check

Protect the game adapter, expectations, inventory, declaration and lifecycle under a game-owned test directory outside the units that implement the behavior. Bind separate observations checks for native, web and any paired comparison. Keep the game launcher and rendering code with the game. The examples in the distribution exercise the harness separately. No installed helper operates the system desktop.

1. Use independent CMake targets. Configure and build the selected preset with its real compiler, run CTest with `--no-tests=error`, then install to an empty staging folder. Compile versioned HLSL to DXIL as build outputs. Include runtime libraries, local shaders, font and scene content, matching licenses and notices. Verify supported GLB features, internal buffers, identifiers, bounds, winding and index ranges before allocation. Exercise a bad inventory and an unsupported file.
2. Create a candidate with `native_client.inventory(root, "Pilot.exe", ["SDL3.dll","scene.vs.dxil","content/scene.json"])`. List the actual required set. Review the entire map of relative paths and SHA-256 digests independently. Store the approved JSON **outside** the package. Before and after launch call `verify_package(root, reviewed_bytes, entry, required)`. The returned path identifies the executable. Also check the modules and resources actually loaded by the process. A DLL resolved elsewhere or a new build requires review. Restore the complete known-good set when testing rollback.
3. Follow [runner isolation](RUNNERS.md) and [capture declarations](EVIDENCE.md). The bridge opens its own player, authenticates the session, compares the loaded build and records input, committed state and visible output separately. The adapter owns startup and cancellation markers, the host's measured receipt and cleanup. Run against a disposable profile. Reject stale paths, incomplete sessions and surviving processes.
4. Start with external access denied and credentials removed. Collect independent per-process telemetry through restart and teardown, including blocked requests. An empty endpoint list alone cannot prove offline behavior. Pass the fresh session to `offline(monitor, session)` with the monitor fields below. Treat unavailable telemetry as missing proof.

~~~json
{"session":"0123456789abcdef0123456789abcdef","blocked":true,"credentials_removed":true,"complete":true,"covered":["start","restart","exit"],"attempts":0}
~~~

## Drive and measure

The [native helper](../../Tools/BH/native_client.py) supplies a small data vocabulary. The approved adapter maps its commands to test-only actions inside the owned player. For example, after a focus interruption the following checkpoint tests a shared Resume and Brake button. The host still owns sampling and the keyboard, SDL and gamepad event paths. The input sample in this example represents a normalized action.

~~~json
[{"id":"resume","actions":[["focus",false],["focus",true],["step",9],["down","south"]],
  "input":{"action":"resume"},"state":{"brake":false,"paused":true},
  "ui":{"focus":"release"},"pixels":{"warning":true}}]
~~~

- Supply 1–32 checkpoints. Only the ordered action list is sent to the trusted callback. Each accepts 1–128 pairs. Use `step` for 1–256 fixed input intervals, `mouse-x/y` or `pad-x/y` for signed normalized samples, `trigger-l/r` for 0–1, and Boolean `focus`, `capture`, `pad`, `minimize` or `gpu-available` for controlled transitions. Use `down` and `up` for forward, back, left, right, brake, south, menu, resume, confirm, cancel or tab.
- `drive(actions)` returns a dictionary with exactly `input`, `state` and `ui` measurements plus a separate RGB P6 frame in bytes. Measure state and rendered text separately. `read_frame(image)` returns independent pixel measurements. Use `marker(image, width, height, rgb, bounds)` for flat-color fixtures. It returns a count and the mean pixel-center coordinates or two null coordinates if absent. For a real scene use an approved image comparison, region or glyph measurement. Do not require pixel equality across renderers.
- Compare actual events and input ownership through blur, minimized windows, capture, held pad removal, deliberate replacement and remapping. Verify no repeated motion or stale edge. Check eight neutral intervals blocked, nine unlocking Resume only at 60 Hz, then release and a new press. Preserve momentum and freeze offline simulation time independently of the input clock. A simulated focus event cannot demonstrate real Alt+Tab.
- On the real host check drawable dimensions, DPI, 15-second display revert, absent drawable, device loss, one bounded rebuild and diagnostic failure. Resize and restore the same camera and HUD. Check 720p, 1080p and 2560×1080 at 100% and 150% text. Verify changed and restored settings, contrast, reduced motion and long labels. Retain a clean case, a stale label and a frozen image.

## Publish

Use a protected declaration naming `report.dat`, `measurement.json` and each checkpoint ID plus `.ppm`. Cap evidence according to the [existing limits](EVIDENCE.md). The host must supply its own verified report bytes and a receipt bound to that report after shutdown. The host report is a UTF-8 JSON array of checkpoints. Each contains id, input, state, ui, pixels and frame_sha256. Check it against the observed trace. The publisher also verifies the name and digest of every image before writing any. This example shows the adapter boundary. The game provides the three host functions and two approved input files.

~~~python
from copy import deepcopy
from common import digest, parse, require
import targets, native_client

request = targets.challenge(build, "windows-client", ["readback", "controls"])
require(request["target"] == "native", "wrong target")
with open_owned_player(deepcopy(request)) as host:
    result, trace, images = native_client.exercise(steps, host.drive, read_frame)
raw, receipt = host.verified_report_after_shutdown()
require(digest(parse(raw.decode())) == digest(trace), "different live trace")
code = native_client.publish(build, request, receipt, raw, result, images)
~~~

Return 0 for complete passing observations, 1 for measured failures, 2 for unavailable capabilities and 3 for a malformed report or broken runner. Keep the raw evidence private. `launch_probe` is a standalone Windows job launcher for a test-only executable with the fixed lab protocol. It does not implement a game's interactive bridge.

Use [analog replay](PARITY.md) and [load comparison](WINDOWS-METRICS.md) separately. For timing call `timings(events, source="synchronized-video", limit_us=100000)` with ordered records containing zero-based `index`, matching `source`, `start_us` and `end_us` in one time base. Use `event-to-submit` for software timing only. Preserve the calibration and external video for a physical input-to-visible claim. Compare the visible marker and committed state on the same clock. Keep player judgments and actual hardware runs separate from simulated checks.
