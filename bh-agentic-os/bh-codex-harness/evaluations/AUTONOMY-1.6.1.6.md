# Autonomous milestone qualification

**2 January 2027 · Candidate · HOLD for live rollout**

The harness can rehearse one combined decision from handoff to a verified local engineering return. Keep current plans on their original installations. The source in this branch includes the Designer instructions and knowledge for the new workflow. It does not change a hosted ChatGPT project or install a runner on a workstation.

## Offline results

| Exercise | Result | What was established |
| --- | --- | --- |
| Distribution | Passed | Payload hashes, migration maps, role metadata, K13 1.0.0, model selection, links and Python syntax. |
| Upgrade, repeat and rollback | Passed | From 1.6.1.1 and 1.6.1.5. Custom policy, catalog and user data survived. The second application was idempotent. Rollback restored the original files. |
| Decision and review | Passed | One trusted decision, handoff-only commit, bound execution, independent scripted findings, in-scope correction, new complete receipts and fresh review. Replaying the same decision caused no further calls or commit. |
| Narrow authority | Passed | Prepare-only and publish-only stopped at the requested boundary. Altered input, a different branch, unrelated changes, an incorrect digest and stale or missing proof stopped progress. A simulated lost push response recovered the exact remote ref. |
| Git transport | Passed separately | Real Git Smart HTTP over loopback with a disposable bare repository. Two pushes and read-backs succeeded. Duplicate publication was a no-op. A stale expected head and a divergent commit were rejected. No tags followed the handoff. No hosting account was used. |
| Model and allowance | Passed with fixtures | Profile constraints, optional Max, route denial, an iterative review budget, spent calls, 25% remaining warning, 5% reserve and missing data. No live model or account balance is inferred. |
| Windows regression | 381 passed, 3 setup errors, 1 skipped | 385 tests in parallel disposable fixtures using Python 3.13.15. All 28 new tests passed. The three errors prevent a full Windows pass. |

The Windows sandbox denied creation of hard links with WinError 5 in three fixture setups. These cover LAN local paths, hard-linked security inputs and direct output membership. The local Git transport test skipped when the Git for Windows shell could not initialize. The separate HTTP test exercised the real publisher and remote verification under these constraints. Re-run the unchanged hard-link cases and local transport check on a host with those capabilities.

## Two disposable replays

The protected test adapters, inputs and candidate source came from the original r1 checkpoints. Input source line endings were restored to their recorded bytes and verified before use. Copies used synthetic identity, no hosted publication and no change to either live repository. The scripted writer initially added a diagnostic comment to the candidate. A scripted independent session requested removal after a green suite. A fresh writer removed it, and a separate reviewer checked the revised result.

| Fixture | Native | Executed Wasm | Parity and controls | Final state |
| --- | ---: | ---: | ---: | --- |
| IS-M01 r1, three writable paths | 24 | 24 | 27 | Engineering verified, local return ready |
| SF-M01 r1, six writable paths | 23 | 23 | 31 | Engineering verified, local return ready |

Each run recorded four launches and four real verification receipts. Each returned to the exact candidate file bytes. The final replay of the kickoff left the private run unchanged. This establishes the repair loop and the named test results. Detection of the original Input recovery defects still needs a live model trial. Neither original milestone received a new review or acceptance.

## Reproduce the release checks

In a disposable checkout with Git history and Python 3.12 or later, start in the harness distribution directory. No account calls are needed.

~~~powershell
python -B verify_release.py
python -B evaluations/upgrade_check.py
python -B -m unittest discover -s tests -v
~~~

The regression inventory includes the disposable coordinator exercise in [test_dispatch.py](../tests/test_dispatch.py), review and recovery cases in [test_autonomous.py](../tests/test_autonomous.py), and [usage checks](../tests/test_allowance.py). The suite creates temporary game repositories beside the distribution.

## Live rollout gates

1. Use an isolated checkout and a disposable branch or repository on Raventhorn. Keep existing Input and Flight work and evidence intact. Qualify the native CLI, current ChatGPT login, actual model access, observed weekly window, runner bindings, reviewer isolation, branch rules and publication read-back. A bundled catalog alone cannot attest account access.
2. Obtain explicit authorization for metered probes and the live trial. Use a known recovery defect in a disposable Input fixture. Require detection, correction, 75 passing checks on the repaired candidate, and a different final reviewer. Exercise the Flight fixture independently in the framework owner's repository. No game adoption or registry change is included.
3. For each live exercise, require one producer decision, at most one manual kickoff transfer, no routine follow-up prompts and one verified engineering return. Stop if reviewer evidence or scope is incomplete. The isolated reviewer can inspect up to 512 KiB of text in the supplied packet. Missing context or binary changes require external assessment.
4. Before enabling the new route for future milestones, refresh [Designer instructions](../chatgpt-project/INSTRUCTIONS.md), [starters](../chatgpt-project/STARTERS.md) and [K12](../chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md). Follow the [checkout setup](../project-template/Docs/Harness/AUTONOMY.md). Choose the isolated or external route explicitly. Never increase the limits of an active plan.
5. Compare the first five comparable Enhanced milestones, including paused and failed runs. Track review findings, first-pass success, time, calls, interruptions and raw usage per verified milestone. Local tokens cannot establish the remaining account allowance.
