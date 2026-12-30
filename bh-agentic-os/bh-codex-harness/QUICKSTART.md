# Quick start · BH Codex Harness 1.5.1

Start in PowerShell at `bh-agentic-os/bh-codex-harness` in a trusted studio checkout. Use Python 3.12+ and Git. PowerShell 7 supports the wrapper scripts. Keep the game in a separate Git repository. The [offline rehearsal](examples/lab/README.md) walks through a working two-unit milestone without a model account.

**Upgrading from 1.0 through 1.5.0?** Complete or archive active work with the old tools first. Preserve the checkout and its private `.bh` state. Follow steps 1–3 with the original project ID and synthetic setting. Existing project and catalog settings survive the upgrade. K13 and the game record version stay at `1.0.0`.

**New in 1.5.1** — Run a [supervised Nakama health or relay check](project-template/Docs/Harness/NAKAMA-LAN.md) against one approved development endpoint. The optional test verifies reconnect, client-side duplicate handling and removal of its own test accounts. See [manual pages 75–77](BH-Codex-Harness-Manual.pdf) and the [validation plan](evaluations/NAKAMA-1.5.1.md). Your approved profile stays outside the repository. No automatic server connection or model session is added.

**From 1.5.0** — Run a portable C++ replay, check Three.js flight controls or convert approved engine and multiplayer reports into observations. See [manual pages 69–74](BH-Codex-Harness-Manual.pdf) and the [validation plan](evaluations/TARGETS-1.5.md). The helpers run only when selected. Everyday chats need no additional model calls, browser, compiler or game service.

**Existing ChatGPT Project** — Refresh the [Project instructions](chatgpt-project/INSTRUCTIONS.md), [K12 handoff guide](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md) and, for multiplayer, [K14](chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md). Keep K13 unchanged. Pages 63–68 cover the inherited security, evidence and Windows controls.

**Before reusing a binding**, check where its dependencies and reports live. Local checks now run with a temporary profile and limited environment. Declare required traces, images and engine reports before planning. Move incidental output outside the private check folder. Preserve old receipts for history and rerun any capture claim with a fresh plan.

**Live token baseline deferred.** The [frozen 1.2.0 study](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) remains available for a later authorized run. No benchmark or live probe is required to use 1.5.1.

## 1. Check the release

**For Windows validation**, start at the distribution root in a clean, up-to-date Git checkout. Use native Windows Python 3.12+ and PowerShell Core 7.2 or newer. The optional readiness check reports capability gaps without installing anything.

~~~powershell
python -B readiness.py
~~~

To run Windows validation, including the 182-test suite and both browser pilots, use the following single command. The browser option allows downloads of pinned packages and Chromium into temporary storage. The game fixture runs offline. No live Nakama server is required.

~~~powershell
python -B validate_windows.py --with-browser
~~~

The command prints the private evidence directory. Read `validation.md` and `summary.json`. A blocked capability, skipped case or failed assertion leaves sign-off on hold. A denied symlink test requires an approved host with symlink support. Keep Windows protections in place. See the [runbook](evaluations/WINDOWS-1.4.1.md) for an existing offline browser setup.

**For a routine offline release check on any platform**, use these commands. Skip this repeat if the Windows validator just completed.

~~~powershell
$dist = (Get-Location).Path
python -B verify_release.py
if ($LASTEXITCODE) { throw 'Inspect the distribution' }
python -B -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw 'Inspect the test report' }
~~~

Resolve failures before installation. Check skips against the [verification record](review/VERIFICATION.md). For a shorter offline rehearsal run `python -B -m unittest discover -s tests -p test_security_flow.py -v` from the distribution. It exercises a denial, a duplicate reward, a failed policy and the corrected candidate. See the [test plan](evaluations/SECURITY-1.4.md). On Windows use a short checkout path and enable Git long-path support where needed.

### Optional Nakama check on a development LAN

Start in the distribution directory with PowerShell 7.2+ and Python 3.12+. Confirm the intended server privately. This path uses unencrypted HTTP and WebSockets, so restrict it to an isolated, trusted development network. Use only the authorized game API on port 7350. Keep the profile and result directories private and outside Git.

~~~powershell
$hostIp = Read-Host 'Approved private IPv4 address'
$lab = Join-Path $HOME ('bh-lan-' + [guid]::NewGuid().ToString('N'))
$profilePath = "$lab.json"
@{version=1; host=$hostIp; port=7350; allow_plaintext=$true} |
  ConvertTo-Json | Set-Content -LiteralPath $profilePath -Encoding utf8NoBOM
$target = @('-ProfilePath', $profilePath, '-Endpoint', "$($hostIp):7350")
pwsh -NoProfile -File ./validate_nakama.ps1 @target -OutDirectory "$lab-health"
if ($LASTEXITCODE) { throw 'Stop and inspect health evidence' }
~~~

The [PowerShell launcher](validate_nakama.ps1) records the console digest in a separate .sha256 file and rechecks the evidence immediately. **Health is read-only.** It cannot establish authentication or gameplay.

For one full trial obtain authorization for two temporary accounts and their self-deletion. Use a private interactive terminal and a test-only socket.server_key. Never paste it into chat, a file or a command. Install the client in an isolated environment before providing the key.

~~~powershell
python -I -B -m venv "$lab-venv"
if ($LASTEXITCODE) { throw 'Temporary environment setup failed' }
$py = Join-Path "$lab-venv" 'Scripts/python.exe'
& $py -I -B -m pip --isolated install --disable-pip-version-check --only-binary=:all: 'websockets==16.0'
if ($LASTEXITCODE) { throw 'Client setup failed' }
pwsh -NoProfile -File ./validate_nakama.ps1 @target -Python $py -OutDirectory "$lab-relay" -ConfirmDisposable
if ($LASTEXITCODE) { throw 'Hold and inspect private evidence. Do not retry automatically.' }
~~~

Expect two creations, two confirmed removals, three socket connections, two deliveries of the repeated command and one receiver application. Inspect the private status and cleanup even on failure. If cleanup is uncertain, stop and preserve the journal for the service owner. Use the [operator guide](project-template/Docs/Harness/NAKAMA-LAN.md) for offline digest verification and pre-provisioned environments. The existing loopback probe has different cleanup behavior. Neither probe certifies gameplay.

### Try the 1.5 controls before installing

Run any applicable command from the harness directory. Choose a fresh private output path for each experiment. The first exercise uses only Python. It checks two engine report formats, six flight axes, multiplayer retries, performance limits and recovery.

~~~powershell
$lab = Join-Path $env:TEMP ('bh15-' + [guid]::NewGuid().ToString('N'))
python -B examples/targets/run.py --out "$lab-targets"
if ($LASTEXITCODE) { throw 'Unexpected fixture outcome' }
~~~

Expect **15 controls including five deliberate failures**. Read the [case list](examples/targets/README.md). No engine or live server is launched.

For [cross-target replay](examples/parity/README.md), use a native C++17 toolchain, Clang with wasm32 support, wasm-ld and Node.js. Neither the installer nor Windows validator installs these tools. Each command below runs separately from Windows validation.

~~~powershell
python -B examples/parity/run.py --out "$lab-parity"
if ($LASTEXITCODE) { throw 'Check the compiler, linker and parity result' }
python -B examples/parity/timing.py --out "$lab-timing"
if ($LASTEXITCODE) { throw 'Inspect the CPU timing report' }
~~~

Both clean builds should end at `[11,4,1,20]`. A deliberate cooldown mutation must miss the last shot. The timing report includes process startup and protocol costs. It measures a different workload from game frame time.

The [Three.js flight pilot](examples/flight/README.md) also runs separately using the [pinned browser setup](examples/playtest/README.md). If Windows validation already ran with a browser, inspect its flight directory. Keep generated reports private. For a game milestone, select the relevant [installed target checks](project-template/Docs/Harness/TARGETS.md) and pin builds and expectations before planning. Require fresh results per build. Do not bind the synthetic lab as game evidence.

## 2. Prepare the design Project

Create or refresh a ChatGPT Project for this game. Paste [INSTRUCTIONS.md](chatgpt-project/INSTRUCTIONS.md) into its instructions, add K01 through K14 from [Knowledge](chatgpt-project/Knowledge) and use [STARTERS.md](chatgpt-project/STARTERS.md) for the first task. Give the Project the game repository, accepted revision and decisions. Keep milestone approval in ChatGPT and local execution settings in the harness.

For Nakama work, read the [integration guide](project-template/Docs/Harness/NAKAMA.md) and try the [dedicated server example](examples/nakama/README.md). The opt-in `nakama/1` profile lives inside K13. Other milestones can omit it.

## 3. Install or upgrade one game

From the distribution root set `$dist = (Get-Location).Path` if you skipped the routine check.

Choose a clean game checkout on a named branch. Replace the example with the actual root, project ID and targets. Repeat `--platform` for additional targets. Use `--synthetic` only for a disposable rehearsal.

**Compatibility checks run during installation and upgrade only.** Preview and apply both inspect local metadata, so changes between them invalidate the preview. Ordinary Codex chats and the game coordinator do not repeat discovery, login or catalog checks.

| Installation choice | Behavior |
| --- | --- |
| Automatic | The installer looks for native Codex binaries on PATH and in common Windows desktop locations. Multiple candidates require an explicit selection. Use `--codex` with a full path to avoid picking the wrong version. |
| Manual | Use `--manual` instead of `--codex` for a manual project. No CLI or account is required. Repeat setup without `--manual` when adding automation. |
| Synthetic | Offline by default. Add `--auto-codex` or `--codex FULL_PATH` to check a native CLI. |

The BH minimum is CLI 0.171.0. The selected tool must report a ChatGPT login and list `gpt-6.2-sol` with low, medium and high effort in its bundled catalog. An older CLI such as 0.154.0 stops before installation. If the newer desktop CLI is outside PATH, supply its verified full path. Setup never updates the CLI, switches models or edits global configuration.

~~~powershell
$game = 'D:\Games\Example'
Get-Command codex.exe -All -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
$cli = Read-Host 'Absolute path to the reviewed native codex.exe'
$options = @('--target', $game, '--project', 'Example', '--platform', 'native', '--codex', $cli)
# Optional. Uncomment only to authorize a single live compatibility check during apply.
# $options += '--probe'
$preview = python -B install.py preview @options | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Inspect the preview failure' }
$preview.preflight
$preview.probe_requested
$preview.changes
$preview.token
~~~

The bundled catalog describes local support. **Only a live request tests service access.** If approved, add `--probe` before preview and keep the same options for apply. Only confirmed apply sends one ephemeral, read-only, medium-effort request in an empty temporary repository. It must return `MODEL_TEST_SUCCESS` and complete token counts. Failure stops setup before writing to the game. This optional request consumes account allowance separately from any plan budget.

Read the file list. Preserve existing instructions or locally edited files when a collision is reported. Resolve the conflict in a reviewed migration and preview again. After approval, apply the exact preview.

~~~powershell
python -B install.py apply @options --confirm $preview.token
if ($LASTEXITCODE -ne 0) { throw 'Inspect installation status before continuing' }
Set-Location -LiteralPath $game
python -B Tools/BH/bh.py --version
git status --short
~~~

Expect `1.5.1`. Inspect `.bh/project.json`, `.bh/modules.json`, `AGENTS.md`, installed tools, agents and skills. Keep `.bh/runtime`, `.bh/install`, `.bh/local.json` and `.bh/scratch` private. The local installation receipt records the selected binary, version, SHA-256, model, effort levels and any probe counts. The installer leaves existing runner bindings in place.

**For automation**, pin the checked executable before planning. Repeat this after changing CLI builds. Skip this block for manual work.

~~~powershell
$checked = (Get-Content .bh/install/managed.json -Raw | ConvertFrom-Json).preflight
if ($checked.mode -ne 'codex') { throw 'Setup did not select an automated CLI' }
if ((Get-FileHash -LiteralPath $checked.executable -Algorithm SHA256).Hash -ne $checked.sha256) {
    throw 'Codex changed. Preview and apply again.'
}
python -B Tools/BH/bh.py bind codex $checked.executable --timeout 1200
if ($LASTEXITCODE -ne 0) { throw 'Inspect the binding error' }
~~~

Review line endings, protected paths and managed changes before committing. Open a fresh Codex session at the game root.

## 4. Choose a plan and budget

Run `python -B Tools/BH/bh.py preflight` and `python -B Tools/BH/bh.py inventory` for local repository and runner integrity. Have the producer approve one K13 milestone. Follow the [GitHub exchange](github/EXCHANGE.md) to validate, import, commit and publish the incoming package. Bind every required [verification runner](profiles/VERIFICATION.md) before planning.

**Optional coverage check** — Use an incoming package before import or the imported path below. The command validates K13 and shows the default review route, direct checks, indirect prerequisites and outstanding human observations. It does not create a plan or run tests. Inspect the listed blockers before proceeding.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py test-plan $package
if ($LASTEXITCODE -ne 0) { throw 'Inspect the K13 validation failure' }
~~~

Add `--json` for structured output. A missing tick label is a question for the reviewer. Inspect the assertion before declaring missing coverage. See the [quality guide](project-template/Docs/Harness/QUALITY.md) for a worked example.

### Choose the checks for this milestone

Run this read-only command from the game root with the same package path. It reports applicable risks, required check IDs and whether the **package** covers the policy. No target files are scanned.

~~~powershell
python -B Tools/BH/bh.py security $package
if ($LASTEXITCODE) { throw 'Inspect policy and package' }
~~~

| Situation | Before planning |
| --- | --- |
| No game policy | An inactive report is advisory. Proceed with ordinary checks or agree on the risks and add a policy first. |
| Game security in scope | Review the [security example](examples/security/README.md). Commit the game's approved threat model, assertions and file list at `Tools/Tests/Security/policy.json`. Protect that path in K13, map required checks and bind the [security runner](project-template/Docs/Harness/SECURITY.md). Resolve any inactive or incomplete coverage. |
| Required image, trace or engine report | Follow the [evidence guide](project-template/Docs/Harness/EVIDENCE.md). Pin the target and build with `bind --evidence` and declare every required sidecar. Use the [browser pilot](examples/playtest/README.md) for a separate rehearsal. |
| Interactive client or engine | Use an isolated copy. Follow the [runner guide](project-template/Docs/Harness/RUNNERS.md) to pin startup, simulation, endpoint and cancellation rules. Verify safe cleanup before accepting results. |

For an enabled policy, bind the built-in check and each project-specific prerequisite before planning. Use the same Python interpreter as the harness. Never use fixture approvals in a game.

~~~powershell
$py = python -c "import sys; print(sys.executable)"
$gate = 'Tools/BH/security.py'
& $py -B Tools/BH/bh.py bind SecurityPolicy $py --input $gate --input Tools/Tests/Security/policy.json '--' -B $gate
if ($LASTEXITCODE) { throw 'Inspect protected runner inputs' }
~~~

### Freeze the plan

For an ordinary two-unit feature, the following example gives each unit one initial worker call and leaves one call for a retry or optional review. The sample token limit is illustrative. Use the actual approved package path.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py plan $package --max-calls 3 --budget-tokens 100000
~~~

Check the displayed mode, model, limits, units and evidence obligations. Standard is the ordinary default. Higher-risk work can require Enhanced or Release and a separately attested review. Request `--mode economy` only for low-risk tasks. Changing a frozen choice requires a new approved plan.

**Limits apply before the next launch.** One call can exceed a token limit. Omit a limit to monitor that dimension only. Read [Usage](project-template/Docs/Harness/USAGE.md) before relying on a budget.

## 5. Run and review

After the producer authorizes the displayed plan, record the actual digest, approver and decision source.

~~~powershell
$plan = Read-Host 'Approved plan digest'
$producer = Read-Host 'Approver'
$source = Read-Host 'Decision reference'
python -B Tools/BH/bh.py approve --plan $plan --by $producer --source $source
~~~

Choose one execution path from the game root.

| Path | Command after approval | Next action |
| --- | --- | --- |
| Manual | `python -B Tools/BH/bh.py begin` | Implement one approved unit at a time. Run `verify` after each unit and once more for final closure. |
| Automated | `python -B Tools/BH/bh.py auto` | Run bounded worker sessions and local checks. Supply a review separately. |
| Automated with advisory review | `python -B Tools/BH/bh.py auto --review` | Allow one additional read-only Codex invocation for a verdict. Independent review still requires a separate assessment where mandated. |

~~~powershell
python -B Tools/BH/bh.py status
python -B Tools/BH/bh.py usage
~~~

After verification, inspect the named target and failed assertion. A measured `FAIL` may be repaired within the approved scope and budget. Stop on an unavailable capability (`BLOCKED`) or invalid evidence, timeout or unsafe cleanup (`ERROR`). Correct the environment and obtain fresh evidence. Never change a receipt to pass the check.

At review, record separate conclusions for the approved behavior and the quality of the implementation in the existing verdict evidence. Name the check or counterexample that changed the decision. Keep pending human criteria explicit. Run `python -B Tools/BH/bh.py check` on the final candidate. The coordinator rechecks the declared evidence at review, export and acceptance. Keep the original files locally and inspect redacted references before committing.

Follow [Operations](project-template/Docs/Harness/OPERATIONS.md) for review, return, reconciliation and producer acceptance. Every mode requires fresh evidence and a review. Execution never publishes or accepts automatically.

## 6. Recover an installation

For an interrupted or unwanted installation, stop active work and inspect the latest install journal. Use the matching token from the **last change**. A no-change preview does not replace that token.

~~~powershell
Set-Location -LiteralPath $dist
$token = Read-Host 'Last install transaction token'
python -B install.py rollback --target $game --confirm $token
~~~

Rollback checks installed files and backups, preserves later edits by stopping on conflicts, and retains local runtime and backups. Check Git status in the game, especially if the overlay's `.gitignore` was removed. Reconcile already shared changes through normal Git review.
