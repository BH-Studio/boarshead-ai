# Operating a BH game checkout · 1.6.1.6

This guide is for the producer and coordinator. A scoped worker can start with [WORKER.md](WORKER.md). See [USAGE.md](USAGE.md) for mode selection, model controls, cost examples and recovery at a limit.

Run from the game root on a dedicated named branch with Python 3.12+ and Git. In the examples, `bh` means `python -B Tools/BH/bh.py` or `pwsh -File Tools/BH/Invoke-BH.ps1`. The following optional PowerShell helper stops on a failed coordinator command. It changes only the current shell.

~~~powershell
function Invoke-BHGame {
    & python -B Tools/BH/bh.py @args
    if ($LASTEXITCODE -ne 0) { throw 'BH stopped. Inspect the reported reason.' }
}
Invoke-BHGame --version
Invoke-BHGame preflight
Invoke-BHGame inventory
~~~

## Check the installed repository

Before planning, upgrading or exchanging a request, identify the checkout by its Git remote. The registered owner and repository must map to the exact case-sensitive project ID. The local registry, when present, lives at `Registry/BH-Framework-Registry.json`. Compare it with the approved master. From a 1.6.1.6 checkout use the helper above. For a standalone project omit the registry option.

~~~powershell
$release = Read-Host 'Absolute path to the approved distribution release.json'
$registry = Read-Host 'Absolute path to the approved framework registry JSON'
Invoke-BHGame preflight --release $release --registry $registry
Invoke-BHGame inventory
~~~

Preflight is a local diagnostic. Check the trusted manifest for payload and version drift. Review project settings and the editable module catalog separately from distribution hashes. A successful check leaves platform builds, actual dependency checkout revisions and GitHub publication to verify. See [target evidence](TARGETS.md) and [coordination](COORDINATION.md).

If an installed ID or target list is wrong, finish or archive active work with its original tools. Check the lock owner, open requests, prior decisions and pins. In the separate studio distribution follow INSTALLATION.md and preview with `--repair`. Review the complete proposed target set before applying. Preserve private state and historical evidence. A historical conflict requires a reviewed migration. Never edit receipts to force a match.

## One approved milestone

Use [the autonomous procedure](AUTONOMY.md) after the system decision and setup. Compare the actual producer decision with the handoff, exact branch and base, permitted files, evidence obligations, [routes and limits](USAGE.md#autonomous-profiles-for-handoff-and-run). A private packet or a K13 approval field alone carries no authority. Keep preparation and publication-only decisions narrow.

For execution, the trusted coordinator checks the digest, publishes only authorized handoff files and verifies the remote. It records the matching plan under the original decision. Run it in the foreground. Inspect `bh progress` from another terminal. Never start a second writer. A qualifying review can send findings through the same repair budget as test failures. Require full verification and a new reviewer for the changed candidate. Keep the local return and implementation uncommitted. Preserve mandated external review. Successful autonomous verification and local return end at ENGINEERING_COMPLETE. No approval, manual export or acceptance is required to close engineering. Keep optional human observations separate. Collect material decisions for one Designer report after completing safe independent work.

The following steps describe the **supervised or legacy path**. Skip duplicate approval, execution, review and export steps for autonomous runs. Use the separate return publication and acceptance steps only when authorized.

## Prepare and approve the work

Use [the quality guide](QUALITY.md) to map approved criteria to checks, units and human observations before freezing the plan. Run `python -B Tools/BH/bh.py test-plan FILE` against an incoming or imported package. This step is local and optional.

1. Inspect `.bh/project.json` for the game identity, targets, protected paths, limits, review policy, remote and synthetic flag. Compare `.bh/modules.json` with real ownership before the first milestone. Use `bh classify CAPABILITY --purpose capability` with `--title-policy` or `--host-api` where applicable. This produces a shortlist for design review.
2. In the game's ChatGPT Project, obtain approval for the system and its K13 milestone. Transfer the JSON outside the checkout. Run `bh validate FILE` and `bh import FILE`. Inspect the immutable package under `Docs/BH/Milestones/ID/rN/package.json` and the Project, Design, Architecture and Decisions pages. Send conflicts to ChatGPT for a new revision.
3. Inspect every executable, script, hook and dependency before running it. Bind each test by the package's runner ID. The coordinator pins the executable and each declared `--input`. For example, `bh bind Probe python --input Tools/Tests/observe.py --timeout 180 '--' -B Tools/Tests/observe.py` requires that reviewed helper in the game. Quote the separator through a PowerShell function. Keep build products in ignored scratch storage.
4. For automatic work, bind the exact CLI selected at installation, including after a change of binary. The installer preserves existing local bindings. Skip this step for manual work. The studio installer checks compatibility. Local preflight checks repository, configuration and runner integrity. Autonomous execution also checks its routes and account reserve.

~~~powershell
$selection = (Get-Content .bh/install/managed.json -Raw | ConvertFrom-Json).preflight
if ($selection.mode -ne 'codex') { throw 'Run the studio installer for automation first' }
if ((Get-FileHash -LiteralPath $selection.executable -Algorithm SHA256).Hash -ne $selection.sha256) {
    throw 'Codex changed. Recheck with the studio installer.'
}
Invoke-BHGame bind codex $selection.executable --timeout 1200
~~~

5. Inspect and commit the game inputs. Publish the exact branch and verify it on GitHub. For an existing branch use `bh publish --branch BRANCH --commit FULL_SHA --expected REMOTE_SHA` or ordinary Git with an independent read-back. Use `--expected new` only for a new remote branch. Synthetic rehearsals cannot publish. Never commit local runtime, installer state, scratch output, credentials or local bindings.
6. Choose [execution settings](USAGE.md) before planning. The following example allows up to four automatic calls. Replace the path and limits with the actual scope. A game plan requires a clean checkout matching the named remote branch.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
Invoke-BHGame plan $package --budget-tokens 100000 --max-calls 4
~~~

When the game has a [security policy](SECURITY.md), inspect `bh security FILE` before planning. Protect the policy and map actual risk checks in K13. Pin any [required evidence](EVIDENCE.md) and [runner lifecycle](RUNNERS.md) before planning. Test existing bindings with temporary profiles and no ambient credentials. Run installers and full scans separately.

Review the displayed base, effective mode, models, budgets, targets, paths, evidence and review obligations. Only after explicit authorization, run `bh approve --plan PLAN_DIGEST --by NAME --source DECISION_REFERENCE`. Replace all placeholders with the actual values. A change to frozen settings or runner bindings needs a new approved plan.

## Implement and verify

- **Manual.** Run `bh begin`. Implement the current unit within its declared paths. Run `bh check` and `bh verify` for each consecutive unit. Run `bh verify` once more after the final unit for complete verification. A diagnostic `bh verify --profile fast` never advances a unit.
- **Automatic.** Run `bh auto` after approval. Each unit attempt uses a fresh workspace-write Codex session. The controller checks its scope and runs the approved tests. `bh auto --review` explicitly requests an additional read-only advisory session at review. A required independent assessment remains a separate step.
- **Progress.** Use `bh status` for the phase and current subject and `bh usage` for the spend breakdown. See [budget recovery](USAGE.md#when-automation-stops) if the coordinator refuses another call.

Each check gets an empty `BH_RUN` directory and a fresh `BH_RESULT` path. Use `{run}` and `{result}` in bound arguments. JSON observations contain one `observations` array of measured strings. JUnit needs named executed cases with no skips, errors or failures. Output mode compares whole trimmed lines. Compute results from behavior, label the target and prove tests detect a failing control. Inspect raw logs privately when results conflict.

Keep portable framework code independent of game and platform code. Portable modules may use the framework and permitted modules. Title rules consume portable behavior. Headless authority consumes approved rules and portable layers. Providers implement framework interfaces. Host adapters compose dependencies. Reuse and configuration placements are read-only. Put writable configuration in a separately declared owner. Check resolved toolchain dependencies in addition to the built-in include checks.

For Nakama work use [NAKAMA.md](NAKAMA.md) for the `nakama/1` profile, architecture, review obligations and optional disposable relay probe. A transport probe cannot establish full gameplay integration.

## Review and return

At `REVIEW`, inspect the baseline, all changed and new paths, measured evidence and remaining human criteria. Use a separate reviewer when required. Keep the verdict JSON outside the game. The fields are `verdict`, `findings`, `criteria` and `evidence`. Include every criterion ID. A passing verdict requires an empty findings list.

Run `bh review FILE --candidate DIGEST --by NAME --source REF`. Add `--independent` only for an actual separate assessment with a verifiable reference. If an advisory verdict has already advanced to `READY_FOR_HUMAN_REVIEW`, proceed to the producer return.

1. Run `bh return` and inspect `Docs/BH/State/ID/rN/PLAN/latest.json` and all referenced files. Review output for secrets or private data. A blocked, failed, paused or pending return must identify the remaining work.
2. With separate authority to commit and publish the implementation, stage the candidate and generated records together. Create one ordinary commit atop the recorded head. Run `bh reconcile --commit FULL_SHA` and `bh inspect-return POINTER --commit FULL_SHA` using the relative pointer path with forward slashes. Publish separately and confirm the commit. Supply repository, branch, commit and pointer to ChatGPT. Keep the same trusted checkout for acceptance.
3. After the producer accepts the exact candidate, run `bh accept --candidate DIGEST --by NAME --source REF`. Add `--observations FILE` for human criteria. Supply a JSON object with each human criterion ID and its observed result. Run `bh return` again, then commit, reconcile, inspect and publish acceptance.
4. To update the accepted catalog, run `bh adopt --candidate DIGEST`. Review and commit the changed catalog separately. If catalog adoption is unnecessary, use `bh archive` after acceptance.

## Recovery

For autonomous plans follow [the handoff recovery procedure](AUTONOMY.md). Preserve the original decision, consumed budget and time constraints. Reconcile the remote and local state before retrying. These manual steps apply to supervised plans.

| Situation | Next step |
| --- | --- |
| Failed test | Inspect the evidence. In `FAILED`, use `bh repair` and retry the scoped work within the limits. Repeated failures or exhausted repairs can block the run. |
| Missing design decision | Use `bh change FILE` for a proposal tied to the current plan and criteria. Return it to ChatGPT. Wait for an approved revision. |
| Planned interruption | Use `bh pause` at a supported boundary and `bh resume --by NAME --source REF` after checking the checkpoint. A resume preserves spent calls and tokens. |
| Advisory session could not run | When the original verification still matches, the phase stays at `REVIEW`. Inspect `usage`, then supply a separate verdict. A failed launch still consumes its call slot. |
| Interrupted Codex session | A pending invocation reserves one slot and stops further launches. Confirm the child has exited, preserve evidence and check the current scope. Continue manually if safe or replan. |
| Stale lock | Verify that no writer or child is running. Preserve runtime and diffs privately. Have the producer remove only the stale lock. Check the subject before resuming. |
| Blocked or cancelled plan | Preserve evidence and user changes. Run `bh archive` for a blocked plan or `bh archive --cancel REASON` to cancel unfinished work. Restore a clean, reviewed baseline before replanning. |

Use a separate machine to review a committed return if helpful. Continue execution only with the original trusted runtime, pins and candidate bytes. Keep local backups private.

See [target validation](TARGETS.md) for optional cross-target measurements and exact engine report checks.

For supervised Nakama development checks, follow [LAN validation](NAKAMA-LAN.md). Ordinary chats and the coordinator never launch that procedure.

## Interface changes

For a screen or control, inspect the approved [screen brief](UI-SPEC.md) and the [UI verification guide](UI.md). Explicit UI and input paths add focused guidance to workers and reviewers. Directory-only ownership can require manual routing. Hints never grant authority or change verification.

## Shared dependencies

Before planning shared work, search the [registry](REGISTRY.md) and follow [the two-repository procedure](COORDINATION.md). Review open requests with `bh fmr list`. Include approved pins in the build and test inputs. If a missing dependency blocks the current unit, use the normal recovery path. Request records neither advance nor reorder the active plan.
