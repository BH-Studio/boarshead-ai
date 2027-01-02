# Planning tests and reviewing a candidate

Use this guide when a test design or finding needs closer examination. The coordinator can inspect a package before import, before choosing local bindings, or alongside an existing plan.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py test-plan $package
python -B Tools/BH/bh.py test-plan $package --json
~~~

Run from the installed game repository. Substitute the incoming file when planning before import. The command uses the same package, project, module graph and dependency validation as `validate`. It reads local files and checks the Git root. It never binds tools, creates runtime state, launches a test or requests a model. An invalid package stops with exit 2. A valid package can still contain design blockers. Resolve them with the producer before execution.

## Reading the map

- Match the package digest and targets. The default mode, review and routing reasons describe a fresh plan using defaults. The producer can choose stricter options. Only the frozen execution plan determines the active policy.
- For each automated criterion, inspect directly assigned units, check IDs, runner names, profiles, prerequisites, minimum counts and required values. Each unit's `effective` list expands transitive prerequisites in execution order. Overlapping units can rerun a prerequisite. Final verification covers every check.
- Human criteria remain pending until the producer supplies actual observations. Unavailable targets, synthetic fixtures and test labels cannot establish acceptance.
- Treat the map as local design data. Keep answer keys and unannounced defect variants away from reviewers. A report of intended coverage supplies no evidence that a runner is installed, correctly implemented or passing.

## Test the test

Write one sentence describing the smallest wrong result that would still satisfy the existing assertions. Decide which observation would distinguish it. For a discrete threshold, inspect the last invalid value, the exact transition and the next valid value in separate trials if the action resets state.

For example, a requirement to enable a control at tick 20 and check labels `deny-t19` and `allow-t21` leave tick 20 unlabelled. A one-tick delay can pass both checks. Inspect the assertion at tick 20 with an independent initial state. A known delayed build should fail the transition and the corrected build should pass. A defect that survives the test is evidence to improve the test.

The report suggests adjacent nonnegative ticks for explicit integer forms such as `tick 20` and `20 ticks` in an automated requirement or expected result. It compares only the matching criterion's expected labels, such as `t20` or `tick-20`. A label can hide a weak assertion and an unlabelled test can still measure that tick. Inspect runner code before filing a finding. For other thresholds, choose meaningful neighboring inputs manually.

| Exposure | Smallest useful comparison |
| --- | --- |
| Shared contract | Exercise an actual consumer against the changed value and an unchanged control. |
| Identity or persistent state | Check a permitted action, a denied action and duplicate delivery against the approved authority. |
| Interactive scene | Measure input consumption, simulation state and visible output independently. Check release and cleanup. Unlisted images and traces are diagnostic only. |
| Multiple targets or release | Record each build and platform separately. Exercise upgrade, rollback and recovery where relevant. |

Keep trusted runner code, protected fixtures and approved expectations outside the writer's scope. Include separate writable regression paths in each relevant K13 unit. Bind a trusted check that discovers and runs added cases. Verify it measures the failure and a clean control. A source file alone proves no coverage. A missing approved requirement or a changed acceptance test goes back through the producer's revision process. Use a disposable copy for a deliberately failing control.

## One review, two conclusions

Inspect the full diff including additions against the baseline and current receipt. Ask what the smallest counterexample would be and whether a real consumer could observe it. For an automatic advisory session use the existing `auto --review` option only when approved and budgeted. Keep findings focused on changes that affect a decision.

An [authorized isolated machine review](AUTONOMY.md) uses the entire text packet with before and after source, package, current receipt and outstanding findings. Check every criterion and separately name human items. Preserve each finding ID until new evidence supports resolution. Escalate missing material, non-text changes and oversized packets to an external reviewer. A successful fresh review still requires matching coordinator provenance.

For manual and advisory assessment use the existing verdict fields. In `criteria` include every ID. In `evidence` record a specification conclusion linked to criteria and checks, then a quality conclusion linked to changed paths, test sensitivity and consumer impact. Identify unobserved human criteria and actual reviewer isolation. No extra field is required. The following illustrative IDs must be replaced with the actual package values.

~~~json
{
  "verdict": "ISSUES",
  "criteria": ["Enable", "Feel"],
  "evidence": [
    "Specification — Enable requires activation at tick 20. Timing observed ticks 19 and 21. Feel awaits the producer.",
    "Quality — Tests/Timing checks only the two adjacent ticks. A one-tick delay would satisfy both. Advisory review."
  ],
  "findings": ["Enable lacks direct transition evidence. Repeat from reset at tick 20 and compare the observed state."]
}
~~~

Use `BLOCKED` for missing required automated evidence. Use `ISSUES` for a concrete defect or substantiated gap. Reserve `PASS` for a supported conclusion with empty findings. A pending human observation remains the producer's responsibility. Neither the advisory review nor this planning report can supply independent assessment or human acceptance. See [operations](OPERATIONS.md) and [usage limits](USAGE.md).

## Selecting a gameplay check

For a change to the time model, state ownership or performance, start with [bh-game-programming-patterns](../../.agents/skills/bh-game-programming-patterns/SKILL.md). Use the [C++ diagnostic](CPP.md) or [gameplay adapter](GAMEPLAY.md) when it matches the approved task. Keep them under the existing role and runner rules.

Track the number of cases that reached each assertion's preconditions. For example, record how many valid shots were attempted independently of how many the implementation accepted. A server that rejects all valid commands can pass a duplicate-damage check unless the test also requires a committed first result and a successful distinct command. Check for that failure in a disposable control. Compare the measured result to the approved expectation on each target before comparing across targets.
