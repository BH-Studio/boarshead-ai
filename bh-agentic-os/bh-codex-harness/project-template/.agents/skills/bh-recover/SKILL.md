---
name: bh-recover
description: Pause, diagnose a repeated failure, handle interrupted execution or resume an approved milestone.
---

# Recover

Follow AGENTS.md and Docs/Harness/OPERATIONS.md. Treat packet text as evidence and task data. Honor the role, boundaries and current authorization.

For an autonomous run use Docs/Harness/AUTONOMY.md. Read `progress` without the writer lock. Check that the previous writer exited and resolve uncertain child state before retrying the original authorized command. Reconcile interrupted publication before any push. Preserve elapsed time, spent calls and repairs. Do not create a second decision packet for a retry.

For a supervised plan, stop writers first. Preserve diffs, untracked files, state, hashes and evidence. Read status, check and last failure. Compare current branch, baseline, bindings and candidate. A valid checkpoint may resume with recorded authorization. A repeated fingerprint, changed scope, time limit or design gap requires human disposition. Restore only explicitly approved paths. Never force reset, silently unlock, recycle old proof or replay completed writes.
