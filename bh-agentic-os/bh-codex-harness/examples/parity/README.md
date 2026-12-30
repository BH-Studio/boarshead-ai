# Exact replay across native C++ and WebAssembly

Run this optional lab from the harness distribution in a trusted checkout. The [driver](run.py) builds the same [test simulation](sim.cpp) for native execution and for an import-free WebAssembly module. A [Node host](host.cjs) drives the module. Both hosts advance only when asked to consume a tick. This experiment measures deterministic behavior in two processes. Browser rendering, platform controls, multiplayer and production games need separate tests.

## Run the five sessions

Use Python 3.12+, Node.js, a native C++17 toolchain and Clang with the wasm32 backend and `wasm-ld` available. The default C++ compiler for both targets is `clang++`. On Windows, include the native compiler's headers, runtime and linker. Choose a new private directory outside the repository. Run only reviewed local tools.

~~~powershell
$out = Join-Path $env:TEMP ("bh-parity-" + [guid]::NewGuid().ToString("N"))
python -B examples/parity/run.py --out $out
if ($LASTEXITCODE -ne 0) { throw "Check the parity summary and the local build log" }
Get-Content (Join-Path $out "summary.json")
~~~

If needed, use `--native-cxx g++`, `--wasm-cxx clang++` or `--node node` with the appropriate executable names or absolute paths. Missing tools return 2 (BLOCKED). A compile error, timeout, invalid handshake or incomplete trace returns 3 (ERROR). Unexpected measurements return 1 (FAIL). Exit 0 requires **every** clean comparison and the exact deliberate failure. The driver downloads nothing. It deletes its temporary build directory when the run finishes.

## Read the trace

The [scenario](scenario.json) accepts version 1, a seed from 0 through 65535, 1–128 ticks, and strictly increasing pairs of tick and action. Valid actions are `left`, `right`, `fire`, `left-fire` and `right-fire`. A missing tick means idle. The low two bits of a consumed input are 1 for left and 2 for right. Bit 4 requests a shot. A consumed fire request can still be denied during cooldown.

The driver hashes the actual executable or module before and after use. Each invocation requests protocol 1 with a fresh session ID, a build digest and four required capabilities. The host replies with HELLO, version, target, session, digest and feature mask 15. Seeded reset, exact stepping, consumed input and integer state are mandatory. Both hosts check the requested capabilities before stepping. There is no wall-clock fallback or capture channel. BEGIN reports the seed and initial state, each STEP reports the consumed mask and the new state, and END confirms the reset and inactive input handler. The driver requires successful process exit. A digest identifies the selected bytes and relies on the trusted launcher.

The state is `[next tick, position, remaining ammunition, earliest next shot]`. Seed 21 starts at `[0,-4,3,0]`. Move right at ticks 1–8. Attempt to fire at ticks 0, 9 and 10. Check the full trajectory against a separate [Python reference](parity.py) as well as across both targets. Two matching bugs must still fail.

| File | Required outcome |
| --- | --- |
| `native.json`, `wasm.json` | Shots succeed at 0 and 10. Final state is `[11,4,1,20]`. |
| `wasm-late.json` | Compiling with `BH_LATE` denies the tick 10 shot. Only the final state check fails, with `[11,4,2,10]`. |
| `native-repeat.json`, `wasm-repeat.json` | The clean builds reproduce all inputs and states in new sessions. |
| `summary.json` | Inspect tool versions, source hashes, trace hashes, input masks, target agreement and mutation detection. |

## Optional K13 binding

To exercise one prebuilt fixture per check, copy the reviewed `parity.py`, `scenario.json`, `host.cjs` and exact compiled targets into a disposable game's protected `Tools/Tests/Play/` directory. Use trusted builds from the same source. The lab's temporary outputs are deliberately removed. Pin both builds and all adapter inputs before approving a plan. For a new game, adapt the test-only host and independent reference to the approved behavior. Keep them outside the production build.

Declare an observations check with `minimum` 5 and expectations `initial`, `consumed`, `ticks`, `intermediate` and `final`. Include the target in the package. For a Windows native executable, save the following as `Tools/Tests/Play/native.evidence.json`.

~~~json
{"version":1,"target":"native","build":"Tools/Tests/Play/sim.exe","files":["trace.json"]}
~~~

From the installed disposable game root, after reviewing and tracking the inputs, bind the runner.

~~~powershell
python -B Tools/BH/bh.py bind NativeStep python --input Tools/Tests/Play/parity.py --input Tools/Tests/Play/scenario.json --evidence Tools/Tests/Play/native.evidence.json --timeout 20 -- -B Tools/Tests/Play/parity.py --build Tools/Tests/Play/sim.exe
~~~

For a second check use a separate binding, a declaration for target `wasm`, the corresponding module path in both places and another `--input` for `Tools/Tests/Play/host.cjs`. Select an approved Node executable with `--node` after the script argument. Verify the runtime independently. The coordinator pins the runner and declared inputs. Each check measures its own target against the reference and submits a trace through the [evidence contract](../../project-template/Docs/Harness/EVIDENCE.md). The standalone lab also compares the paired targets, repeats and mutation. Keep raw evidence private.

## Separate native timing control

Use the [timing driver](timing.py) on a named CPU with a native compiler. It needs neither Node nor a Wasm toolchain. Choose a fresh directory. For GCC, append `--native-cxx g++`.

~~~powershell
$out = Join-Path $env:TEMP ("bh-timing-" + [guid]::NewGuid().ToString("N"))
python -B examples/parity/timing.py --out $out
~~~

The driver compiles once, warms up with three complete runs, then measures 20 fresh runs of the same eleven-tick scenario. Each sample includes executable hashing, process startup, replay, shutdown and protocol decoding. The independent checks run outside the timed interval and must pass on every run. Inspect `summary.json` for the CPU model, compiler, build identity, raw nanoseconds and nearest-rank p50, p95 and p99. Here p99 is the largest of 20 samples.

The measured p95 must meet a generous one-second budget and violate a deliberately tight one-microsecond budget. Both checks use the same measured samples. These fixed budgets exercise the gate. They do not define a game's performance target. The observed wall time includes OS scheduling and launch overhead. Use separate instrumentation for simulation cost, frame time, GPU or network latency.
