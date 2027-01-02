# Quick start · BH Codex Harness 1.6.1.6

**Start with one gameplay question.** If you have an idea, go straight to [the design Project](#2-prepare-the-design-project) and [prompt 01](PROMPTS.md#design-the-game). No installation is needed to design. If you want to see the commands work before using a game repository, try the [offline rehearsal](examples/lab/README.md).

**Already set up?** For a new milestone, use [one approval through verification](#one-approval-through-verification). For an older project [refresh Designer](#upgrade-notes), check the automatic installation and bind the selected CLI before planning. Do not upgrade an active plan.

| Where you are | What you do there | What you bring to the next step |
| --- | --- | --- |
| ChatGPT Project for one game | Decide the player experience and approve one system | Design decision, scope and testable behavior |
| Studio distribution in `boarshead-ai` | Verify the release and install into the separate game checkout | Game tools and project identity |
| Designer and trusted coordinator | Confirm owners, tests, destination and budget. Approve one milestone, handoff publication and execution. | One decision tied to a revision and branch |
| Codex in the owning checkout | Publish the approved inputs, implement, expand tests, review, fix and verify | Automatic engineering closeout or one report of unresolved work |
| Producer and Designer, when needed | Resolve deferred design choices together. Keep publication separate. | Revised decisions for affected work only |

Use the [prompt library](PROMPTS.md) for what to say. Run the PowerShell examples in a trusted terminal. Replace sample IDs and paths, check the result of each command and stop on errors. The game needs its own Git repository. Keep the studio distribution outside it.

**Setting up a framework?** Complete steps 0 and 1, then use [the framework installation example](INSTALLATION.md#set-up-a-framework-or-game) and [check both checkouts](INSTALLATION.md#check-both-sides-of-a-request). Skip the game design steps for installation. For a game with two targets, see [ER-LoM](INSTALLATION.md#configure-browser-or-external-work).

## 0. Prepare a Windows workstation

For development on Windows x64, start here once per PC. Open a regular PowerShell terminal as your normal user at the root of a trusted, full `boarshead-ai` checkout. Keep the [tools script](Install-BH-HarnessTools.ps1) with its [workstation folder](workstation/README.md) and the repository's sibling benchmark fixtures.

~~~powershell
Set-Location .\bh-agentic-os\bh-codex-harness
$report = Join-Path $env:TEMP ("bh-tools-" + [guid]::NewGuid() + ".json")
.\Install-BH-HarnessTools.ps1 -Install -ReportPath $report
if ($LASTEXITCODE) { throw 'Review the reported blockers before continuing.' }
~~~

**Building a Windows player?** Preview with `.\Install-BH-HarnessTools.ps1 -WindowsClient` and include `-WindowsClient` on the install command above. Check the [optional toolchain](workstation/README.md#windows-client-tools) before launching the [ship and gate lab](examples/windows/README.md). Follow the [Windows guide](WINDOWS.md) and [qualification checklist](evaluations/WINDOWS-1.6.1.5.md). The ordinary profile remains suitable for a browser client or portable library.

**To preview first**, run `.\Install-BH-HarnessTools.ps1` without switches from that harness folder. Windows PowerShell 5.1 can start setup. With `-Install`, WinGet can supply a missing PowerShell 7 before the full review. Use a separate terminal outside Codex, approve expected installer prompts, and reopen the terminal and editors after new tools are installed.

Setup inventories the workstation, installs missing tools, then checks the result. It reuses compatible newer versions and Visual Studio components. It can add missing C++ components to an existing Visual Studio. It accepts WinGet agreements and downloads missing lab dependencies. If a newer dependency conflicts with an exact pin, setup preserves it and reports the conflict. Read the [coverage, options and recovery steps](workstation/README.md) before changing an existing setup.

**PASS** means the requested checks passed. **HOLD** means inspect the private JSON report, resolve the listed issues and rerun. For manual game setup, use `-Install -SkipCodex`. For automation, save the reported native `codex.exe` path for `--codex` in [step 3](#3-install-or-upgrade-one-game). This step leaves the game untouched and makes no live model or multiplayer calls. Continue with step 1 from the same harness folder. On other platforms, begin at step 1.

Browser setup also verifies or provisions the local axe-core 4.14.1 scanner. Keep `$report` for [the UI exercise](#try-the-ui-exercise). For a UI-only rehearsal without a signed-in CLI use `-SkipCodex`. A full scan requires the approved file. See [workstation setup](workstation/README.md) for reuse and conflict handling.

## 1. Check the release

Before installation, open PowerShell 7 in `bh-agentic-os/bh-codex-harness`. Use Python 3.12+ with assertions enabled and Git. The test suite creates disposable repositories next to this folder. If this release is already verified, continue to setup. The [Windows validator](#windows-release-qualification), [LAN checks](#optional-nakama-check-on-a-development-lan) and [target pilots](#try-the-15-controls-before-installing) are separate exercises. Skip them for a routine first milestone.

**For a routine offline release check on any platform**, use these commands. Skip this repeat if the Windows validator just completed.

~~~powershell
$dist = (Get-Location).Path
python -B verify_release.py
if ($LASTEXITCODE) { throw 'Inspect the distribution' }
python -B -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw 'Inspect the test report' }
~~~

Resolve failures before installation. Check skips against the [verification record](review/VERIFICATION.md). For a shorter offline rehearsal run `python -B -m unittest discover -s tests -p test_security_flow.py -v` from the distribution. It exercises a denial, a duplicate reward, a failed policy and the corrected candidate. See the [test plan](evaluations/SECURITY-1.4.md). On Windows use a short checkout path and enable Git long-path support where needed.

## 2. Prepare the design Project

1. Create one ChatGPT Project for the game. Paste the contents of [INSTRUCTIONS.md](chatgpt-project/INSTRUCTIONS.md) into its Project instructions. Add all 14 files in [Knowledge](chatgpt-project/Knowledge) as Project sources, including the K13 JSON schema. The [starters](chatgpt-project/STARTERS.md) and [prompt library](PROMPTS.md) are for copying individual prompts.
2. Use [01–03](PROMPTS.md#design-the-game) to define the loop, compare alternatives and record your **system approval**. For an existing game supply its [locator](templates/PRODUCER.md#game-locator). For a new game say which records do not exist yet. ChatGPT can draft without them.
3. Use [04](PROMPTS.md#prepare-a-milestone) to describe one playable change, what to leave out and how to test it. Keep it in prose while the game, module owners or actual runners are unknown. Return to this Project with the setup results from step 4 before granting **milestone approval**.

**What crosses between tools?** K12 is the [handoff procedure](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md). K13 defines the [format](chatgpt-project/Knowledge/K13_MILESTONE.schema.json) for a single milestone file named `package.json`. Its version is `1.0.0` on harness 1.6.1.6. The game importer consumes the completed file. It cannot read a ChatGPT conversation. K14 adds [Nakama design guidance](project-template/Docs/Harness/NAKAMA.md) only when applicable.

## 3. Install or upgrade one game

For a new game, start with a game repository containing a first commit such as a README. Clone it and use a clean, named development branch such as `milestone/m01`. Ensure the configured remote (normally `origin`) points to that game. A first commit gives the coordinator a Git HEAD. An authorized publisher will need permission to publish the handoff before planning.

Run from the distribution root. The installer checks the Git remote and reads `Registry/BH-Framework-Registry.json` when present. Review the suggested ID. A registered project must match exactly, including case. Keep `--synthetic` for disposable rehearsals. For an upgrade finish or archive active work and read the [upgrade notes](#upgrade-notes).

**Choose automation at setup for a single kickoff.** The installer checks the selected CLI during preview and apply. The autonomous coordinator also verifies supported routes and weekly allowance before spending. An interactive Codex window cannot substitute for a bound executable.

| Installation choice | Behavior |
| --- | --- |
| Automatic | The installer looks for native Codex binaries on PATH and in common Windows desktop locations. Multiple candidates require an explicit selection. Use `--codex` with a full path to avoid picking the wrong version. |
| Manual | Use `--manual` instead of `--codex` for a manual project. No CLI or account is required. Repeat setup without `--manual` when adding automation. |
| Synthetic | Offline by default. Add `--auto-codex` or `--codex FULL_PATH` to check a native CLI. |

**Automation only.** BH requires native CLI 0.171.0 or later, ChatGPT sign-in and support for the selected profile. Autonomous review also needs options including `--no-read-memories`. The minimum version alone does not guarantee support. Without a profile the legacy setup checks `gpt-6.2-sol` at Low, Medium and High. Setup never updates the CLI or edits global configuration.

### Preview one installation

This example selects the Enhanced profile for recovery or shared contracts. For a supervised manual install use the alternate options line instead and omit CLI selection. Keep the separate live probe off unless authorized.

~~~powershell
$dist = (Get-Location).Path
$game = (Resolve-Path -LiteralPath (Read-Host 'Game Git root') -ErrorAction Stop).Path
git -C $game status --short --branch
if ($LASTEXITCODE) { throw 'Check the game path and branch' }
git -C $game remote
Get-Command codex.exe -All | Select-Object -ExpandProperty Source
$cli = Read-Host 'Absolute path to the reviewed native codex.exe'
$options = @('--target', $game, '--codex', $cli, '--profile', 'enhanced')
# Manual alternative, replacing the three lines above
# $options = @('--target', $game, '--manual')
# For a shared registry outside this checkout, uncomment the next line
# $options += @('--registry', (Read-Host 'Absolute path to approved registry JSON'))
# For a NEW dual-target project, uncomment the next line
# $options += @('--platform', 'native', '--platform', 'web')
# $options += '--probe'  # Only when all listed live probes are authorized
$preview = python -B install.py preview @options | ConvertFrom-Json
if ($LASTEXITCODE -or !$preview.token) { throw 'Inspect the preview failure' }
$preview | ConvertTo-Json -Depth 12
~~~

**Before applying**, check the destination, owner/name, role, exact project ID, targets and warnings. Fresh BHF and ER-LoM installs normally propose `native` and `web`. Other new projects generally start with `native`. Existing selections stay intact by default. Use `--remote` for an ambiguous remote and [the setup guide](INSTALLATION.md) for local repositories, custom IDs or repairs. A target declaration says where a project can run. Each module and build needs its own evidence.

The bundled catalog describes local support. A live call tests actual access. If authorized, include `--probe` in both preview and apply. Inspect `probe_calls` for a profile. Only confirmed apply performs metered checks, one per distinct route. Enhanced can use three requests for Astra High, Extra High and Max. Legacy setup without a profile uses one Sol Medium request. Probes count against account usage separately from any milestone. An autonomous launch checks the available routes with `model/list`. If that service is unavailable, it needs both a matching record of authorized probes and local catalog support. Access can still change. Never silently downgrade a route.

Read the file list. Preserve existing instructions or locally edited files when a collision is reported. Resolve the conflict in a reviewed migration and preview again. After approval, apply the exact preview.

~~~powershell
python -B install.py apply @options --confirm $preview.token
if ($LASTEXITCODE -ne 0) { throw 'Inspect installation status before continuing' }
Set-Location -LiteralPath $game
python -B Tools/BH/bh.py --version
git status --short
~~~

Expect `1.6.1.6`. Inspect `.bh/project.json`, `.bh/modules.json`, `AGENTS.md`, installed tools, agents and skills. Keep `.bh/runtime`, `.bh/install`, `.bh/local.json` and `.bh/scratch` private. For automated setup, the local installation receipt records the selected binary, version, SHA-256, model, effort levels and any probe counts. The installer leaves existing runner bindings in place.

**For automation**, pin the checked executable before planning. Repeat this after changing CLI builds. The example permits 45 minutes per Enhanced launch. Check [other ceilings](project-template/Docs/Harness/USAGE.md). Skip this block for manual work.

~~~powershell
$checked = (Get-Content .bh/install/managed.json -Raw | ConvertFrom-Json).preflight
if ($checked.mode -ne 'codex') { throw 'Setup did not select an automated CLI' }
if ((Get-FileHash -LiteralPath $checked.executable -Algorithm SHA256).Hash -ne $checked.sha256) {
    throw 'Codex changed. Preview and apply again.'
}
python -B Tools/BH/bh.py bind codex $checked.executable --timeout 2700
if ($LASTEXITCODE -ne 0) { throw 'Inspect the binding error' }
~~~

Review the installed tools, settings, protected paths and line endings. Commit the reviewed overlay to the game branch, including `.bh/.gitignore`, project and module records. Confirm private files are excluded before committing. Open a fresh Codex session at the **game root**. Finish one-time setup before basing a milestone on this branch.

**Optional one-time limit change.** Upgrades preserve old settings. For example, a project with 90 minutes, 1,200 seconds per agent and two repairs will restrict Enhanced. From a clean installed checkout, compare the proposal with project policy. If the existing lower limits are intentional, keep them and disclose them in Designer.

~~~powershell
python -B Tools/BH/bh.py configure-limits --mode enhanced
~~~

Only for an authorized project change, apply and inspect the diff.

~~~powershell
python -B Tools/BH/bh.py configure-limits --mode enhanced --apply
if ($LASTEXITCODE) { throw 'Inspect the proposed project settings' }
git diff -- .bh/project.json
~~~

Review, commit and publish approved setup changes separately. The automatic handoff requires a clean named branch whose starting commit matches the remote. Limit changes do not alter local runner timeouts or existing plans.

## 4. Choose a plan and budget

### Establish a real check

~~~powershell
$release = Join-Path $dist 'release.json'
python -B Tools/BH/bh.py preflight --release $release
if ($LASTEXITCODE) { throw 'Check project, release and runner integrity' }
python -B Tools/BH/bh.py inventory
if ($LASTEXITCODE) { throw 'Inspect the module catalog' }
~~~

`preflight` reports project ID, targets, HEAD, runner names and whether a plan exists. `inventory` shows the module catalog. Both lists can be empty on a new installation. If a plan already exists, inspect `status` and follow [recovery](project-template/Docs/Harness/OPERATIONS.md#recovery) before making changes.

A **runner** is an approved local tool that measures a game behavior. The installer supplies the coordinator. The game supplies the tests. Even manual execution requires a runner for each automated check.

- **Existing tests.** Review the executable, helper files and exact success criteria. Bind the test by a stable ID. See [verification profiles](profiles/VERIFICATION.md#bind-tools-locally) for CTest and Python examples.
- **No tests yet.** Use [05–06](PROMPTS.md#prepare-a-milestone) to identify the smallest check. Have the producer prepare and commit the reviewed test separately. Protect it from the unit that will implement the behavior. Confirm it can distinguish a failing control from a passing one. Keep the milestone in draft until this is possible.

For the fictional Orbit example, assume the game already has a reviewed `Tools/Tests/observe.py` that measures the timing of a shot and writes results to `BH_RESULT`. Run this only for such a helper. Pin additional dependencies with repeated `--input` options.

~~~powershell
python -B Tools/BH/bh.py bind ShotTiming python --input Tools/Tests/observe.py --timeout 180 '--' -B Tools/Tests/observe.py
if ($LASTEXITCODE) { throw 'Inspect the runner and dependencies' }
python -B Tools/BH/bh.py preflight
~~~

Share the current game locator, `.bh/project.json`, `.bh/modules.json`, runner IDs, expected observations and limits with the ChatGPT Project. Exclude local bindings and raw logs. With a new unpublished branch, supply the reviewed files directly and identify the local commit as unpublished.

### One approval through verification

1. **Prepare one decision.** With setup complete, use [prompt 07](PROMPTS.md#hand-off-to-codex). Designer shows one revision, owning repository, named branch, starting commit, exact handoff manifest, implementation scope, protected checks, human observations, review method and [effective limits](project-template/Docs/Harness/USAGE.md). List writable regression paths under the owning module in the affected K13 units. Bind trusted runners that execute new cases before kickoff. Keep protected baselines and expectations intact. A companion file never authorizes a new runner. If a protected checker itself is new, arrange reviewed setup first or choose a publication-only handoff before qualifying and binding it.
2. **Approve once.** Confirm the weekly policy. Warn at 25% remaining and pause new calls at 5%. Missing account data pauses a strict run. Only an explicit local fallback permits work under local limits alone when data is unavailable. A direct affirmative answer covers the milestone, import, handoff commit and push, and execution through verification. Keep a narrower answer narrower. Record the original actor, source, timestamp and decision ID. A file alone cannot grant permission.
3. **Transfer once if needed.** A connected, authorized coordinator can act directly. Otherwise use the single completed kickoff from prompt 09. It carries the original terms to the owning checkout. The following example shows what the coordinator runs, without a second approval.
4. **Receive the result.** Expect the verified local return, one consolidated design report or a technical blocker with its remedy. Review pre-existing external requirements separately. For successful engineering, skip manual steps below and go to [close the milestone](#close-the-milestone) only when ready to authorize implementation publication.

For one approved Enhanced run the coordinator uses the real external file, decision ID and applicable options. Example values below do not grant authority.

~~~powershell
python -B Tools/BH/bh.py handoff 'C:\Handoffs\M01\package.json' `
  --decision M01r1Decision --scope execute --mode enhanced `
  --reviewer isolated --reserve strict
if ($LASTEXITCODE) { throw 'Inspect the handoff stop' }
~~~

Inspect the summary, including protected files, actual limits and routes. Use `--asset Tests/...` once per authorized protected companion at the same relative path beside the external JSON. Use `--scope prepare` for private preparation only or `--scope publish` to stop after remote read-back. Use `--reviewer external` if required. The [coordinator guide](project-template/Docs/Harness/AUTONOMY.md) covers all options.

After comparing the summary to the original decision, supply the verified handoff digest from that trusted check. The execution command can **commit and push the handoff**. Keep the packet private. Never pipe an unchecked digest into this command.

~~~powershell
python -B Tools/BH/bh.py run --handoff .bh/runtime/handoffs/M01r1Decision.json `
  --approved VERIFIED_HANDOFF_DIGEST
~~~

Keep this foreground process running. From a second terminal at the same root, use `python -B Tools/BH/bh.py progress`. Recovery uses the same packet and trusted digest after reconciling the prior attempt. Never duplicate the writer. A clean one-unit run takes two launches, a writer and a qualifying reviewer. An in-scope review defect triggers correction, fresh verification and a new review within the same ceilings.

Codex fixes deviations from approved behavior, adds regression cases within the writable scope, confirms execution and repeats full verification and review. It holds material design changes, finishes safe independent work first and returns one report with impacts, options and deferred work. Technical obstacles are reported separately.

At ENGINEERING_COMPLETE the local return closes engineering automatically. No acceptance or closure prompt is required. Keep genuine HUMAN_PENDING observations separate. Required external engineering review still outstanding means incomplete. No automatic implementation commit, acceptance, catalog adoption, release or next milestone follows.

### Approve and import the handoff

**Supervised alternative.** Skip this manual import, plan approval and execution sequence for a combined run. Use [prompt 08](PROMPTS.md#hand-off-to-codex) to request only the approved K13 file. Store it outside the checkout. Import only with authority for that step. Run from the game root.

~~~powershell
$incoming = Read-Host 'Absolute path to the approved incoming package.json'
python -B Tools/BH/bh.py validate $incoming
if ($LASTEXITCODE) { throw 'Correct the package in the design Project' }
~~~

Read the reported blockers even on a successful validation. Resolve them before proceeding. After checking the identity and revision, import the approved package.

~~~powershell
python -B Tools/BH/bh.py import $incoming
if ($LASTEXITCODE) { throw 'Inspect conflicts. Preserve the existing revision.' }
git status --short
~~~

Compare the printed package digests. Inspect `Docs/BH/Milestones/M01/r1/package.json` and the generated pages for Project, Design, Architecture and Decisions under `Docs/BH`. Replace `M01/r1` below if your actual ID or revision differs. Preserve every published revision.

**Optional coverage check** — Use an incoming package before import or the imported path below. The command validates K13 and shows the default review route, direct checks, indirect prerequisites and outstanding human observations. It does not create a plan or run tests. Inspect the listed blockers before proceeding.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py test-plan $package
if ($LASTEXITCODE -ne 0) { throw 'Inspect the K13 validation failure' }
~~~

Add `--json` for structured output. A missing tick label is a question for the reviewer. Inspect the assertion before declaring missing coverage. See the [quality guide](project-template/Docs/Harness/QUALITY.md) for a worked example.

### Choose the checks for this milestone

Run this read-only command from the game root. It reports applicable risks, required check IDs and whether the **package** covers the policy. No target files are scanned. Read the report even on exit 0. An inactive policy can show both `active: false` and `ready: false`.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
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

First [commit and publish the approved inputs](github/EXCHANGE.md#inbound-path) and confirm the remote SHA matches your clean named branch. Use [prompt 10](PROMPTS.md#hand-off-to-codex) to check scope and costs. A real game needs that published handoff even in manual mode.

Freeze **one** plan. For the manual example, use the actual approved package path. Planning displays execution settings even when the human operator intends to launch no automated sessions.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py plan $package
if ($LASTEXITCODE) { throw 'Resolve planning prerequisites before approval' }
~~~

For a bounded automated plan, replace the plan command above with `python -B Tools/BH/bh.py plan $package --max-calls 3 --budget-tokens 100000` **before** freezing. These illustrative limits allow one initial call for each of two units plus one retry or optional review. Choose your own caps. The manual example sets no automatic limits.

Check the displayed mode, model, limits, units and evidence obligations. Standard is the ordinary default. Higher-risk work can require Enhanced or Release and a separately attested review. Request `--mode economy` only for low-risk tasks. Changing a frozen choice requires a new approved plan.

**Limits apply before the next launch.** One call can exceed a token limit. Omit a limit to monitor that dimension only. Read [Usage](project-template/Docs/Harness/USAGE.md) before relying on a budget.

## 5. Run and review

**Supervised or legacy path only.** After the producer authorizes the displayed plan, record the actual digest, approver and decision source.

~~~powershell
$plan = Read-Host 'Approved plan digest'
$producer = Read-Host 'Approver'
$source = Read-Host 'Decision reference'
python -B Tools/BH/bh.py approve --plan $plan --by $producer --source $source
if ($LASTEXITCODE) { throw 'Confirm the exact plan and decision' }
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

### From one unit to a reviewed candidate

For manual work, use [prompt 11](PROMPTS.md#implement-and-verify) after `begin`. From the producer terminal run the following after **each** unit. Leave the changes uncommitted during execution.

~~~powershell
python -B Tools/BH/bh.py check
if ($LASTEXITCODE) { throw 'Inspect scope' }
python -B Tools/BH/bh.py verify
if ($LASTEXITCODE) { throw 'Inspect the check results and phase' }
~~~

If the next action names another unit, repeat for that unit. If it says `verify final closure`, run `python -B Tools/BH/bh.py verify` **once more**. A one-unit milestone therefore needs two successful verification runs. The extra run checks the whole candidate and moves it to `REVIEW`. Automatic execution handles these runs itself.

At `REVIEW`, give the actual candidate digest, package, base, diff and evidence to the [reviewer](PROMPTS.md#review-the-candidate). A verdict covers every criterion, including pending human checks. If an advisory review already advanced the plan to `READY_FOR_HUMAN_REVIEW`, skip the duplicate review. A separately required independent assessment must still be recorded.

The producer saves the actual [verdict JSON](project-template/.bh/verdict.schema.json) outside the checkout. Record the review from the game root. Add `--independent` only for a genuine, separately attested assessment. If the review is unresolved, inspect the phase and follow [recovery](project-template/Docs/Harness/OPERATIONS.md#recovery).

~~~powershell
$verdict = Read-Host 'Full path to the reviewer verdict JSON'
$candidate = Read-Host 'Reviewed candidate digest'
$reviewer = Read-Host 'Reviewer identity'
$ref = Read-Host 'Reference to this assessment'
python -B Tools/BH/bh.py review $verdict --candidate $candidate --by $reviewer --source $ref
if ($LASTEXITCODE) { throw 'Inspect the review result and status' }
~~~

### Close the milestone

**Autonomous work ends at ENGINEERING_COMPLETE.** Keep the verified local result. There is no manual closeout step. The following steps apply only to supervised delivery or separately requested publication, playtesting or acceptance.

1. At ENGINEERING_COMPLETE or supervised READY_FOR_HUMAN_REVIEW, with separate authority to commit and publish the implementation, follow the [outbound procedure](github/EXCHANGE.md#outbound-path) once. Reuse an existing local return. The procedure covers `check`, `return` when needed, privacy inspection, a direct commit of the candidate and records together, reconciliation, inspection and separately authorized publication.
2. Give ChatGPT the [confirmed locator](templates/PRODUCER.md#game-locator) including the exact State pointer printed by `return`. Use [18–20](PROMPTS.md#return-to-chatgpt). Play the exact candidate and record actual observations. Keep the original checkout for acceptance.
3. **If revision is needed**, preserve the evidence. Follow [recovery](project-template/Docs/Harness/OPERATIONS.md#recovery) and approve a new revision for changed scope. Leave the existing revision intact.
4. **If accepted**, use the [acceptance procedure](github/EXCHANGE.md#record-acceptance) to record the decision against the candidate, export the updated return and repeat the publication checks. Then adopt the reviewed module catalog or archive the plan. Acceptance does not release the game.
5. Take the accepted commit and latest State pointer back to the Project. Use [21–22](PROMPTS.md#return-to-chatgpt) to resume or choose the next milestone. Reuse the existing installation. Check the catalog and bindings before repeating step 4.

## 6. Recover an installation

For an interrupted or unwanted installation, stop active work and inspect the latest install journal. Use the matching token from the **last change**. A no-change preview does not replace that token.

~~~powershell
Set-Location -LiteralPath $dist
$token = Read-Host 'Last install transaction token'
python -B install.py rollback --target $game --confirm $token
~~~

See the [rollback and recovery checklist](INSTALLATION.md#change-targets-and-recover-safely). Rollback checks installed files and backups, preserves later edits by stopping on conflicts, and retains local runtime and backups. Check Git status in the game, especially if the overlay's `.gitignore` was removed. Reconcile already shared changes through normal Git review.

## Upgrade notes

**New in 1.6.1.6** · Finish or archive older plans with their original tools. Never change an active plan's review, limits or bindings. Preserve earlier publication-only stops. Use step 3 to preview a managed upgrade. Intact tracked 1.6.1.5 installations without a receipt can use the [reviewed repair](INSTALLATION.md#upgrade-or-correct-an-identity). Replace [Project instructions](chatgpt-project/INSTRUCTIONS.md), [K12](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md) and any copied [starters](chatgpt-project/STARTERS.md). Remove obsolete duplicates. Keep all 14 files and K13 1.0.0. Updating the repository does not update an existing ChatGPT Project. In a fresh Designer chat confirm it proposes one milestone decision and honors “publish and stop” before authorizing live work.

**New in 1.6.1.5** — Finish or archive work with the original tools. Preview the direct upgrade in step 3. An intact tracked 1.6.1.3 or 1.6.1.4 install without a current local receipt can use the reviewed repair procedure below. Preserve the project ID, target list and module catalog. Refresh the ChatGPT Project instructions, K01, K08, K09 and K12. Keep all 14 files and K13 at 1.0.0. The new Windows skills load on demand. Bind a `windows-client` check under the existing `native` target and keep a separate `web` check where applicable.

**New in 1.6.1.4** - Use [case 5 for an upgrade and case 6 for an incorrect ID](INSTALLATION.md#upgrade-or-correct-an-identity). Omit identity and target overrides during routine upgrades. A fresh tracked clone or stale private receipt may need `--repair`. Keep the receipt and backups private. Use [case 7](INSTALLATION.md#change-targets-and-recover-safely) for a deliberate target change. Pass the same options for preview and apply. If a repair requests a history review, inspect the affected records and bind the acknowledgment to the reported digest. This release requires no K13 or knowledge format change.

**Upgrading from 1.0 through 1.6.1.5?** Complete or archive active work with the old tools first. Preserve the checkout and its private `.bh` state. Follow steps 1–3 with the original project ID and synthetic setting. Existing project and catalog settings survive the upgrade. K13 and the game record version stay at `1.0.0`.

**Direct upgrade from 1.6.1.** Use the original managed checkout. Preview the current distribution directly, then apply the reviewed changes in step 3. Include K01 along with the 1.6.1.2 Project updates below. A fresh clone normally lacks the private `.bh/install/managed.json` receipt. Use the original managed checkout for older versions. A clean tracked overlay can be adopted only when it matches a supported release. Resolve other collisions through a reviewed migration. Keep existing edits and avoid inventing a receipt.

**New in 1.6.1.3** — Refresh the Project instructions, K08 and K12. Upgrade both sides before opening a 1.1.0 registry. Keep the original snapshot with any open request. A 1.0.0 registry still works. Never copy a planned row into the installed local catalog as implemented code.

**New in 1.6.1.2** — Refresh the Project instructions, K08, K09 and K12. Preview and apply the upgrade to each participating checkout separately. Existing project and module records are preserved. Keep K13 at 1.0.0. Back up any private exchange records before changing worktrees. Read [the handoff guide](project-template/Docs/Harness/COORDINATION.md).

**New in 1.6.1.1** — Update the ChatGPT Project instructions and replace K01, K08, K09 and K12. Keep all 14 knowledge files and K13 version 1.0.0. Preview and apply the upgrade from step 3. Review any edited managed files before retrying, then rebind changed tool inputs. The new skills load on demand. Existing game checks retain their meaning.

**New in 1.6.1** — For an existing 1.6.0 ChatGPT Project refresh K08, K09 and K12. The same K13 format applies. Preview the new overlay before applying it. Review any active bindings and renew changed pins before approving a new plan. Use [prompts 28 and 29](PROMPTS.md#verify-gameplay-and-design) and [manual pages 81–84](BH-Codex-Harness-Manual.pdf). The [fleet and browser exercises](#try-the-fleet-and-browser-exercises) stay optional.

**From 1.6.0** — Use [prompts 26 and 27](PROMPTS.md#choose-and-test-a-pattern) to select a design and check its failure modes. Try the [C++ and replay exercises](#try-the-16-engineering-checks) from the distribution. See [manual pages 78–80](BH-Codex-Harness-Manual.pdf) and the [validation plan](evaluations/ENGINEERING-1.6.md). Existing milestones keep their approved checks. Adding a required check needs a reviewed plan.

**From 1.5.1** — Run a [supervised Nakama health or relay check](project-template/Docs/Harness/NAKAMA-LAN.md) against one approved development endpoint. The optional test verifies reconnect, client-side duplicate handling and removal of its own test accounts. See [manual pages 75–77](BH-Codex-Harness-Manual.pdf) and the [validation plan](evaluations/NAKAMA-1.5.1.md). Your approved profile stays outside the repository. No automatic server connection or model session is added.

**From 1.5.0** — Run a portable C++ replay, check Three.js flight controls or convert approved engine and multiplayer reports into observations. See [manual pages 69–74](BH-Codex-Harness-Manual.pdf) and the [validation plan](evaluations/TARGETS-1.5.md). The helpers run only when selected. Everyday chats need no additional model calls, browser, compiler or game service.

**Existing ChatGPT Project** — Refresh the [Project instructions](chatgpt-project/INSTRUCTIONS.md), [K08 architecture](chatgpt-project/Knowledge/K08_ARCHITECTURE_SCALING_REUSE_AND_INTEGRATION.md), [K09 validation](chatgpt-project/Knowledge/K09_VALIDATION_RED_TEAM_TESTING_AND_QUALITY_GATES.md), [K12 handoff guide](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md) and, for multiplayer, [K14](chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md). Keep K13 unchanged. Pages 63–68 cover the inherited security, evidence and Windows controls.

**Before reusing a binding**, check where its dependencies and reports live. Local checks now run with a temporary profile and limited environment. Declare required traces, images and engine reports before planning. Move incidental output outside the private check folder. Preserve old receipts for history and rerun any capture claim with a fresh plan.

**Live token baseline deferred.** The [frozen 1.2.0 study](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) remains available for a later authorized run. The manual path needs no benchmark or live probe.

## Windows release qualification

**For Windows validation**, start at the distribution root in a clean, up-to-date Git checkout. Use native Windows Python 3.12+ and PowerShell Core 7.2 or newer. The optional readiness check reports capability gaps without installing anything.

~~~powershell
python -B readiness.py
~~~

To run Windows validation, including the [entire release suite](evaluations/release_tests.json) and all four browser pilots, use the following single command. The browser option allows downloads of pinned packages, Chromium and axe-core into temporary storage. The game fixture runs offline. No live Nakama server is required.

~~~powershell
python -B validate_windows.py --with-browser
~~~

The command prints the private evidence directory. Read `validation.md` and `summary.json`. A blocked capability, skipped case or failed assertion leaves sign-off on hold. A denied symlink test requires an approved host with symlink support. Keep Windows protections in place. See the [runbook](evaluations/WINDOWS-1.4.1.md) for an existing offline browser setup.

## Optional validation

Choose an exercise only when it answers a specific question. An existing verified relay needs no repeat for an ordinary milestone.

### Try the UI exercise

Open [Vesper](examples/ui/index.html) locally in a browser to try the HUD. Press H to take damage. The gauge and number must agree. Escape opens the flight menu. Change HUD scale and high contrast, return to flight, then reload and check the saved preferences. Use the [pilot instructions](examples/ui/README.md) for details.

For the automated demonstration, start in the distribution with the report from step 0. In a new terminal set `$report` to its printed JSON path. Use the reported paths only after reviewing them.

~~~powershell
$tools = (Get-Content -Raw -LiteralPath $report | ConvertFrom-Json).Tools
$out = Join-Path $env:TEMP ("bh-ui-" + [guid]::NewGuid())
& $tools.BrowserPython -B examples/ui/run.py --browser $tools.Chromium --axe $tools.Axe --out $out
if ($LASTEXITCODE) { throw 'Inspect the UI evidence' }
Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json')
~~~

Expect `PASS`, 90 verified PNGs, `axe_checked` true and exactly the [six deliberate faults](evaluations/UI-1.6.1.1.md). Inspect any incomplete scan items manually. Simulated pad commands exercise the menu logic. Test a physical device separately.

For a real game use [prompts 30–32](PROMPTS.md#design-and-test-ui), the [screen brief](project-template/Docs/Harness/UI-SPEC.md) and the [UI adapter](project-template/Docs/Harness/UI.md). Approve the displayed text, state, visual and human checks separately. See [manual pages 85–90](BH-Codex-Harness-Manual.pdf).

### Try the fleet and browser exercises

From the distribution root use a trusted C++17 compiler and linker. Run `python -B examples/fleet/run.py --compiler clang++` or select `g++`. Check the [expected clean and faulty outcomes](examples/fleet/README.md).

For a standalone browser run, use the [isolated setup](examples/playtest/README.md) to obtain the Python and Chromium paths. Then run this in PowerShell.

~~~powershell
$out = Join-Path $env:TEMP ('bh-combat-' + [guid]::NewGuid().ToString('N'))
& $py -B examples/combat/run.py --browser $browser --out $out
if ($LASTEXITCODE) { throw 'Inspect the combat evidence' }
Get-Content -Raw -LiteralPath (Join-Path $out 'summary.json')
~~~

Inspect the [combat matrix](examples/combat/README.md). Two clean cases must pass and all five faults must produce their exact failures. Bind a [game-owned browser check](project-template/Docs/Harness/BROWSER.md) separately. Synthetic results do not establish game acceptance.

### Try the 1.6 engineering checks

From the distribution in PowerShell, use an approved Clang toolchain with clang-tidy, the wasm32 backend, wasm-ld and Node.js. Each exercise uses disposable fixtures and runs without a game or online service.

~~~powershell
python -B examples/engineering/run.py --compiler clang++ --tidy
if ($LASTEXITCODE) { throw 'Inspect the C++ diagnostics' }
$out = Join-Path $env:TEMP ("bh-replay-" + [guid]::NewGuid().ToString("N"))
python -B examples/gameplay/run.py --out $out
if ($LASTEXITCODE) { throw 'Inspect the gameplay evidence' }
Get-Content (Join-Path $out "summary.json")
~~~

Check for a clean pass on both targets and the deliberate one-tick delay detected only at tick 10. The [engineering guide](examples/engineering/README.md) covers GCC and sanitizers. A [native-only replay](examples/gameplay/README.md) leaves WebAssembly untested. Use the [C++](project-template/Docs/Harness/CPP.md) and [gameplay](project-template/Docs/Harness/GAMEPLAY.md) instructions to bind a game check separately.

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

## Coordinate framework work

Run [case 8](INSTALLATION.md#check-both-sides-of-a-request) on both installations first. Resolve identity, payload and catalog drift before opening a request. A game and a framework have distinct registered IDs. Requests must share at least one target with the requester. The provider must declare every requested target before receiving. Check the module itself separately. A dual-target repository can host a native-only module.

**Using an existing catalog** — From an installed checkout, supply explicit paths. Pick the owner ID from the search result. In a planned match, request creation at that owner's registered path. Only implemented entries can be pinned. Keep the game lock unchanged until integration passes.

~~~powershell
$master = Read-Host 'Full path to the foundation registry JSON'
$copy = Read-Host 'Full path to the provider registry JSON'
python -B Tools/BH/bh.py registry check $master
python -B Tools/BH/bh.py registry compare $master $copy
if ($LASTEXITCODE) { throw 'Reconcile snapshot versions first' }
python -B Tools/BH/bh.py registry search $master 'flight assist'
$owner = Read-Host 'Exact framework owner ID'
python -B Tools/BH/bh.py registry owner $master $owner
~~~

**Offline rehearsal**

Start with this command in the harness distribution. It uses temporary Git repositories and the supplied synthetic registry. No account, live game or model call is needed.

~~~powershell
python -B examples/coordination/run.py
~~~

Look for PASS, identical provider and consumer commit IDs and `ignored_later_revision: true`. The [rehearsal](examples/coordination/README.md) deliberately adds a broken commit after delivery.

1. Use step 3 to install the overlay in each participating checkout, with distinct project IDs. Open the game and framework in separate VS Code windows. One person can alternate between sessions. Limit each checkout to one writer.
2. Use the approved private snapshot in `Registry/BH-Framework-Registry.json` in the foundation checkout. Compare any local mirror with this copy before starting. Preserve the original snapshot for each exchange. For studios without a registry, start with [the fictional example](examples/coordination/registry.json) in private versioned storage and replace its sample data.
3. In the game checkout, check the [registry](project-template/Docs/Harness/REGISTRY.md), inspect the existing API and reuse it if it fits. For new work adapt [the request example](examples/coordination/request.json). Use the real capability and module ID in place of Orbit.

~~~powershell
$registry = 'D:\Studio\Coordination\registry.json'
python -B Tools/BH/bh.py registry check $registry
python -B Tools/BH/bh.py registry search $registry 'orbit sampling'
python -B Tools/BH/bh.py registry impact $registry Orbit
python -B Tools/BH/bh.py fmr request $registry D:\Studio\Coordination\request.json
python -B Tools/BH/bh.py fmr list
~~~

4. Follow [the transfer instructions](project-template/Docs/Harness/COORDINATION.md#2-transfer-and-receive) for each hop. The producer carries a copy of one packet and confirms the digest separately. The framework returns its revision and evidence. The game tests that exact pin and returns its result. Review the proposed registry change in private storage.
5. Keep normal approval, verification and return steps in each repository. No automatic dispatch, issue publication or live registry mutation occurs. See [prompts 33–35](PROMPTS.md#coordinate-a-framework-change), [private issue tracking](github/EXCHANGE.md#optional-private-issue-for-a-framework-request) and manual pages 91–95.
