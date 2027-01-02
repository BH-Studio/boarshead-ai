# Target validation · 1.6.1.6

Use [targets.py](../../Tools/BH/targets.py) only in a reviewed local runner. All helpers are optional. The producer selects an immutable build, target, mode, exact expected results and required capabilities before approving the plan. A test report cannot supply its own pass criteria. Keep K13 checks at version 1.0.0 with kind `observations`. Use a separate check for each editor, packaged player, browser and server.

## Read target declarations

Keep three questions separate before selecting a check.

| Question | Evidence |
| --- | --- |
| What can this repository host? | The project target list. A portable repository can declare both `native` and `web`. Use the installer repair workflow to change the entire list. |
| What can this module run on? | Its reviewed API, registry entry and transitive dependencies. Native-only authoritative hosts and engine adapters can coexist with portable libraries and browser adapters. |
| What actually ran? | A reviewed result for an exact build, environment and target. Confirm the required compiler, runtime, browser and bindings independently. |

For WebAssembly in a Three.js application use the browser target `web`. Keep browser bindings outside portable C++. A native headless server can be verified separately. A configuration or tool inventory alone cannot establish parity.

## Bind a converter

1. Protect the launcher, expectation file, adapter, dependencies and build in the game. Track them in Git. Keep test-only commands out of public builds. Pin a reviewed build inventory if the player has multiple files. Check what the engine actually opens against that inventory.
2. Supply an [evidence declaration](EVIDENCE.md) with the game's approved target, build path and exactly `["report.dat","measurement.json"]` for this helper. Track a separate [lifecycle](RUNNERS.md) for interactive clients. Use a clean, disposable host and a fresh report directory per invocation.
3. The producer's game-specific bridge takes a challenge, identifies its loaded build and supported features, executes the cases and echoes the verified session fields with a digest of the exact raw report. It releases inputs, restores settings, closes owned clients and confirms cleanup before returning. Reject stale report paths and failed launches. Never synthesize an acknowledgement from an old report.
4. Missing host or required capability exits 2. A malformed response, skipped case, failed cleanup or conversion error must exit 3. A measured test failure returns 1 with evidence. Only 0 and every required observation can pass. Keep raw reports private.

Example of the core of a game-owned bridge. The project provides `run_owned_player` and handles the lifecycle markers and cancellation. Pin the exact imported bridge files before using them.

~~~python
import sys
from copy import deepcopy
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
import targets

def verify_player(run_owned_player):
    build = Path("Tools/Tests/Play/player.inventory")
    request = targets.challenge(build, "unity-player", ["nunit3"])
    # Send a copy. Keep the original challenge separate from the response.
    raw, receipt = run_owned_player(deepcopy(request))
    outcome = targets.engine("unity", raw, ["Flight.Brake", "Flight.Roll"])
    return targets.publish(request, receipt, build, raw, outcome)
~~~

The request is a version 1 dictionary with `session`, `run`, `check`, `target`, `build` (SHA-256), `mode` and sorted `capabilities`. Send it by value. Require those exact fields plus `cleaned: true` and `report_sha256` in the returned receipt. The adapter must authenticate the execution environment independently. An echo alone cannot prove execution. The measurement file records the receipt, metrics and case outcomes. The coordinator rechecks the build, names, manifest and bytes during verification and later review.

After adding an executable script around the function above, a binding could look like this from the game root. Declare other dependencies as additional inputs. For each K13 check require all named passing cases.

~~~powershell
python -B Tools/BH/bh.py bind PlayerCheck python --input Tools/Tests/Play/adapter.py --input Tools/Tests/Play/lifecycle.json --evidence Tools/Tests/Play/player.evidence.json --timeout 120 -- -B Tools/Tests/Play/adapter.py
~~~

## Supported report subsets

- **Unity** — Pass UTF-8 NUnit 3 XML bytes to `engine("unity", raw, expected)`. Use a test-run with total, passed, failed, skipped, inconclusive and result. Each test-case needs its exact fullname, Passed or Failed, and one failure element for a failing assertion. A DTD, skipped, inconclusive, duplicate, unexpected, missing or inconsistent case stops conversion. Run Play Mode and built players separately.
- **Unreal** — Pass UTF-8 Automation JSON to `engine("unreal", raw, expected)`. Use tests with fullTestPath, state (Success or Fail), warnings and errors. Include succeeded, succeededWithWarnings, failed, inProcess and notRun totals. This strict subset rejects warnings. Review a version-specific conversion before admitting different exports.
- **Play In Editor** — `pie(data, quality)` checks forward, right, up, yaw, pitch and roll with signs −1 and +1. For each sample record axis, sign, signed delta, start_us, end_us, epoch_before, epoch_after and warped. Record click_source as pointer, hud_activated and active_quality. Use measured simulation time. Start over after a warp or respawn. Collect packaged or multi-process evidence separately.
- **Authority** — `authority(trace, roster, match, command, damage)` checks one shot against a target starting at 100 health. Supply the ordered peer map with shooter first and target second. Values identify simulated, rendered or headless peers. Require two to twenty distinct identities and sessions, one authoritative damage event, a remote observation, a fresh shooter session, a duplicate retry and convergence of every snapshot. Mark the source of damage and duplicate rejection as server, the other events as client. Preserve evidence of the server origin separately. A relay or client log cannot establish authority.
- **Performance** — `performance(report, profile, limits)` compares the actual profile to the pinned one. Bind build digest, hardware, renderer, quality, seed, workload, warmup, samples, mode (load, impairment or clean) and source (fixture, cpu or gpu). Log ordered zero-based samples with index, frame_us, tick_us, latency_us, memory_kib and divergence. Supply sorted impaired_indices relative to the measured window and hardware_accelerated for GPU claims. Verify actual hardware independently. Require frame_us_p95, tick_us_p95, latency_us_p95, memory_peak_kib and peak_divergence limits. Impairment also requires recovery_ticks. The helper reports nearest-rank p50, p95 and p99 after warm-up. Recovery is counted from the last impaired tick until all remaining samples have converged. Repeat the clean workload before accepting a recovery claim.

These are strict, narrow contracts. Use the distribution's examples/targets/run.py as a field reference. Keep fixtures, model-based evaluations, long soaks, performance sweeps and live multiplayer runs separate from normal chats.

## Packaged Windows client

Use mode `windows-client` under `native` with [packaged player checks](WINDOWS.md), [analog comparison](PARITY.md) and [load profiles](WINDOWS-METRICS.md). A console, desktop player and physical device need distinct observations. Keep separate browser evidence for shared behavior.
