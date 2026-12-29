# GitHub exchange for one game

Use an explicit GitHub repository, named branch, commit SHA and package path. Templates, ChatGPT knowledge and a running Codex session have different lifetimes. Keep the accepted history in Git and the machine-local state outside it. The studio distribution has no recurring right to push to a game's main branch.

## Inbound path

1. In ChatGPT web, desktop or mobile, finalize the system, get producer approval, compile a milestone and record milestone approval. Use [K12](../chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md) and [K13](../chatgpt-project/Knowledge/K13_MILESTONE.schema.json).
2. With a write-capable authorized client, put the exact approved package into Docs/BH/Milestones/ID/rN/package.json. With a read-only client, download or transfer the identical package to the producer. Run the importer from a trusted game checkout in either case. It validates and materializes the four knowledge areas. An identical reimport is safe. A conflict needs a new revision.
3. Inspect and commit the package plus projections in the game repository. Review stage contents before committing. A signed or independently verified commit is preferable when provenance matters. Publish through the game's normal permissions and check the remote commit. Never place credentials in a remote URL, package, prompt or evidence.
4. On the exact checkout, bind approved runners and use plan. For game mode plan requires a clean Git inventory and the current named branch at the configured remote SHA. A detached checkout, unavailable remote or stale branch stops planning. Synthetic mode is restricted to rehearsals.
5. Record the exact execution plan approval. Run only authorized units. No publication is part of auto. The producer uses a separate trusted shell for approvals and Git operations.

## Outbound path

Generate the return, review all new and changed files and inspect evidence summaries for disclosure. A typical reviewed commit includes the scoped implementation and the following generated records.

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
$pointer = Read-Host 'Relative State pointer with forward slashes'
python -B Tools/BH/bh.py inspect-return $pointer --commit $commit
~~~

Verify each command succeeded. Supply the previously reviewed remote SHA or the explicit word new for a new branch. For normal Git operations use a non-forced push and independently confirm the server ref. An optional gated helper performs a clean-tree check, remote comparison, ancestry check, normal push and read-back.

~~~powershell
$expected = Read-Host 'Reviewed remote commit before this push'
python -B Tools/BH/bh.py publish --branch $branch --commit $commit --expected $expected
~~~

The helper relies on normal Git access and branch policies. It compares the expected SHA before push. A normal non-forced push still requires server-side controls against concurrent writers. On contention stop and review the remote. Never force a shared branch. If publishing via another trusted client, check that the exact commit is visible before sending the locator. Use a PR where the game requires one. Keep the original worktree and head available for the accepted return. Squash merges or rebases require separate reconciliation or a fresh approved plan.

## ChatGPT read-back

Give ChatGPT the [return locator](../templates/PRODUCER.md), approved package, pointer and commit. If a connection only sees the default branch or lags indexing, provide the exact files or a trusted export plus the authoritative commit and clearly identify anything that could not be checked. A human with a trusted checkout can run inspect-return to compare committed bytes with the pointer. That command checks the bundle, not the physical machine or the truth of the tests.

Review each criterion against the actual changes. Ask for a producer disposition. Return acceptance through accept followed by return, a new commit, reconcile and publish. Adopt the catalog only after acceptance. If additional design or fixes are needed, preserve the prior return, explicitly cancel or archive as appropriate, and issue an approved new revision. The publisher is always an explicit role. No connector, scheduled task, webhook or background watcher is presumed.
