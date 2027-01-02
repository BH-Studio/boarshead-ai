# Validation, Red Team, Testing, and Quality Gates Reference

## Three different validity questions
### Design validity
Does the design create the intended player behavior/experience?
Evidence may include playtests, prototypes, UX tests, telemetry, comparable evidence, economy models, expert review, or player studies.

### Architectural validity
Can the design integrate, scale, persist, perform, remain compatible, and support declared reuse?
Evidence may include spikes, benchmarks, schema prototypes, load/save fixtures, conformance tests, representative-scale data, dependency review, and clean-consumer tests.

### Implementation correctness
Did the implementation satisfy the approved milestone?
Evidence includes build/test output, diff/contract inspection, regression, performance/scale results, and player-facing verification.

Passing software tests does not automatically prove design validity.

## Hypothesis format
For meaningful claims:
```text
VAL-###
Claim:
Why it matters:
Method:
Falsification criterion:
Success threshold:
Evidence produced:
Status: UNVALIDATED / PARTIAL / SUPPORTED / FALSIFIED
```

## Red Team procedure
1. State the preferred design and strongest rationale.
2. Temporarily adopt the mandate: **prove this should not be approved**.
3. Search for concrete failure scenarios, not generic "risks."
4. Categorize:
   - CRITICAL — invalidates core design/architecture unless resolved;
   - MAJOR — material risk requiring mitigation/validation;
   - ACCEPTABLE RISK — understood and consciously accepted;
   - UNKNOWN / NEEDS VALIDATION;
   - NO ISSUE FOUND.
5. For serious findings, propose the smallest validation that could resolve uncertainty.
6. Revise candidate or record explicit risk acceptance.

### Red-team targets
- dominant/degenerate strategies;
- positive feedback runaway;
- hidden player information/fairness issues;
- cognitive overload/feedback ambiguity;
- exploit/cheese behavior;
- scale/performance cliffs;
- state explosion or unbounded growth;
- persistence/migration failure;
- deterministic/order coupling;
- cross-system dependency cycle;
- authoring/tooling explosion;
- speculative abstraction;
- untestable requirements;
- milestone scope too large to verify.

## Software validation ladder
Use only stages relevant to the claim, but make closure gates explicit:
1. static/build/sanity;
2. focused unit/property tests;
3. contract/schema/serialization tests;
4. integration/conformance;
5. save/load/migration/backward compatibility;
6. representative-scale/performance;
7. stress/failure/guardrail behavior;
8. affected regression;
9. exploratory/manual/playtest/UX;
10. clean-consumer/package validation where reuse is claimed.

## Representative scale
A scale requirement should be tested while architecture is still changeable. Tiny unit fixtures do not prove large-world architecture.
Always record workload, environment, units, threshold, actual result, and variance if meaningful.

## Evidence matrix
| Acceptance Criterion | Validation Type | Test/Method | Required Result | Actual Evidence | Status |
|---|---|---|---|---|---|

## Codex evidence quality
When Codex returns results distinguish:
- reported claim;
- exact command/test name;
- pass/fail/skipped counts;
- benchmark workload and units;
- warnings/errors;
- missing evidence.

Do not translate "tests pass" into stronger claims than the tests actually cover.

## Closure rules
A milestone should not close with:
- unmet acceptance criteria unless explicitly deferred/approved;
- unexplained contract drift;
- missing required scale/performance evidence;
- unreviewed schema/persistence changes;
- a claimed player-experience validation that was never performed.

## Final system acceptance
After milestones, re-evaluate the system against original requirements and design hypotheses. This catches local success with global failure.

## Gameplay evidence before handoff

Use existing K13 criteria, checks and knowledge pages. For each gameplay rule, specify the initial state, seed where relevant, ordered input, expected result and one plausible wrong result. Count cases in which the rule actually applies. A damage check over zero eligible hits establishes nothing. Select independent expected values before the run and require the corresponding named observations or test cases.

- **Boundary.** If readiness begins at tick 20, start from the same reset state for separate trials at 19, 20 and 21. Expect deny, allow, allow. A one-tick delay must fail at 20.
- **Replay.** Compare each claimed build against the expected decisions. Define units and tolerances for continuous values. Inspect the first divergent tick. Record input consumption, simulation outcome and visible feedback independently.
- **Authority.** When the protocol supports resume, interrupt confirmation after a committed action and retry it after reconnect. Check one total effect at the authority and convergence at both clients. Confirm a distinct, valid action can still succeed.
- **Engineering.** Identify the relevant build, analysis and runtime checks for the changed code. Record unavailable targets and untested paths. A passing fixture cannot establish game integration or player experience.
- **Variation.** Damage one of two instances with the same definition. Verify its peer and a fresh spawn. Compare alternate policies on a case where answers should differ and a shared refusal case. Test modifier order and expiry against independently calculated values.
- **Three.js.** Define which input, consumed action, simulation tick, camera pose and visible landmarks must agree. Include a fixed world reference so camera movement cannot masquerade as player motion. Define capture timing and visual tolerances. Clear held controls on focus loss and check pointer reacquisition. Require a frozen display to fail despite correct state.
- **Presentation independence.** Where relevant, repeat an action with a hidden effect, no HUD and a HUD attached after the result. The committed outcome must agree. A late view shows current values without duplicating transient feedback. Keep readability and feel for human playtesting.

Keep approved expectations separate from implementation. Use an authorized disposable copy to prove a check detects the wrong behavior. Leave unapproved execution or missing runner choices with the producer.

## UI acceptance

Require a table of approved input, expected state, displayed text, independent visual measurement and next focus. Compare a correct bar paired with intentionally stale text against a consistent control. Check bounds and overlap, hidden and disabled actions, labels, keyboard traversal and return, controller paths, saved changes after reload and input leakage during overlays. A dialog must not send a flight action. Test every approved layout boundary and report actual devices separately from emulation.

Name surfaces behind the HUD that could mask the warning. Check readability, non-color cues, motion comfort and recognition under time pressure with players. Inspect automated accessibility violations and unresolved rules separately. A clean DOM scan cannot prove canvas content, hardware behavior or human comprehension.

## Framework handoff review

Challenge one wrong dependency version, a changed provider branch and a test double left in a shipping path. Require an observable consumer regression for the actual resolved revision. Compare the provider's API and evidence at its commit to the delivery, then review the consumer pin, build identity, observed results and rollback. Identify all affected consumers and untested targets. An FMR receipt records the parties' observations. Independent review requires the underlying tests and build evidence. Neither an issue comment nor a digest proves authorization or playability.

## Windows client evidence

Verify each package, actual backend and measured frame separately. Check blur, held disconnect, remap, minimize, restore, neutral, explicit resume and release. Observe physical devices with transport and emulation identified. Challenge a frozen image, stale label, lost input edge and wrong axis sign. Use independent expectations for motion, projected cues and actions. Record the first differing tick in cross-client comparisons.

Keep virtual schedules separate from physical performance. Identify the machine, workload, samples, latency source and budget. Record unavailable GPU, device, external timing or offline telemetry checks as open. Keep readability, comfort and control judgments with the player.
