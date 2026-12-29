# Quick start · BH Codex Harness 1.3.0

Start in PowerShell at `bh-agentic-os/bh-codex-harness` in a trusted studio checkout. Use Python 3.12+ and Git. PowerShell 7 supports the wrapper scripts. Keep the game in a separate Git repository. The [offline rehearsal](examples/lab/README.md) walks through a working two-unit milestone without a model account.

**Upgrading from 1.0, 1.1 or 1.2.x?** Complete or archive active work with the old tools first. Preserve the checkout and its private `.bh` state. Follow steps 1–3 with the original project ID and synthetic setting. Existing project and catalog settings survive the upgrade. K13 and the game record version stay at `1.0.0`.

**New in 1.3.0** — Refresh the [Project instructions](chatgpt-project/INSTRUCTIONS.md) and [K12 handoff guide](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md). See manual pages 60–62 for the coverage map, review and [optional browser pilot](examples/playtest/README.md). The pilot runs outside production games. It needs no Codex login or model calls. Skip browser setup for ordinary work.

**Raven token baseline deferred.** The [frozen 1.2.0 study](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) remains available for a later authorized run. No benchmark or live probe is required to use 1.3.0.

## 1. Check the release

~~~powershell
$dist = (Get-Location).Path
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

Resolve failures before installation. Check skips against the [verification record](review/VERIFICATION.md). On Windows use a short checkout path and enable Git long-path support where needed.

## 2. Prepare the design Project

Create or refresh a ChatGPT Project for this game. Paste [INSTRUCTIONS.md](chatgpt-project/INSTRUCTIONS.md) into its instructions, add K01 through K14 from [Knowledge](chatgpt-project/Knowledge) and use [STARTERS.md](chatgpt-project/STARTERS.md) for the first task. Give the Project the game repository, accepted revision and decisions. Keep milestone approval in ChatGPT and local execution settings in the harness.

For Nakama work, read the [integration guide](project-template/Docs/Harness/NAKAMA.md) and try the [dedicated server example](examples/nakama/README.md). The opt-in `nakama/1` profile lives inside K13. Other milestones can omit it.

## 3. Install or upgrade one game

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

Expect `1.3.0`. Inspect `.bh/project.json`, `.bh/modules.json`, `AGENTS.md`, installed tools, agents and skills. Keep `.bh/runtime`, `.bh/install`, `.bh/local.json` and `.bh/scratch` private. The local installation receipt records the selected binary, version, SHA-256, model, effort levels and any probe counts. The installer leaves existing runner bindings in place.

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

At review, record separate conclusions for the approved behavior and the quality of the implementation in the existing verdict evidence. Name the check or counterexample that changed the decision. Keep pending human criteria explicit. Do not use unlisted screenshots as acceptance evidence.

Follow [Operations](project-template/Docs/Harness/OPERATIONS.md) for review, return, reconciliation and producer acceptance. Every mode requires fresh evidence and a review. Execution never publishes or accepts automatically.

## 6. Recover an installation

For an interrupted or unwanted installation, stop active work and inspect the latest install journal. Use the matching token from the **last change**. A no-change preview does not replace that token.

~~~powershell
Set-Location -LiteralPath $dist
$token = Read-Host 'Last install transaction token'
python -B install.py rollback --target $game --confirm $token
~~~

Rollback checks installed files and backups, preserves later edits by stopping on conflicts, and retains local runtime and backups. Check Git status in the game, especially if the overlay's `.gitignore` was removed. Reconcile already shared changes through normal Git review.
