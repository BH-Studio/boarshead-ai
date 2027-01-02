# GitHub exchange for one game

Use an explicit GitHub repository, named branch, commit SHA and package path. Templates, ChatGPT knowledge and a running Codex session have different lifetimes. Keep the accepted history in Git and the machine-local state outside it. The studio distribution has no recurring right to push to a game's main branch.

## Inbound path

### One authorized handoff

Use [prompt 07](../PROMPTS.md#hand-off-to-codex) and the [decision template](../templates/PRODUCER.md#one-milestone-decision) after system approval. Show the destination, branch, full expected base, package, projections, protected files, engineering scope, review and ceilings before recording the response. Design approval alone cannot authorize Git access.

1. The trusted coordinator follows [the handoff procedure](../project-template/Docs/Harness/AUTONOMY.md) in the owning checkout. Keep the packet outside Git. Verify the decision source, package and digest against the displayed terms. A preparation-only decision stops before any tracked change.
2. For publication or execution, compare the branch with the approved base. Import and commit only the immutable package, its projected pages and named protected assets. Preserve existing work. Exclude runtime, bindings, credentials, unrelated files and implementation changes.
3. Push without force. Check the remote branch, commit, project, ID, revision and files. After interruption reconcile the remote first. Reuse a matching handoff. Stop on drift, a conflicting revision or a branch rule that prevents publication. A publication-only approval ends after read-back.
4. For execution, link that verified commit and matching plan to the same decision ID. Run through engineering review and local return. If disconnected use one [kickoff](../PROMPTS.md#hand-off-to-codex) with the same terms. No further consent is needed for matching steps. Keep a required external assessment explicit.

Report the handoff locator, candidate and local evidence or a precise blocker. Committing and publishing implementation changes requires separate authority.

### Manual inbound exchange

Use this alternative for a supervised import and publication. Skip these commands after a successful automated exchange.

1. In the ChatGPT Project, approve the system first. Supply the actual game configuration, module catalog and confirmed runner names. Review each criterion, the scope and exclusions. Record separate milestone approval **before** compiling one [K13](../chatgpt-project/Knowledge/K13_MILESTONE.schema.json) package under [K12](../chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md). See [prompt 08](../PROMPTS.md#hand-off-to-codex).
2. Save the approved JSON outside the game checkout. An authorized publisher can transfer it, or the producer can download it. From the game root, follow [validate and import](../QUICKSTART.md#approve-and-import-the-handoff). If an authorized publisher already put the same package in Git, run validation and the importer on the trusted checkout to ensure the projections exist. An identical reimport is safe. A conflicting revision requires a new approval and revision.
3. Inspect the generated Markdown and canonical package. Ensure the reviewed overlay, game configuration, catalog, tests and their protected inputs have already been committed. Keep machine-specific bindings, installation and runtime records, credentials and scratch output private.
4. Commit the five reviewed areas on the game branch. Use the actual ID and revision. This example assumes Orbit M01/r1.

~~~powershell
$revision = 'M01/r1'
$areas = @('Milestones','Project','Design','Architecture','Decisions')
$paths = $areas | ForEach-Object { "Docs/BH/$_/$revision" }
git add -- @paths
if ($LASTEXITCODE) { throw 'Inspect the generated paths' }
git diff --cached --stat
git diff --cached
~~~

Review the entire staging area. If correct, create the handoff commit. Skip the commit if that revision and all inputs are already committed.

~~~powershell
git commit -m "Record approved milestone $revision"
if ($LASTEXITCODE) { throw 'Check the handoff commit' }
~~~

### Publish the handoff

Only an authorized publisher performs this step. Use the game's normal permissions. The helper below makes a **real push**. It expects the full reviewed SHA on the configured remote before the push, or `new` for a branch that does not exist there. Stop if the remote has moved. Never place credentials in a remote URL, package, prompt or evidence.

~~~powershell
$branch = git branch --show-current
$commit = git rev-parse HEAD
$expected = Read-Host 'Reviewed remote SHA or new'
python -B Tools/BH/bh.py publish --branch $branch --commit $commit --expected $expected
if ($LASTEXITCODE) { throw 'Review the remote and local branch' }
~~~

Expect `Verified remote` with the intended branch and commit. With another authorized publisher, independently read back the same SHA. Check that the package and all four knowledge areas are present there. Give Codex the [game locator](../templates/PRODUCER.md#game-locator). Never use the studio distribution's commit as the game commit.

A game plan requires a clean checkout on a named branch matching its configured remote. Confirm local bindings before [freezing the plan](../QUICKSTART.md#freeze-the-plan). The producer authorizes the execution digest separately. Leave the implementation uncommitted during execution. The first commit after this base is the reviewed return. Synthetic mode is for rehearsals only.

## Outbound path

With separate permission for implementation publication, check the phase in the same trusted game checkout. For an autonomous run use the existing `ENGINEERING_COMPLETE` return. For supervised work wait for `READY_FOR_HUMAN_REVIEW`. An earlier progress return must disclose any missing proof. Export once per phase. If you just ran `return` for the current candidate and phase, use the pointer it printed and skip the following block.

~~~powershell
python -B Tools/BH/bh.py check
if ($LASTEXITCODE) { throw 'Review the candidate and evidence' }
python -B Tools/BH/bh.py return
if ($LASTEXITCODE) { throw 'Inspect the return failure' }
git status --short
~~~

Copy the exact pointer path printed after `Inspect before commit`. Review new and changed files, remove any disclosure risk before publication and preserve the generated records unchanged. If a record is unsafe to share, stop and resolve the source of the issue. A typical reviewed commit includes the scoped implementation and the following generated records.

| Path under Docs/BH | Content |
| --- | --- |
| Implementation/ID/rN/PLAN/SNAPSHOT | Human return, report, work history, decisions, proposals, prospective catalog |
| Verification/ID/rN/PLAN/SNAPSHOT | Receipt summaries, artifact digests and review results |
| State/ID/rN/PLAN/latest.json | Exact inventory, current phase, candidate and next action |

Commit the candidate and generated records together. The report records the pre-publication HEAD to avoid a self-referential Git hash. Reconcile with the actual one-parent commit. For example, from the game root after the reviewed commit, use the following commands with actual values.

~~~powershell
$commit = git rev-parse HEAD
$branch = git branch --show-current
python -B Tools/BH/bh.py reconcile --commit $commit
if ($LASTEXITCODE) { throw 'Check the parent commit and return files' }
$pointer = Read-Host 'Relative State pointer with forward slashes'
python -B Tools/BH/bh.py inspect-return $pointer --commit $commit
if ($LASTEXITCODE) { throw 'Check the committed pointer and bundle' }
~~~

Verify each command succeeded. Supply the previously reviewed remote SHA or the explicit word new for a new branch. For normal Git operations use a non-forced push and independently confirm the server ref. An optional gated helper performs a clean-tree check, remote comparison, ancestry check, normal push and read-back.

~~~powershell
$expected = Read-Host 'Reviewed remote commit before this push'
python -B Tools/BH/bh.py publish --branch $branch --commit $commit --expected $expected
if ($LASTEXITCODE) { throw 'Stop and check the remote before sending a locator' }
~~~

The helper relies on normal Git access and branch policies. It compares the expected SHA before push. A normal non-forced push still requires server-side controls against concurrent writers. On contention stop and review the remote. Never force a shared branch. If publishing via another trusted client, check that the exact commit is visible before sending the locator. Use a PR where the game requires one. Keep the original worktree and head available for the accepted return. Squash merges or rebases require separate reconciliation or a fresh approved plan.

## ChatGPT read-back

Give ChatGPT the [return locator](../templates/PRODUCER.md#game-locator), approved package, pointer and commit. Use [prompts 18–20](../PROMPTS.md#return-to-chatgpt) to compare the build with the approved design and record the player's observations. If a connection only sees the default branch or lags indexing, provide the exact files or a trusted export plus the authoritative commit and clearly identify anything that could not be checked. A human with a trusted checkout can run inspect-return to compare committed bytes with the pointer. That command checks the bundle, not the physical machine or the truth of the tests.

A verified autonomous run is already closed. Do not request routine disposition. Use the following acceptance steps only for supervised delivery or an explicit product decision. If the producer requests changes, preserve the prior return, resolve the current plan through [recovery](../project-template/Docs/Harness/OPERATIONS.md#recovery) and obtain a revised approval where needed.

## Record acceptance

Only proceed after the producer accepts the exact reviewed candidate. Use the original worktree and runtime. The candidate digest comes from `status`, the recorded decision and the verified return. Do not substitute the plan digest, State file hash or Git commit.

For a milestone with human criteria, prepare a private JSON object with exactly those criterion IDs as keys and actual nonempty observations as values. For Orbit the key is `Feedback`. Record what the player actually saw. Omit the observations option when there are no human criteria.

~~~powershell
$candidate = Read-Host 'Accepted candidate digest'
$by = Read-Host 'Producer who accepted this candidate'
$ref = Read-Host 'Reference to the actual acceptance decision'
$observations = Read-Host 'Private observations JSON path or blank if no human criteria'
$extra = @()
if ($observations) { $extra = @('--observations', $observations) }
python -B Tools/BH/bh.py accept --candidate $candidate --by $by --source $ref @extra
if ($LASTEXITCODE) { throw 'Check the evidence and decision' }
~~~

Confirm `ACCEPTED`. Repeat the [outbound path](#outbound-path) including a **second** `return`, a new direct commit, reconciliation, inspection and separately authorized publication. The same State path at the new commit now refers to the accepted result. Use this new commit in the next design chat.

Review the proposed catalog before choosing **one** action.

- For approved catalog changes, run `python -B Tools/BH/bh.py adopt --candidate $candidate`. This archives the plan and writes `.bh/modules.json`. Review and commit the catalog separately. Confirm its published revision before relying on it in another checkout.
- If no catalog update is needed, run `python -B Tools/BH/bh.py archive`.

Check `preflight` for an inactive plan and inspect `inventory` before the next handoff. Integration and release decisions remain separate.

## Optional private issue for a framework request

Use [the FMR procedure](../project-template/Docs/Harness/COORDINATION.md) for the actual records. A coordinator can track the request in an access-controlled GitHub issue when both repository owners authorize the audience and publication. With different audiences, use a separate redacted locator and approved private transfer. No issue operation happens automatically.

Suggested title and fields for one tracking issue follow. Use an ID unique across requesting projects. Check for an existing issue before opening one.

~~~text
[FMR-PILOT-017] Orbit / explicit period
Requesting project and milestone
Provider and module
Current phase and next owner
Private registry revision and digest
Private packet locator and independently confirmed digest
Interface, compatibility and acceptance cases
Affected consumers, rollback pin and blocking dependencies
Provider commit, evidence and decision
Game commit, resolved pin, evidence and decision
~~~

Record each transition against the same issue. Verify the actual sender and packet independently. Avoid secrets, local runtime directories, personal paths, executable snippets and private game content in shared issues. Close after both sides agree on the final receipt, decline or rejection. Keep the game milestone open until its normal acceptance conditions pass.
