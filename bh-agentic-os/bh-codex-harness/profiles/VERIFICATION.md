# Verification profiles and runner setup

Each approved check names a reviewed local runner. The check's literal expected result, minimum count, prerequisites and cumulative profile are part of the package. Profile-only diagnostics do not complete units. Required unit checks include their prerequisite closure. Final closure runs all approved checks over a fresh candidate.

| Level | Minimum design expectation |
| --- | --- |
| fast | Focused behavioral test, minimal build or contract check, deterministic inputs |
| feature | Primary use, alternate path, rejected input, state changes and adjacent regression |
| milestone | All unit checks plus integration, portability, persistence and relevant scale evidence |
| release | Full applicable matrix, production configuration, packaging, migration, device tests, rollback and human sign-off |

Profiles control selection. The producer must specify the actual obligations. A release label alone implies no certification. Inapplicable areas require a written reason in the scope. An unavailable required environment blocks that target. Use a revised approved scope to defer work.

## Bind tools locally

Use the following examples only in a configured game. Existing CMake projects should supply their own reviewed configure and build presets. Use actual executable paths and real test names. The harness provides no game build files. From the game root run commands of this form.

~~~powershell
python -B Tools/BH/bh.py bind BuildNative cmake --timeout 600 '--' --build .bh/scratch/native --config Debug
python -B Tools/BH/bh.py bind NativeTests ctest --timeout 300 '--' --test-dir .bh/scratch/native -C Debug --no-tests=error --output-on-failure --output-junit "{result}"
~~~

Use the build binding only if it produces a stable, meaningful whole output line. For tools with unstable output use a reviewed Python wrapper that checks the exit, actual artifacts and expected configuration before emitting a measured observation. Avoid relying on localized banner text. Keep builds and fixtures in private scratch paths. Configure the build directory first or add a separate approved configure binding. CTest must support the given switches.

For a local Python probe the executable is bound once and each reviewed helper is pinned. The producer supplies all arguments. The game package can refer only to that runner ID.

~~~powershell
python -B Tools/BH/bh.py bind Simulation python --input Tools/Tests/observe.py --timeout 120 '--' -B Tools/Tests/observe.py
~~~

BH_RUN is an empty per-check directory. BH_RESULT is a fresh file path inside it. The literal arguments {run} and {result} are substituted without shell evaluation. Use a trusted script path, pin helpers with repeated --input options and protect them from implementation changes. Changing a binding requires a new plan. Toolchain libraries, inherited environment, transitive helper imports and external services must be managed separately.

## Security and retained artifacts

Check the [game policy](../project-template/Docs/Harness/SECURITY.md) and [runner environment](../project-template/Docs/Harness/RUNNERS.md) before binding. Pin a [capture declaration](../project-template/Docs/Harness/EVIDENCE.md) with `--evidence` for any required files beyond direct output. Move incidental outputs to scratch. Declare and protect any lifecycle policy. No runner inherits arbitrary application settings.

Use reviewed adapters to translate native tool exits. Return 0 on complete success, 1 for a measured failure with valid proof, 2 for an unavailable capability and 3 for a tool or environment error. Direct tool exit codes may differ. JUnit failures must name a case. A missing required case, inconsistent totals, duplicate names, skips or a nonzero JUnit exit without a measured failure stop automatic repair.

## Result contracts

- observations reads UTF-8 JSON with exactly one field, observations, containing nonempty strings. Match all expected tokens and a minimum distinct result count. Trust only a reviewed probe that actually measures behavior. The sample [probe](../examples/lab/probe.py) reads a marker and illustrates this protocol.
- junit reads UTF-8 XML from BH_RESULT. Require a testsuite or testsuites root, named cases and the specified minimum number of distinct names. Missing output, no cases, skipped, disabled, failed and errored cases block a passing result. Match exact named tests. Use unique names across suites.
- output matches complete trimmed nonempty stdout lines. Match all required lines and the distinct minimum. Prefer observations for generated or noisy output.
- Nonzero exits, missing outputs, bad parsing, timeouts, candidate drift and missing prerequisite passes cannot count as success. A return contains matched required tokens and counts. Inspect raw logs locally for extra observations or contradictions. A receipt cannot evaluate the honesty of a test.

## Suggested game matrix

| Concern | Evidence to require when applicable |
| --- | --- |
| Foundation | Public API compile, no platform imports, deterministic replay, serialization round trip |
| Gameplay module | Two configurations, invariants, cancellation, invalid inputs, regression of existing consumers |
| Title | Actual rule choices, boundaries and balance observations, manual player-experience check |
| Server | Unauthorized intent rejected, duplicate and delayed messages, reconnect, replay, headless integration |
| Online | Provider failure and retry, offline fixture parity, no secrets in artifacts |
| Browser | WebAssembly build, smoke load, input, frame and memory budgets on a named browser |
| Unity and Unreal | Separately built adapter consumer, ABI, ownership, shutdown and reload |
| Platform | Named build toolchain, device or emulator provenance, measured performance and packaging |
| Persistence | Current save, older supported version, corrupt input, migration failure and rollback |

Use isolated environments for external integrations. No console, storefront, engine, service or device passes are bundled. Record human findings with the precise candidate and producer decision after playtesting.

## Optional target checks in 1.5

Use the [adapter guide](../project-template/Docs/Harness/TARGETS.md) and the [qualification matrix](../evaluations/TARGETS-1.5.md) when the criterion spans builds, multiplayer, engine reports or performance. Do not add unrelated pilots to each unit.

## Windows player

Use a [native player check](../project-template/Docs/Harness/WINDOWS.md) for a staged build with measured input, simulation and visible output. Bind the browser independently. For shared behavior add [paired replay](../project-template/Docs/Harness/PARITY.md) with independent predictions. Record [load and latency](../project-template/Docs/Harness/WINDOWS-METRICS.md) against named hardware. Keep the [workstation and fixture results](../evaluations/WINDOWS-1.6.1.5.md) outside title acceptance.
