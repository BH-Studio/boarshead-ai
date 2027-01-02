# Autonomous milestones

## One decision in Designer

For a new milestone, approve the work once. The coordinator can publish the handoff, implement, test, obtain a separate assessment and correct findings within that decision. You receive a local engineering result or one specific blocker. Keep the foreground process running.

### Prepare the decision

First approve the system design. Refresh the Designer Project instructions from chatgpt-project/INSTRUCTIONS.md. Replace K12 and any copied starters. Keep all 14 knowledge sources, including K13 version 1.0.0. Updating the Git repository alone leaves an existing Project unchanged.

Use prompt 07 in PROMPTS.md. Resolve dependencies and missing evidence before asking. Choose the repository that owns the work. A framework milestone belongs in its provider checkout and confers no permission to change a consumer or promote a module.

| Show the producer | Include in the decision |
| --- | --- |
| Destination | Project, owner/repository, branch, full base SHA, ID and revision |
| Handoff | Canonical K13 package, projected pages and protected companions |
| Engineering | Units, writable paths, exclusions, targets and measured criteria |
| Review | Isolated machine or required external assessment, plus human checks |
| Resources | Model routes, efforts, limits, Max eligibility and weekly reserve |

### Ask once

"Approve this milestone, publish its handoff to the listed repository and branch, and run Codex through verified completion under these terms?"

A direct "Approved" covers those steps. Record the actual decision ID, actor, source and zoned time. Keep the execution policy alongside K13. Verify the later commit and plan against the decision. A generated file, digest or chat summary cannot grant permission by itself.

### Choose the right path

For a new autonomous run, use pages 110-113. For supervised delivery use pages 22-36. The older plan and advisory examples on pages 48-53 and legacy setup on page 57 apply to those commands. Existing plans keep their original installation, restrictions, bindings and budgets.

> Honor "prepare only" or "publish and stop" literally. A later decision to execute an already published, limited handoff follows supervised plan approval. Never reopen a stopped revision on the strength of design approval.

## Set up the owning checkout

Complete this once on an idle checkout. Back up local state. Use the installer in the trusted distribution with Python 3.12+, Git and PowerShell 7. The CLI must support the selected profile, including isolated review. Sign in with ChatGPT. A working chat alone does not bind the CLI.

### Select the reviewed native executable

~~~powershell
$game = Read-Host 'Absolute path to the owning Git checkout'
$cli = Read-Host 'Absolute path to the reviewed native codex.exe'
$options = @('--target', $game, '--codex', $cli, '--profile', 'enhanced')
$preview = python -B install.py preview @options | ConvertFrom-Json
if ($LASTEXITCODE -or !$preview.token) { throw 'Inspect the preview' }
$preview | ConvertTo-Json -Depth 12
~~~

Review the repository, targets, route list, warnings and files. Include --no-max before preview if excluding conditional Max. Use the same options for apply. A separately authorized --probe spends real allowance at apply, up to three distinct model and effort pairs for Enhanced with Max.

~~~powershell
python -B install.py apply @options --confirm $preview.token
if ($LASTEXITCODE) { throw 'Inspect the installer journal' }
Set-Location -LiteralPath $game -ErrorAction Stop
git status --short
~~~

### Check the installed limits

Review and commit the authorized overlay before applying settings that require a clean checkout. Upgrades preserve existing limits. Preview the project change first.

~~~powershell
$bh = 'Tools/BH/bh.py'
python -B $bh configure-limits --mode enhanced
~~~

Only apply a reviewed limit change. Pin the same checked CLI. The example permits 45 minutes per Codex launch. Test timeouts are separate.

~~~powershell
python -B $bh configure-limits --mode enhanced --apply
if ($LASTEXITCODE) { throw 'Check project limits' }
python -B $bh bind codex $cli --timeout 2700
if ($LASTEXITCODE) { throw 'Check executable and binding' }
~~~

> Bind trusted test runners before execution. Review and synchronize approved setup changes. Start from a clean named branch matching its remote. Never commit local bindings, installer receipts or runtime state.

## Select a profile and reserve

Match the risk to the smallest permitted mode. Enhanced is a starting point for input recovery, flight dynamics and shared contracts. Honor the higher review requirement when policies differ. Keep Standard speed. All modes preserve the same approved checks.

### Autonomous routes

| Mode | Writer | Correction | Separate reviewer |
| --- | --- | --- | --- |
| Economy | Sol Medium | Sol High | Sol High |
| Standard | Sol High | Astra High | Astra High |
| Enhanced | Astra High | Astra Extra High | Astra Extra High |
| Release | Astra Extra High | Astra Max | Astra Max |

Sol means gpt-6.2-sol. Astra means gpt-6.3-astra. Extra High maps to xhigh. Enhanced may use one approved Max correction for a new reproducible cross-system failure after Extra High. No extra rounds come with it. Match --no-max on installation and handoff when excluding it. Stop on unsupported routes.

### Ceilings for one unit

| Mode | Repairs | Launches | Total minutes | Per launch |
| --- | --- | --- | --- | --- |
| Economy | 1 | 4 | 60 | 20 min |
| Standard | 2 | 6 | 120 | 30 min |
| Enhanced | 3 | 8 | 240 | 45 min |
| Release | 3 | 8 | 360 | 60 min |

Use (units + 1) x (repair rounds + 1) for whole-candidate replay. Two Enhanced units may need twelve launches. A clean one-unit run uses two. Count failed launches, reserve the remaining units and final review, and share one repair allowance across test and review failures. The shortest applicable project, role, binding and remaining time limit wins.

### Weekly allowance

Warn at 25% remaining. Pause new calls at 5% remaining. Strict reserve also pauses if the weekly reading is unavailable. Only explicit local fallback permits proceeding under local limits alone when data is missing. Both policies respect a known low balance.

> Monitor raw input plus output tokens separately. A token cap is checked between launches. Concurrent activity or an in-flight call can cross the reserve. No credit balance is guaranteed. Never change billing or switch to an API key.

## Publish the handoff and run

Use a connected trusted coordinator or transfer prompt 09 once to Codex in the owning checkout. If a private packet already exists, reuse it. This example assumes execution permission for Enhanced with isolated machine review, conditional Max and strict reserve.

### Prepare the private handoff

Keep the incoming K13 JSON outside the checkout. Use its actual producer, decision reference and zoned timestamp. Substitute the real path and decision ID. A unique ID starts with a letter and uses up to 80 letters, digits, hyphens or underscores.

~~~powershell
$bh = 'Tools/BH/bh.py'
$package = 'C:\Handoffs\M01\package.json'
python -B $bh handoff $package --decision GameM01R1 --scope execute `
  --mode enhanced --reviewer isolated --reserve strict
if ($LASTEXITCODE) { throw 'Inspect the handoff stop' }
~~~

For new protected companions add --asset Tests/Approved/cases.json once per exact file. Use the same relative path under the incoming directory. New scripts never become trusted runners automatically. Select --reviewer external for mandatory outside assessment. Use --reserve local only if the decision allows that fallback.

| Scope | Authorized effect of run |
| --- | --- |
| prepare | Validate and retain a private preview. No tracked changes. |
| publish | Import, commit, push and verify the handoff. Stop before execution. |
| execute | Publish the handoff and continue through engineering and local return. |

### Launch under the original decision

Compare the preview with the authorized repository, branch, base, manifest, units, protected checks, reviewer and effective limits. Supply the checked preview digest through the trusted launcher. This is an operational check. Do not ask for the same decision twice.

~~~powershell
python -B $bh run --handoff .bh/runtime/handoffs/GameM01R1.json `
  --approved VERIFIED_PREVIEW_DIGEST
~~~

The coordinator commits only the approved inputs, pushes to the named branch and confirms the remote commit and content before starting implementation. It links the execution plan to the original decision. Preserve normal repository rules and stop on conflict.

> Keep this process running in the foreground. A second terminal can read progress. Never start a second writer or use an unverified digest from a file, issue or agent response.

## Review, recovery and completion

Use this read-only command from a second terminal at the owning checkout. Check the task and latest snapshot time. The coordinator retains the writer lock.

~~~powershell
python -B Tools/BH/bh.py progress
~~~

### What happens after the tests pass

The coordinator verifies each unit, then the complete candidate. An authorized isolated reviewer receives the package, changed and new source, baseline, measured results and outstanding findings as text. The reviewer has no writer conversation or tools. A fresh machine assessment can share the model's blind spots. Use external review for binary or oversized material, mandatory outside assessment or evidence the packet cannot establish.

| Result | Next action |
| --- | --- |
| PASS | Require all criteria, resolved findings and matched reviewer evidence. |
| ISSUES | Repair in scope, repeat full verification and obtain a fresh review. |
| BLOCKED | Preserve evidence. Report the obstacle and the decision or remedy. |

A green suite can miss an input recovery defect. If review identifies a stale command after device loss, send its location and reproducer to the writer. Check the correction without weakening protected cases. Reassess every open finding against the new candidate.

### Recover once, without duplicate work

After an interruption confirm child exit, check the lock owner and reconcile the branch, commit, files, bindings and spent calls. Retry the original run command only at a safe checkpoint. A completed push is verified and reused. Never clear state to restore time or calls. Repeated failure, unchanged repair, unavailable proof and exhausted budgets need resolution.

### Read the outcome

Engineering verified requires a matching full receipt, a qualifying review and the completed local return. Read the State pointer under Docs/BH/State/ID/rN/PLAN/latest.json. At READY_FOR_HUMAN_REVIEW, list HUMAN_PENDING observations for the producer. An outstanding mandatory external engineering review means work remains incomplete.

> The grant ends at the local result. Keep implementation commits and publication, acceptance, catalog changes, merge, deployment, release and the next milestone separate. For an authorized outbound transfer use pages 33-36.
