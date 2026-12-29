# Offline rehearsal

Use a disposable, separate Git root. These files describe two text markers and a simulated human decision. Never use the fixture verdict or observations for a game. No C++ compilation, account, runner installation or network is required.

The automated equivalent runs from the distribution directory.

~~~powershell
python -B -m unittest discover -s tests -p test_harness.py -v
~~~

For a hands-on run, set a fresh short path and start from the distribution directory. Use your already configured Git identity.

~~~powershell
$dist = (Get-Location).Path
$game = 'D:\Lab\BHTrial'
git init -b lab $game
$settings = @('--target', $game, '--project', 'Lab', '--synthetic')
$preview = python -B install.py preview @settings | ConvertFrom-Json
$preview.changes
~~~

After reviewing the preview, continue.

~~~powershell
python -B install.py apply @settings --confirm $preview.token
Set-Location -LiteralPath $game
$lab = Join-Path $dist 'examples/lab'
Copy-Item -LiteralPath (Join-Path $lab 'probe.py') -Destination .
$py = python -c "import sys; print(sys.executable)"
function Invoke-LabHarness { & $py -B Tools/BH/bh.py @args; if ($LASTEXITCODE) { throw 'Harness stopped' } }
Invoke-LabHarness import (Join-Path $lab 'package.json')
Invoke-LabHarness bind ReadMarker $py --input probe.py '--' -B probe.py first
Invoke-LabHarness bind ReadPolicy $py --input probe.py '--' -B probe.py second
git status --short
~~~

Keep the quotes around the argument separator when calling a PowerShell function. Inspect the new files. In this disposable repository alone stage the named overlay and input directories. Confirm that no .bh/runtime, .bh/install or .bh/local.json files are staged.

~~~powershell
git add -- .agents .codex .bh AGENTS.md Docs Tools probe.py
git diff --cached --stat
git commit -m "Install isolated harness exercise"
Invoke-LabHarness preflight
Invoke-LabHarness plan Docs/BH/Milestones/M01/r1/package.json
~~~

Read the printed plan. Supply its digest for the synthetic exercise.

~~~powershell
$plan = Read-Host 'Reviewed fixture plan digest'
Invoke-LabHarness approve --plan $plan --by LabOperator --source rehearsal
Invoke-LabHarness begin
New-Item -ItemType Directory -Path Modules/Actions -Force
Set-Content -LiteralPath Modules/Actions/marker.txt -Value lifecycle -Encoding utf8NoBOM
Invoke-LabHarness verify
New-Item -ItemType Directory -Path Game/Policy -Force
Set-Content -LiteralPath Game/Policy/marker.txt -Value title -Encoding utf8NoBOM
Invoke-LabHarness verify
Invoke-LabHarness verify
~~~

Inspect results and supply the fresh candidate hash. Rehearse the review step, read the output, then simulate acceptance. The production workflow requires actual review and actual human observations.

~~~powershell
$candidate = Read-Host 'Reviewed fixture candidate digest'
Invoke-LabHarness review (Join-Path $lab 'verdict.json') --candidate $candidate --by LabReviewer --source rehearsal
Invoke-LabHarness return
Invoke-LabHarness accept --candidate $candidate --by LabOperator --source rehearsal --observations (Join-Path $lab 'observations.json')
Invoke-LabHarness return
Invoke-LabHarness check
~~~

Read the pointer under Docs/BH/State and both versioned returns. For a negative test change the first marker after closure. The next check must reject the stale candidate. Synthetic publishing through the harness is disabled.

## Optional metered rehearsal

Use a second clean synthetic checkout. Follow the setup above through the Git commit and stop before planning. Bind the supplied simulator only for this offline exercise. It emits fictional counters and has no model or network dependency.

~~~powershell
$sim = Join-Path $dist 'tests/simulated_agent.py'
Invoke-LabHarness bind codex $py '--' -B $sim
Invoke-LabHarness plan Docs/BH/Milestones/M01/r1/package.json --mode standard --max-calls 3 --budget-tokens 310
$plan = Read-Host 'Reviewed fixture plan digest'
Invoke-LabHarness approve --plan $plan --by LabOperator --source rehearsal
Invoke-LabHarness auto --review
Invoke-LabHarness usage --json
~~~

Expect three invocations, 240 input tokens including 150 cached, 60 output tokens including 24 reasoning, and 300 total raw tokens. The third call crosses all three warning thresholds. The phase is READY_FOR_HUMAN_REVIEW. For a stop exercise, start fresh with a two-call cap. The optional verdict will stop after successful final verification. Inspect the REVIEW phase and use the manual fixture verdict above.
