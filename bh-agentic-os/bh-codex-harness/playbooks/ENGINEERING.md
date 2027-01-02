# Engineering playbooks

These are BH adaptations of Pstack techniques. Follow them through the installed skills and coordinator. Original technique names refer to [the disposition map](../research/PSTACK-MAP.md). They do not require Cursor, Grok, a specific model, a global profile or an extra subscription.

## Autonomous engineering closeout

Use the original execution decision to reproduce and fix deviations from approved behavior. Expand boundary, recovery and negative coverage in writable test paths, confirm execution through pinned runners and repeat full verification and independent review. Close with the verified local return. A material change to gameplay, architecture, ownership or public contracts belongs in one end-of-run report for Designer. Continue safe independent work first. Identify unavailable proof and operational stops separately.

## Route and explain

Use poteto-mode as a routing pattern. A short how request gets the control flow and evidence. A why request gets the first broken assumption, causal trace and smallest discriminating probe. For a feature, read the approved milestone before proposing implementation. For a design choice, return to ChatGPT. The architect lens evaluates conformance only. Use no-prose for concise operator receipts while retaining evidence and uncertainty.

| Installed role | Intended use |
| --- | --- |
| engineering-lead | Coordinate approved units, assign ownership and stop on blockers. |
| repository-explorer | Trace existing capabilities, entry points and callers before any edit. |
| architecture-reviewer | Check placement and approved contract conformance. |
| cpp-engineer | Implement approved portable C++ behavior in the current game repository. |
| multiplayer-engineer | Implement approved authority, transport boundaries and session behavior. |
| integration-engineer | Implement explicitly authorized host and platform adapters. |
| test-engineer | Develop regression probes for measurable acceptance criteria. |
| performance-engineer | Measure approved budgets on representative fixtures. |
| independent-reviewer | Read-only assessment against baseline, candidate and evidence. |
| documentation-engineer | Trace evidence and prepare the producer return. |

An installed role definition makes a specialist available to a compatible Codex host. It does not prove that a second agent ran. Use the same responsibilities as explicitly labeled perspectives in a single session when delegation is unavailable. Explicitly authorized independent review requires actual separation.

## Feature or bug

1. Select bh-investigate for an unknown cause. Use blast-radius to trace direct callers, indirect consumers, persistence, configuration, networking, platform adapters and test seams. For a reproducible defect isolate the earliest failed invariant. Compare at least one credible alternative explanation.
2. With bh-placement, inventory matching capabilities and classify mixed responsibilities. Check approved dependencies and public contract impact. An incompatible boundary, missing approved decision or unowned change stops the affected work.
3. Apply tdd where feasible. Observe a failing behavior or establish a justified baseline, make the smallest coherent change, confirm the positive and negative paths, then refactor within scope. Avoid writing a probe that only mirrors an implementation detail.
4. Use interrogate on success claims. Remove the fix in a disposable copy or mutate an input and verify the test catches it. Inspect timing, seeds, skip counts, assertions and adjacent consumers. Keep the production candidate intact.
5. Use show-me-your-work to close with changed paths, old and new behavior, proof, residual uncertainty and next action. A screenshot alone cannot establish simulation accuracy. A passing test alone cannot establish player enjoyment.

## Verification and performance

For a recurring test gap, create a small deterministic verification tool in an authorized tools change. Record a known-bad fixture and a valid case. Pin it and map checks to exact outcomes. When maintaining the tool, rerun both fixtures and flag unexpected acceptances. Preserve failure evidence. Never loosen a check to obtain a passing milestone.

For benchmark-checklist, specify the target, build configuration, workload, warm-up, sample count, percentile, noise floor and approved budget. Compare identical workloads. Separate an improvement in the mean from regressions in the tail or memory use. Capture environment constraints and unavailable devices.

## Orchestrate and autonomous-run

Use dependency-ordered units under one frozen plan. Inspect prerequisites before assigning work. The controller serializes all writes, verifies the current unit and checks the final candidate against every requirement. The optional CLI worker receives only the unit, package locator and recent evidence. A separate ephemeral read-only reviewer supplies advisory feedback for `auto --review`. The [autonomous workflow](../project-template/Docs/Harness/AUTONOMY.md) can use an authorized isolated assessment with verified provenance. Reassess all open findings against the revised candidate after each correction. Time limits, repeated failure, missing evidence and design conflict stop escalation. Keep human acceptance outside the loop.

For swarm, obtain explicit authority to delegate separate read-only questions such as consumer discovery, performance confounds or data migration risks. Give each a single objective, baseline and output shape. Reconcile contradicting evidence before any implementation.

For arena, start from the same commit in two disposable, separately authorized worktrees. Compare alternatives against the same public contract, fixtures, performance budget, portability and complexity. Discard unsupported claims. Send any design choice back to ChatGPT. Integrate the approved candidate in one controlled worktree and rerun every relevant check. Never combine two agent histories by blind copying.

## Pause-safely, session-pickup and correct

- Pause at a valid boundary. Capture active revision, candidate, last proof, worktree changes, remaining budget, pending decisions and next unit. Save private backups before recovery. Do not include local secrets in a return.
- On restart verify the Git branch, head, plan, current candidate, executable pins and runtime integrity. Check for live child processes before clearing an abandoned lock. Respect the approved recovery scope. For an autonomous retry, reuse the original decision, private packet and verified digest with remaining resources. Rerun interrupted checks from scratch.
- For a wrong result, preserve evidence, identify the earliest mistaken premise and perform one scoped repair. Repeated fingerprints block automation. For drift or physical corruption stop, preserve files, restore the trusted checkpoint or archive the plan, and authorize a replacement revision.
- For ketchup, give the returning producer a short summary of the former goal, actual work, proof, unresolved risks and next decision. For reflect, turn one observed failure into one tested improvement proposal. Keep improvements to the studio harness separate from game implementation.

## Mentorship review

Record the baseline before increasing autonomy. Track approved units, model invocations, verified closures, first-pass rate, intervention count, elapsed time, repeated failures, escaped defects, evidence gaps, rejected ownership suggestions and real second-consumer reuse. Compare tasks of similar scope. Discuss one success, one preventable failure and one measured improvement per retrospective. Never convert model confidence into a quality metric.

## Nakama feature or regression

Route from the approved [design record](../chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md) to [client](../project-template/.agents/skills/bh-nakama-client/SKILL.md), [server](../project-template/.agents/skills/bh-nakama-server/SKILL.md) and [verification](../project-template/.agents/skills/bh-nakama-verify/SKILL.md) responsibilities. Pick only the relevant skills under one authorized writer. For investigation, isolate identity, socket, discovery, admission, authority, persistence or host behavior before modifying any code.
