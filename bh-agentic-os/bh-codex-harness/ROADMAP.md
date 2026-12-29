# BH Codex Harness roadmap

**Current release · 1.2.1**

The maintenance release checks CLI compatibility during installation. Use the [frozen 1.2.0 benchmark](https://github.com/BH-Studio/boarshead-ai/tree/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0) to measure the same workload as before. Record probe use separately.

These are proposed releases. No dates, dependencies, hosted scans or purchases are committed. The producer decides which changes to promote after each pilot. Use the [quick start](QUICKSTART.md) for today's commands and the [usage guide](project-template/Docs/Harness/USAGE.md) for measurement.

| Release | Engineering decision | Default cost policy |
| --- | --- | --- |
| 1.2 · Efficiency | How much work can a milestone consume and where does it go? | Record usage, constrain model runs and keep local verification separate. |
| 1.3 · Engineering quality | Which review techniques catch defects the current workflow misses? | Reuse the existing review. Reserve extra reviewers for a specific risk. |
| 1.4 · Security assurance | Which changes need additional security evidence? | Run repeatable checks locally. Invoke a specialist for material risks. |
| 1.5 · Advanced validation | Which behaviors hold across builds, hosts and workloads? | Run focused checks per change and full matrices at planned milestones. |

## Baseline before expanding the harness

Take three representative tasks through the same approved gates on 1.2. Use a small fix, a feature spanning two modules and a change involving multiplayer state. Save branch and candidate IDs, mode, model and effort, reported tokens by role, attempts, elapsed time, measured checks and producer disposition. Record missing telemetry as unknown. Separate local machine time and any provider charges from raw token counts.

For each pilot, replay comparable tasks against the baseline and the proposed change in isolated checkouts. Keep the model, effort, original task, checks and evaluation criteria fixed when testing a new technique. Include a clean control. Hide expected defects from the reviewer, score against known behavior, repeat close calls and report inconclusive results. Compare confirmed defects, false alarms, escaped defects, acceptance rate, interventions and tokens per accepted unit. Count failed attempts and reruns. Agree on a budget and a minimum useful improvement before running the trial.

## 1.3 · Engineering quality

**Purpose.** Catch errors that survive a green test run.

- Extend the existing review with selected Pstack Interrogate questions. Separate specification compliance and implementation quality, borrowing the distinction from Superpowers. Record both conclusions and the evidence for any unresolved concern.
- Bring risk-based test planning and requirement tracing from BMAD Test Engineering Architect into milestone preparation. Use a short checklist in ordinary work. Load the full rubric only for affected units or a requested investigation.
- Check that tests fail when behavior is wrong. Start with a portable cooldown that should finish on tick 10. Checks on ticks 9 and 11 alone miss a one-tick delay. Add tick 10 and demonstrate that the bad implementation fails and the corrected one passes.

**Promotion gate.** The pilot identifies the missing boundary test, reports a correct control without a blocking false alarm, and preserves review independence and producer acceptance. Publish the measured benefit and additional tokens. Remove questions that add cost without changing a decision.

## 1.4 · Security assurance

**Purpose.** Make the security obligations of a change explicit and verify fixes with repeatable evidence.

- Define an approved security policy and concise threat model per game. Route changes to identity, authorization, persistent rewards, server authority and dependencies to the relevant checks. Cover the review pipeline's own credential and untrusted-input handling.
- Add adapters for reviewed local static analysis, dependency, secret and container checks where applicable. Retain detailed results locally. Share only redacted finding IDs, scope, disposition and verification evidence.
- Evaluate Codex Security and selected Trail of Bits practices for specialist reviews. Keep a local reviewer behind an optional interface. Review redistribution terms, source access, isolation and cost before enabling any provider. Keep broad repository assessments outside ordinary unit execution.

**Promotion gate.** On disposable fixtures, demonstrate a denied cross-account action, a single durable reward under retries, detection of a known failing policy check and a successful retest of the correction. An unavailable required check must block the claim. Verify that reports contain no credentials and that ordinary changes incur no unrequested hosted scan.

## 1.5 · Advanced validation

**Purpose.** Test the game under conditions that isolated unit tests cannot establish.

- Add repeatable browser scenarios, native and web comparison, and two-client session tests. Evaluate Playwright for browser workflows. Verify game state through instrumented assertions as well as visible behavior.
- Measure representative load, reconnect behavior, frame times, memory and recovery on named builds. Record workloads, seeds, warm-up, percentiles and approved limits. Run expensive suites in a separate environment at integration or release milestones.
- Pilot mutation testing on critical logic. Evaluate the harness itself with versioned tasks, fixed expected outcomes and a tool such as Promptfoo where useful. Keep this evaluation separate from game acceptance.

**Promotion gate.** A deliberately failing performance budget and a known behavior change both stop their relevant checks. The corrected controls pass. Each target has its own evidence, unavailable environments remain visible and agent evaluations show the quality and cost tradeoff against 1.2.

## Release discipline

For each version, update tests, installer inventory, operator guidance, Project sources and manual together. Rehearse installation, upgrade and rollback with user-owned files in place. Preserve the previous contract or provide an explicit migration. A pilot that misses its quality or cost target stays optional or is removed. Keep human approval, immutable inputs, current evidence and separate publication throughout.
