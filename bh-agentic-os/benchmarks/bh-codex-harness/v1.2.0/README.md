# BH Codex Harness 1.2.0 baseline

The [five-page report](BH-Harness-v1.2-Baseline.pdf) and [benchmark kit](BH-Harness-v1.2-Benchmark.zip) preserve the December 28, 2026 study. The kit contains the test plan, fixtures, blind review packets, verdicts, scorecards and rerun scripts. These files live outside the [frozen 1.2.0 harness](https://github.com/BH-Studio/boarshead-ai/tree/8a96b5b32615679272110b4ed847c3a387c67345/bh-agentic-os/bh-codex-harness).

**One measurement remains open.** The first study counted visible text and calibrated the meter with synthetic events. Both native launches stopped before reporting usage. The [Raven driver](raven.py) measures real Codex work on disposable C++ projects. It preserves the original suite and never signs off a game.

## Prompt for Codex on Raven

The following prompt authorizes **one live installation probe**. It consumes a small, separately metered session if the provider returns usage. To check local compatibility only, omit that authorization and leave off `--probe`. A local catalog cannot establish service access.

~~~text
On Raven, use current main from BH-Studio/boarshead-ai. Preserve local work and previous result folders. Follow the Raven procedure in bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md with the supplied raven.py unchanged. Select the signed-in desktop app's native codex.exe by verified absolute path and the working C++17 compiler. Avoid the old standalone CLI. I authorize one --probe during --check for gpt-6.2-sol. Stop on failure or unknown usage. Show the selected path, version and probe cost separately. After success ask me once for a fresh positive whole-number raw-token threshold for all nine trials. Wait for my answer. Run --live once with --checked pointing at that installation and the approved threshold. No retries, substitutions, configuration changes, publication or v1.3 work. Keep results private outside the repo. Return the requested summary and absolute file paths.
~~~

## Raven procedure

1. Start at the root of a trusted studio clone. Preserve existing work. Use a full checkout of current main, or a separate clean worktree if needed. Use Python 3.12+ with assertions enabled, Git and a native C++17 compiler compatible with clang++ or g++. Use an isolated development environment since the test compiles and runs generated C++.
2. **Select the exact tools.** Use the actual Windows executables, including the desktop-bundled `codex.exe` if the standalone installation is outdated. Determine the installed location from the trusted app package. Do not rely on the first PATH result, a script shim or a copied model list. The [1.2.1 installer](../../../bh-codex-harness/QUICKSTART.md) checks its CLI minimum of 0.171.0, ChatGPT sign-in and local support for `gpt-6.2-sol` at low, medium and high effort. It rejects 0.154.0 before inference. A newer alpha version alone does not establish access.
3. **Install once in a disposable checkout.** Use a fresh short private path outside the repository. Keep the values across tool calls. The driver checks the ZIP and kit checksums, the frozen 104-file 1.2.0 tree, release verifier, supplemental controls and compiler smoke test. It extracts a separate pinned 1.2.1 installer for preview and confirmed apply. If history is missing, fetch it from the verified studio remote before proceeding. No game installation is needed.
4. **Choose whether to probe.** The default is metadata only. With express authorization, uncomment the optional line before running the command once. Only confirmed apply can send the ephemeral, read-only, medium-effort probe. It must return `MODEL_TEST_SUCCESS` and complete usage. This tests the selected account at medium effort. It does not test high effort remotely. If the command fails, retain the evidence and stop. Missing usage is unknown.

~~~powershell
$driver = Join-Path (Get-Location) 'bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/raven.py'
$base = Join-Path $env:TEMP ('bh12-' + [guid]::NewGuid().ToString('N').Substring(0,8))
$check = "$base-check"
$live = "$base-live"
$cli = Read-Host 'Full path to the reviewed native codex.exe'
$compiler = Read-Host 'Full path to clang++.exe or g++.exe'
$options = @('--check', '--codex', $cli, '--cxx', $compiler, '--out', $check)
# With explicit authorization only, enable the following line.
# $options += '--probe'
python -B $driver @options
if ($LASTEXITCODE -ne 0) { throw 'Installation check failed. Stop here.' }
Get-Content -LiteralPath (Join-Path $check 'environment.json') -Raw
~~~

5. Record the CLI path, version, SHA-256 and any probe usage separately. Preserve the entire check directory, including `installation/.bh/install/managed.json`. Obtain a fresh positive combined raw-token threshold from the producer. When using Codex, substitute the reviewed paths and approved number directly for the interactive inputs. Prior attempts with unknown usage have no calculable remaining balance. The threshold excludes the probe and coordinating chat. It applies between launches, so one process can overrun it. It does not measure remaining subscription credits.
6. **Run once.** The driver verifies the saved receipt and binary hashes, then passes the same paths into the original workload. It rejects `--codex`, `--cxx` and `--probe` on the live command. No discovery, login check or model probe runs per trial. Keep the installation and the live output directory until the comparison is complete.

~~~powershell
$budget = [long](Read-Host 'Combined raw-token threshold for the nine trials')
if ($budget -le 0) { throw 'A positive threshold is required.' }
python -B $driver --live --checked $check --budget $budget --out $live
if ($LASTEXITCODE -ne 0) { Write-Warning 'Partial run. Inspect results and stop.' }
~~~

Poll a running process. Never restart a stopped test, substitute a model or executable, change the account or global settings, add reviewers, raise a threshold, accept a milestone or publish results. A changed binary requires a new installation check and fresh authorization for further inference. Keep the earlier failed run separate. The offline driver tests run with `python -B -m unittest -v test_raven` from this directory.

## Scope of the measurement

The driver extracts the original distribution by its Git tree ID. It calls the verified kit's run.py in serial order and passes the remaining allowance to each new plan. The first cooldown pilot counts toward the nine runs. The order rotates across three rounds to distribute ordering effects. The combined maximum is 21 harness-launched CLI processes. A process may involve multiple model interactions.

| Workload | Mode | Trials | Maximum processes per trial | Expected clean outcome |
| --- | --- | ---: | ---: | --- |
| timer • cooldown | Standard | 3 | 2 | Awaiting human review |
| price • two modules | Standard | 3 | 3 | Awaiting human review |
| match • server scoring | Enhanced | 3 | 2 | Independent assessment still required |

Keep v1.2 defaults. The requested model is gpt-6.2-sol at standard speed, medium worker effort and medium advisory effort except for the high-effort match advisory. The CLI may omit the reported model. Preserve unknown values.

A completed trial needs successful unit and final checks, one worker invocation per unit and a recorded advisory with complete usage. An ISSUES verdict records the cost of a negative review and remains unresolved. A review phase or a successful process exit alone cannot establish completion. A call-limit notice alone can occur on a successful final review. Missing or failed sessions, a blocked review, incomplete counts, a repair consuming the advisory slot, or an exhausted budget can leave the series partial. Retain these attempts. Never replace their cost with zero or silently rerun them.

## What to return

Read the four live outputs below and the separate installation record. Report any probe cost outside the workload total. Report how many of the nine trials were comparable, all failures and review outcomes, the measured raw total against the threshold, and per-workload medians and ranges. Separate worker and advisory costs. Count input plus output once. Cached input and reasoning are subsets. Report unavailable values explicitly. There is no accepted-unit cost without an actual acceptance.

| Output | Contents |
| --- | --- |
| summary.md | Completion status, recorded usage, medians and ranges |
| runs.csv | One line per measured attempt with CLI path, version, hash, decision, role totals and comparability |
| invocations.csv | Per-session role, request and reported model, effort, duration, repairs and token breakdown |
| environment.json | Both Git trees, operating system, tool paths, hashes, versions, installation receipt hash and any separate probe reading |

Only mark the measurement complete when all three tasks have three comparable trials. If interrupted, report the last completed trial and which files exist. Keep raw agent logs, active state, private paths and game files off GitHub. Do not use the earlier visible-text or simulated figures to fill a missing reading.

## Artifact integrity

| File | SHA-256 |
| --- | --- |
| BH-Harness-v1.2-Baseline.pdf | c32758ff31793716549768d563f41b7c717219ba5135543e2f5566dd5b9d8b7d |
| BH-Harness-v1.2-Benchmark.zip | 79cf38645a6fd145bf4ff9220f10e691acc679884d6ebdb69b2dde9d2431bdbe |
