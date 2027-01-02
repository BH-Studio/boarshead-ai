# Analog client parity

Use [client_parity.py](../../Tools/BH/client_parity.py) in a protected game adapter to ask whether one sequence of pilot commands produces the same motion on a packaged Windows client and a locally provisioned web client. Compare both with independently predicted states. A common implementation defect can give both clients the same wrong answer.

Keep [version 1](GAMEPLAY.md) for discrete rules and transition counts. Version 2 adds six simultaneous axes, held buttons, press and release edges, ownership, pose tolerances and deterministic presentation schedules. Neither helper launches a game. Actual device input, visible frames, wall-clock performance and physical latency require their own checks.

## Prepare one reviewed scenario

This small example models a translation impulse followed by a stop. The axes and response are fixture values. Select expected states from a specification or independent calculation before running either client.

~~~json
{
  "version": 2,
  "seed": 42,
  "fields": ["braking", "owner"],
  "cases": [{
    "id": "drift",
    "inputs": [
      [0, "keyboard", 1, [1,0.5,0,1,-1,0.25], [], [], []],
      [1, "keyboard", 1, [0,0,0,0,0,0], ["brake"], ["brake"], []],
      [2, "pad", 2, [0,0,0,0,0,0], [], ["menu"], ["brake","menu"]]
    ],
    "expected": [
      [0, [0,0,0],   [0,0,0],   [0,0,0,1], [false,"keyboard"]],
      [1, [1,0.5,0], [60,30,0], [0,0,0,1], [false,"keyboard"]],
      [2, [1,0.5,0], [0,0,0],   [0,0,0,1], [true,"keyboard"]],
      [3, [1,0.5,0], [0,0,0],   [0,0,0,1], [false,"pad"]]
    ]
  }]
}
~~~

- Each input is `[tick, owner, epoch, axes, holds, pressed, released]`. Include every tick from zero. Use a logical owner that can be compared across hosts. Increase the nonnegative epoch on transfer. It may also advance for the same owner after an interruption. Use six values from −1 to +1 in one agreed order such as strafe, rise, forward, pitch, yaw and roll. Pin the order and signs in the adapter. Sort each action list without duplicates. A short tap can appear in both edge lists with no hold.
- Each state is `[step, position, velocity, orientation, status]`. Include the starting state at step zero, then one state per consumed input. Use three-vectors in metres and metres per second and unit XYZW quaternions within 0.00001 of unit length. The ordered status array corresponds to `fields`. Values are exact integers, Booleans or identifier strings. Preserve the difference between an absent command and an active zero command.
- Use 1–64 unique names for each of the allowed actions and status fields. Names, owner values, string statuses and case IDs start with an ASCII letter or digit and may contain up to 64 ASCII letters, digits, dots, underscores or hyphens in total. Reserve `no-passing-cases` for the result. Use an unsigned 32-bit seed, 1–32 unique cases, at least two ticks per case and at most 4,096 ticks in total. Use finite numeric values with magnitude below 2⁵³. Pin the exact scenario bytes. Keep the scenario and each reply within 1 MiB of UTF-8 JSON, and the combined replies within 12 MiB. Split longer suites into separate checks.

## Implement the game bridge

The reviewed `play(request)` callback selects its own known executable or browser from a fixed mapping. Verify the actual loaded files, scenario digest, reset seed, tick rate, measured capability support and target. Keep test controls out of public builds. The callback receives an isolated request with exactly these entries.

| Entry | Meaning |
| --- | --- |
| `version`, `case`, `seed`, `scenario_sha256` | Protocol 2 and identity of this trial |
| `target`, `build`, `session` | `native` or `web`, the approved SHA-256 digest and a fresh session nonce |
| `features` | Ordered `seeded-reset`, `exact-step`, `consumed-intent`, `pose-xyzw`, `presentation-ticks` |
| `hz`, `fps`, `inputs` | 60 simulation ticks per second, virtual presentation rate and input rows |

Reset once per trial. Drive fixed steps and the rendering path independently from the same virtual clock. On equal timestamps, commit the step before presenting. At each render callback record the latest committed step used by the client. For instance, across three ticks the 30 Hz path presents step 2 once. The 144 Hz path observes steps 0, 0, 1, 1, 2, 2, 2. A virtual clock test checks scheduling logic. Record real frame rates separately.

After verified shutdown return UTF-8 JSON **bytes** with all measured identity fields above except `inputs`. Add exactly `cleanup` set to true, `consumed` containing measured input rows, `states` containing measured state rows and `presented` containing the step numbers observed by the presentation callbacks. Return actual observations even when wrong. Reconstructing the response from the request or the clock formula invalidates the result.

## Bind K13 observations

Follow [runner lifecycle](RUNNERS.md) and [evidence collection](EVIDENCE.md). Pin the launcher, adapter, scenario, dependency inventories, limits and lifecycle. Keep captures private. Require all case IDs and use their count as the minimum. Declare exactly `["trace.json"]` for each check.

1. Bind a separate check for each target with that target's protected build or inventory. The runner below exercises a single target at 30, 60 and 144 Hz.
2. Add a comparison check after both pass. Bind this additional check under `native` with both targets in the approved milestone. Use a protected inventory of up to 4 KiB with exactly `native` and `web` keys, each holding the corresponding distinct lowercase SHA-256 from step 1. Pin both build inputs alongside it. Call the same helper with `paired=True` and that inventory as `build`. It runs six fresh trials per case without reading another check's directory. The bridge must validate both loaded builds against those approved digests. Replan if either changes.

~~~python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
import client_parity
from game_bridge import play

base = Path("Tools/Tests/Play")
try:
    code = client_parity.verify(
        (base / "drift.json").read_bytes(), actions=["brake", "menu"],
        fields=["braking", "owner"], build=base / "native.inventory", play=play,
        limits={"position_m": 0.05, "velocity_mps": 0.01, "angle_deg": 0.1})
except NotImplementedError:
    code = 2
except Exception as exc:
    print(type(exc).__name__, file=sys.stderr)
    code = 3
raise SystemExit(code)
~~~

For a standalone comparison, use `client_parity.replay(raw, actions=..., fields=..., limits=..., builds=..., play=...)` with the two-digest dictionary. It returns an outcome and traces. Use independently approved limits. Position and velocity use Euclidean distance, orientation uses the shortest rotation between quaternions, and opposite quaternion signs represent the same pose. Every trial must satisfy the reference and every other trial. Input consumption, discrete state and the virtual presentation schedule must match exactly.

Inspect `metrics[case_id]["first_difference"]` for the first mismatched field, sources and values. The tick is the zero-based command index or null at reset. Deliberately introduce one stale command, one incorrect pose shared by both clients and one cadence-dependent difference. Require each control to fail and a clean rerun to pass. Exit 0 means every case passed, 1 a measured failure, 2 an unavailable capability and 3 an invalid report or cleanup error. Report missing hosts separately.
