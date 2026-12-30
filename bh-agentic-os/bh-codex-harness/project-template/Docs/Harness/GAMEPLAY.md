# Exact gameplay replay

Use [gameplay.py](../../Tools/BH/gameplay.py) inside a reviewed, game-owned runner for short deterministic rules. Start with one case whose wrong answer is known. Keep the game contract, data, bridge and expected states in protected game paths. A headless replay measures discrete simulation behavior. Use separate [target checks](TARGETS.md) for rendering, networking and performance.

## Scenario version 1

For example, a collector adds one item, idles, then adds another. A game designer can specify these states before there is a build.

~~~json
{
  "version": 1,
  "seed": 42,
  "fields": ["tick", "items"],
  "cases": [
    {
      "id": "collect-twice",
      "ticks": 3,
      "inputs": [[0, "collect"], [2, "collect"]],
      "expected": [[0, 0], [1, 1], [2, 1], [3, 2]],
      "counts": [["collect", "items", 1, 2]]
    }
  ]
}
~~~

- Pin UTF-8 JSON bytes up to 1 MiB. Use exactly the keys shown. Supply the action names and ordered state fields from the reviewed runner. Each vocabulary has 1–64 distinct names. Identifiers start with an ASCII letter or digit and contain up to 64 letters, digits, dots, underscores or hyphens. Reserve `no-passing-cases` for the result envelope.
- Each of 1–32 uniquely named cases resets with the same unsigned 32-bit seed. Use 1–4096 exact ticks per case and at least one strictly increasing, zero-based input pair. Omitted ticks are idle. At most one named action per tick is allowed. A game can map a simultaneous input combination to one name.
- Include the initial state and the state after every input or idle tick. The first field must be `tick`, the next input index. Row 0 is the reset state, row 1 follows input 0 and so on. Use integers strictly between −2⁵³ and 2⁵³. Any quantization of continuous values needs a separately approved unit and precision.
- Give 1–32 count rules as `[action, field, delta, required_count]`. The example requires exactly two consumed collect inputs that each raise items by one. A zero delta can count attempts denied by a cooldown. The required count must be positive and match the independent expected rows. Counted fields exclude `tick`. A rule that never had a chance to fail stops validation before any case starts.

The helper validates all cases before calling game code. Unknown keys, repeated JSON keys, out-of-order inputs and unapproved actions stop the run. Preserve failing seeds and short traces. Revisit the design before changing an expected state.

## Adapter contract

The game's trusted `play(request)` callback receives a separate dictionary for every case. No executable path, script, option, expected state or expression comes from the scenario. Use a fixed action map. The adapter owns its player process, safe limits, build check and cleanup.

| Request key | Meaning |
| --- | --- |
| `version`, `case`, `seed` | Protocol 1, exact case ID and reset seed |
| `session`, `scenario_sha256` | Fresh 32-character hexadecimal nonce and digest of the original scenario bytes |
| `target`, `build` | Selected target and SHA-256 of the reviewed build |
| `features` | Ordered list of `seeded-reset`, `exact-step`, `consumed-actions`, `integer-state` |
| `inputs` | Expanded sequence of actions with JSON null for idle |

Check the build that was actually opened, negotiate capabilities, reset and step once for every entry. Preserve the host's actual consumed actions even when a request was denied. After verified shutdown, return at most 1 MiB of UTF-8 JSON **bytes**. Report the verified identity fields above, omitting `inputs`. Add exactly `cleanup` (true), `consumed` (one measured label or null per tick) and `states` (initial row and all measured rows). A matching nonce alone cannot authenticate execution. Never reconstruct measurements from the request.

For a standalone test, `gameplay.replay(raw, actions=..., fields=..., target=..., build=..., play=...)` returns a [target outcome](../../Tools/BH/targets.py) and the normalized traces. Inspect the first different field, expected and actual values and measured transition counts for each case. A divergence tick is the input index. A null tick means reset. Malformed or incomplete evidence raises an error. A valid trace with wrong values produces a measured failure.

## Connect to an approved K13 check

Use the existing `observations` kind. Require every case ID and set the minimum to the number of cases. Use a separate check for each target. Protect and pin the scenario, game bridge, dependencies and build under `Tools/Tests/Play/` or equivalent. Declare exactly `["trace.json"]` as sidecars for this helper. Follow the [evidence instructions](EVIDENCE.md) and [runner lifecycle](RUNNERS.md).

A game-owned launcher can wrap its reviewed `play` callback like this. The launcher itself must check the trusted player path and release resources on every exception. Signal unavailable host capabilities explicitly from the bridge.

~~~python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
import gameplay
from game_bridge import play

base = Path("Tools/Tests/Play")
try:
    code = gameplay.verify((base / "pickup.json").read_bytes(),
                           actions=["collect"], fields=["tick", "items"],
                           build=base / "player.exe", play=play)
except NotImplementedError:
    code = 2
except Exception as exc:
    print(type(exc).__name__, file=sys.stderr)
    code = 3
raise SystemExit(code)
~~~

`verify` writes the passing case IDs, trace, diagnostics and evidence manifest. Exit 0 requires every case. Exit 1 indicates a measured failure, 2 an unavailable capability and 3 a protocol or cleanup error. Stop on incomplete evidence. Do not combine results from unrelated builds or use a diagnostic run to satisfy a missing target.
