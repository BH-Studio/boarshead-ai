# BH Codex Harness 1.2.0 baseline

The [five-page report](BH-Harness-v1.2-Baseline.pdf) and [benchmark kit](BH-Harness-v1.2-Benchmark.zip) preserve the December 28, 2026 study. The kit contains the test plan, fixtures, blind review packets, verdicts, scorecards and rerun scripts. These files live outside the [frozen 1.2.0 harness](https://github.com/BH-Studio/boarshead-ai/tree/8a96b5b32615679272110b4ed847c3a387c67345/bh-agentic-os/bh-codex-harness).

**One measurement remains open.** The first study counted visible text and calibrated the meter with synthetic events. Both native launches stopped before reporting usage. The [Raven driver](raven.py) measures real Codex work on disposable C++ projects. It preserves the original suite and never signs off a game.

## Prompt for Codex on Raven

Open a current local clone of BH-Studio/boarshead-ai. Paste the following into Codex. Supply one positive total raw-token threshold when prompted. The script does not use a model until the live step.

~~~text
Run the BH Codex Harness 1.2.0 native token baseline on Raven. Follow the instructions under “Raven procedure” in bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md. Use the supplied raven.py unchanged. Run preflight first, then ask me once for the total raw-token threshold unless I already supplied one. Never raise it or retry a stopped run. Keep results private and outside the repository. Give me the measured summary, missing data, and absolute paths to the four result files. Leave the harness and v1.3 untouched.
~~~

## Raven procedure

1. Start at the repo root. Preserve all local edits. Use the native, signed-in Codex CLI, Python 3.12 or later with assertions enabled, Git and a working C++17 compiler compatible with g++ or clang++. On Windows select the actual codex.exe and compiler executables. If discovery selects a script shim, pass full paths with --codex and --cxx on both commands. Do not change account, global settings, sandbox permissions or model. Run in an isolated development environment. The test compiles and executes generated C++.
2. Use the commands below in one PowerShell session, or preserve the actual path values across tool calls. Run the preflight separately. It checks the benchmark ZIP, all kit checksums, the pinned 104-file Git tree, the release verifier, two supplemental checks, compiler, versions and login. No inference occurs during preflight. Resolve missing prerequisites before requesting the budget. If the Git tree is unavailable, fetch the pinned release from the verified studio remote without switching branches or overwriting any files.
3. Obtain a positive total raw-token threshold from the producer once. Substitute it directly for the Read-Host expression when running through Codex. This is a cumulative threshold for the nine plans combined. The harness checks it between launches. A single running process may overrun it. These figures exclude the coordinating Codex chat and cannot be converted into remaining subscription credits.
4. Run the live command once with a fresh, short, private output path. Give it time to complete. Poll a running command instead of launching a second copy. Do not start additional reviewers, run the answer key as a substitute, weaken checks, accept a milestone, push results or proceed to v1.3.

~~~powershell
$driver = Join-Path (Get-Location) 'bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/raven.py'
$base = Join-Path $env:TEMP ('bh12-' + [guid]::NewGuid().ToString('N').Substring(0,8))
python -B $driver --check --out "$base-check"
if ($LASTEXITCODE -ne 0) { throw 'Preflight failed. No live run.' }
~~~

For the live step, choose a folder outside the checkout. Keep the result folder until the comparison is complete.

~~~powershell
$budget = [int](Read-Host 'Combined raw-token threshold')
python -B $driver --live --budget $budget --out "$base-live"
if ($LASTEXITCODE -ne 0) { Write-Warning 'Partial run. Inspect results and stop.' }
~~~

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

Read the four outputs below. Report how many of the nine trials were comparable, all failures and review outcomes, the measured raw total against the threshold, and per-workload medians and ranges. Separate worker and advisory costs. Count input plus output once. Cached input and reasoning are subsets. Report unavailable values explicitly. There is no accepted-unit cost without an actual acceptance.

| Output | Contents |
| --- | --- |
| summary.md | Completion status, recorded usage, medians and ranges |
| runs.csv | One line per measured attempt, decision, role totals and checks on comparability |
| invocations.csv | Per-session role, request and reported model, effort, duration, repairs and token breakdown |
| environment.json | Harness Git tree, operating system and tool versions |

Only mark the measurement complete when all three tasks have three comparable trials. If interrupted, report the last completed trial and which files exist. Keep raw agent logs, active state, private paths and game files off GitHub. Do not use the earlier visible-text or simulated figures to fill a missing reading.

## Artifact integrity

| File | SHA-256 |
| --- | --- |
| BH-Harness-v1.2-Baseline.pdf | c32758ff31793716549768d563f41b7c717219ba5135543e2f5566dd5b9d8b7d |
| BH-Harness-v1.2-Benchmark.zip | 79cf38645a6fd145bf4ff9220f10e691acc679884d6ebdb69b2dde9d2431bdbe |
