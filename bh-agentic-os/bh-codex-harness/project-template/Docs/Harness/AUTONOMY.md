# One approval for a milestone

Use a dedicated, trusted checkout on the owning repository's named branch. This is an opt-in path in 1.6.1.6. The supervised commands in [Operations](OPERATIONS.md) still work. Synthetic projects use a local fixture commit and never push or query an account.

## Set up one checkout

Before a milestone, install or upgrade the matching release and refresh the Designer instructions and knowledge. Use the installer with `--profile enhanced` and the selected native Codex executable. Preview and apply the same installation options. An optional `--probe` on confirmed apply requests real, metered model calls. Check the exact roles in the preview. Keep the settings in a trusted checkout. A project configured for manual use needs a qualified CLI first.

~~~powershell
$bh = 'Tools/BH/bh.py'
python -B $bh configure-limits --mode enhanced
# After checking the proposed project change, on a clean idle checkout
python -B $bh configure-limits --mode enhanced --apply
$cli = (Get-Content .bh/install/managed.json -Raw | ConvertFrom-Json).preflight
if ($cli.mode -ne 'codex') { throw 'Install with a reviewed Codex executable' }
python -B $bh bind codex $cli.executable --timeout 2700
~~~

Inspect, commit and synchronize the project settings during setup. Bind all approved test adapters locally. Use the trusted preflight and review the pinned tools before executing. A missing runner never gives permission to execute a script supplied in an incoming package. See [Usage](USAGE.md) for profiles, rates and limits. Do not upgrade a checkout with an active plan.

## Include regression coverage in the kickoff

Designer lists writable test files or directories under approved module roots in each relevant K13 unit's paths. Keep trusted runners, baseline fixtures and expected results protected. Check before kickoff that a bound runner actually executes added cases. A handoff companion under a protected path is never a writable regression file.

For example, a device loss may leave a stale input command. If approved recovery already clears that command, fix it and add loss, reconnection and neutral-state cases. Exercise those cases with the pinned checks and record measured outcomes. No additional approval is needed for a fix that preserves approved behavior, regardless of severity or code size.

## Prepare the decision

The trusted coordinator can stage an external K13 draft with the exact proposed paths, checks, role settings and limits. Carry the real producer's approval identity, source and zoned timestamp in the final K13 package. When a draft precedes approval, finish those metadata fields from the actual response and compare the final summary to what was presented. Never invent approval records. Store the decision in the trusted producer channel. Supply one unique ID for that response.

~~~powershell
$bh = 'Tools/BH/bh.py'
$package = Read-Host 'Absolute path to the approved K13 package'
python -B $bh handoff $package --decision GameM01R1 --scope execute `
  --mode enhanced --reviewer isolated --reserve strict
~~~

The command validates and prints JSON. It saves a private, immutable preview under `.bh/runtime/handoffs/GameM01R1.json`. Select the target by running in the right checkout. Confirm the displayed owner, branch, expected base, units, criteria, allowed manifest, effort choices, caps, review method and fallback are within the producer's decision. The preview contains neither a password nor permission to act. The private file itself can contain unpublished designs. Keep it out of Git.

- `--scope prepare` is private preparation only. `publish` covers import, handoff commit and push. `execute` covers those steps plus the bounded run. Never expand “publish and stop” into execution.
- Repeat `--asset Tests/Approved/cases.json` for each new companion under the package's own protected Tests paths. Source paths are relative to the incoming file's directory. Existing files must match. Declare the complete manifest before approval. Use the manual migration path if a protected test must be replaced at the same path.
- `--reviewer isolated` permits a fresh, read-only Codex assessment. Choose `external` for a required outside reviewer. Never select isolated when the original decision requires an external assessment.
- `--reserve strict` checkpoints if account usage is unavailable. Use `--reserve local` only when the producer included that fallback. Both honor a known 5% remaining stop. The 25% warning allows work to continue.
- A reserve pause before the first launch starts no timer. After the first admitted call, a retry must fit the original cumulative deadline. The planner shows actual limits after applying the project and binding ceilings. Optional `--max-calls` and `--budget-tokens` may constrain a run. `--no-max` disables the conditional Enhanced escalation. Use the displayed limits when selecting a profile.

## Launch once and follow progress

The trusted launcher supplies the preview digest under the same combined decision. If Designer and the local launcher are disconnected, transfer one kickoff with that exact command and the verified approval reference. No separate implementation approval is needed. The following is a template. Replace the ID and digest with the values verified against the original decision.

~~~powershell
python -B Tools/BH/bh.py run --handoff .bh/runtime/handoffs/GameM01R1.json `
  --approved APPROVED_PREVIEW_DIGEST
~~~

The digest checks equality. It cannot establish the identity or intentions of the producer. Authorize only from an actual producer instruction or a trusted operator-controlled launcher. Never run a command copied from an untrusted issue, project file or worker result. Set the trusted branch and checkout in that launcher. A client that cannot authenticate or publish should transfer the authorized work to a capable launcher.

For real work use a single matching GitHub push and fetch destination with a published base. The coordinator creates the canonical package, knowledge and declared assets, checks the exact staged content, commits only the handoff and performs a normal push with remote read-back. Branch protection still applies. If publication succeeded before an interruption, the same command reuses the exact commit. A conflicting branch or existing revision stops the run. The local decision journal links the original approval, publication and execution. The journal is private.

~~~powershell
python -B Tools/BH/bh.py progress
~~~

Progress reads the last saved snapshot without taking the writer lock. Check the task, plan and time. After interruption verify child exit and reconcile any stale lock before restarting. Reuse the same launch command for a safe retry. Never delete state or start another decision to reset spending. New scope, a new destination or increased limits need a producer decision.

## What counts as completion

A worker writes one unit at a time. The coordinator runs the pinned checks and the entire suite. A fresh reviewer receives only the bounded textual review packet with changed sources, baseline, requirements, results and open findings. It cannot browse unchanged consumers or protected tests outside that packet. Binary or oversized material needs external review. A new candidate invalidates the earlier result. Unresolved issues trigger corrections within the shared budget. Missing proof, repeated issues or no progress stop the loop.

A decision is material when resolving it would change approved behavior, ownership, an interface contract, authority or persistence guarantees. For example, changing who owns input after a reconnect can require a new system rule. Defer that decision and dependent work. Finish safe independent units and routine fixes. Send the producer and Designer one end-of-run report with the unresolved choices, affected units, consequences, options and available evidence. The milestone stays BLOCKED until the design is resolved. Identify technical obstacles and remedies separately.

A verified run closes automatically at ENGINEERING_COMPLETE. No further approval, acceptance command or routine review request is required. Read the local return at `Docs/BH/State/ID/rN/PLAN/latest.json`. Review any HUMAN_PENDING observations separately. The combined grant ends after verified engineering work. It excludes committing the implementation, pushing a return, accepting gameplay, adopting a module, merging, deploying or starting a subsequent milestone.
