# Replay three independent cooldown trials

This optional offline lab runs the [installed replay helper](../../project-template/Docs/Harness/GAMEPLAY.md) against the [C++ parity fixture](../parity/sim.cpp). A checked-in [scenario](cooldown.json) states the expected rows independently of the game implementation. The fixture is a demonstration. Keep game-specific rules and acceptance criteria in the game repository.

## Run from the distribution

Use Python 3.12+, a native C++17 compiler, Clang with the wasm32 backend and `wasm-ld`, and Node.js. Choose a fresh private directory outside the repository. No software is downloaded.

~~~powershell
$out = Join-Path $env:TEMP ("bh-gameplay-" + [guid]::NewGuid().ToString("N"))
python -B examples/gameplay/run.py --out $out
if ($LASTEXITCODE -ne 0) { throw "Inspect the gameplay summary and compiler output" }
Get-Content (Join-Path $out "summary.json")
~~~

The default compiler is `clang++`. To select installed tools, pass `--native-cxx`, `--wasm-cxx` and `--node`. For a native-only diagnostic, use a fresh directory with `--native-only` and, for GCC, `--native-cxx g++`. This checks six native sessions and records `cross_target: NOT_RUN`. It cannot qualify WebAssembly.

## Inspect the outcome

Each trial resets with seed 21, fires at tick 0 and moves right at tick 1. The second trigger is always consumed. Its effect depends on readiness. The trigger at 11 belongs to a fresh run so the shot at 10 cannot reset its cooldown.

| Case | Second trigger | Correct final ammunition | One-tick-late build |
| --- | --- | --- | --- |
| before | 9 | 2 | 2 |
| boundary | 10 | 1 | 2 |
| after | 11 | 1 | 1 |

Full mode builds clean and delayed variants for each target. The [runner](run.py) starts twelve independent sessions and writes four trace files and `summary.json` with tool versions, source and build hashes, trace hashes and the measured first differences. Both clean builds must match every independent expectation and each other. Each delayed build must fail only the boundary case with exactly the predicted final state. An unrelated defect cannot satisfy this control. Compilation workspaces are removed at the end.

A successful lab exits 0 even though the deliberate mutation has a recorded FAIL. An unexpected measurement exits 1, missing capability 2 and an invalid report or failed build 3. Keep real-game validation separate. The [original parity lab](../parity/README.md) also exercises repeatability and a prebuilt single-target runner.
