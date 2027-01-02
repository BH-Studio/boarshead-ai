# BH Codex Harness prompt library

**For v1.6.1.6 · K13 contract 1.0.0** · [Quick start](QUICKSTART.md) · [Manual](BH-Codex-Harness-Manual.pdf) · [Producer records](templates/PRODUCER.md)

**First time?** Create a ChatGPT Project for the game using the [setup instructions](QUICKSTART.md#2-prepare-the-design-project). Paste **01** there. You can start with an idea and no repository. When you are ready to build, use a separate game checkout and follow the [installation steps](QUICKSTART.md#3-install-or-upgrade-one-game).

Copy one block at a time. Replace bracketed text with real values. Write “unknown” for a missing fact and ask for a draft. Skip prompts you do not need. Keeping the whole library out of routine chats saves context.

| I want to… | Start here | Where |
| --- | --- | --- |
| Turn an idea into a decision | [01–03 · Design](#design-the-game) | ChatGPT Project |
| Scope the first playable and find real checks | [04–06 · Milestone](#prepare-a-milestone) | ChatGPT, then Codex |
| Package, transfer and budget the work | [07–10 · Handoff](#hand-off-to-codex) | ChatGPT, Codex and producer |
| Build a unit or diagnose a stop | [11–14 · Implementation](#implement-and-verify) | Codex in the game checkout |
| Review code, security or test quality | [15–17 · Review](#review-the-candidate) | Read-only reviewer |
| Playtest, decide and continue | [18–22 · Return](#return-to-chatgpt) | ChatGPT and producer |
| Scope a target, check setup or add a prompt | [23–25 · Extensions](#optional-work) | As needed |
| Choose a pattern and challenge the evidence | [26–27 · Engineering](#choose-and-test-a-pattern) | ChatGPT, then read-only Codex |
| Design, implement and review an interface | [30–32 · UI](#design-and-test-ui) | ChatGPT, Codex and reviewer |
| Find a planned module | [36 · Routing](#route-planned-work) | Read-only Codex |
| Diagnose a checkout or review a repair | [37-38 · Installation](#inspect-an-installation) | Read-only Codex |
| Coordinate a module change across two repositories | [33–35 · Framework](#coordinate-a-framework-change) | Producer and both coordinators |
| Plan, playtest or compare a Windows client | [39–41 · Windows](#develop-and-verify-a-windows-client) | ChatGPT, Codex and reviewer |
| Review SOLID decisions or inspect a browser replay | [28–29 · Gameplay](#verify-gameplay-and-design) | Read-only Codex |

**Who acts?** The producer makes one decision on a prepared milestone. Designer carries it to the trusted coordinator. That coordinator publishes the approved inputs and runs the engineering loop when authorized. No agent can grant permissions. The producer retains final disposition. [Setup](INSTALLATION.md) and [coordination](project-template/Docs/Harness/AUTONOMY.md) happen in the owning checkout.

**Worked example.** Orbit is a fictional game. Its first milestone is M01, revision 1. A shot at tick 0 starts a cooldown. A shot at 9 should be rejected and the weapon should be ready at 10. A player still needs to judge the feedback. Substitute your own game, timings and runner. These examples confer no approval.

**Short route for a first build.** Start with 01, 03 and 04. After installation use 05 for the inventory. Use 07 for one decision. If disconnected, transfer 09 once. Prompts 08 and 10 are alternatives or planning aids. Prompts 11–17 are for supervised work, exceptions or a required external review. After separately authorized return publication, use 18–20.

## Design the game

### 01 · Start from a blank page

**ChatGPT Project.** Use this before choosing systems or tools. Leave with a playable question and a short list of decisions.

~~~text
I am starting [game] for [players and platform]. I want the player
to feel [experience]. My constraints are [time, team and tools].
Use the Project instructions. Separate decisions I have made from
your suggestions. Describe one minute of play in terms of actions,
feedback and consequences. Propose the smallest way to test the fun.
Ask only the questions that could change that test. Stay in design.
~~~

### 02 · Compare two designs

**ChatGPT Project.** A narrow decision can often be settled with one experiment.

~~~text
For Orbit, compare a fixed weapon cooldown with a heat meter.
Judge both on player choice, feedback, tuning effort and the cost
of a one-room prototype. Give one strong reason against your pick.
Recommend one playtest that could change the decision.
~~~

### 03 · Prepare a system decision

**ChatGPT Project.** Use when the team needs a stable rule to build against.

~~~text
Consolidate the proposed [system] design. Specify player intent,
state owner, inputs, transitions, edge cases and failure recovery.
Show one normal sequence and one counterexample. Identify assumptions,
alternatives rejected and effects on existing systems. End with
the exact decision I need to make. Wait for my system approval.
~~~

Record the actual decision, who made it, a durable reference and a timestamp with time zone. Use the [decision form](templates/PRODUCER.md#system-and-milestone-decisions). A system decision permits milestone planning. The milestone needs its own decision.

## Prepare a milestone

### 04 · Cut the first playable down to size

**ChatGPT Project, after system approval.** Aim for a build a person can try.

~~~text
Using [approved design and reference], draft the smallest playable
M01. Describe how to start, act, see the result and reset. Give each
criterion an ID, expected result and automated or human owner. Specify
in-scope targets, excluded features, dependencies and proposed write
paths. Split units only where each has a verifiable result. Flag any
missing test capability. Show a proposal for review. Do not issue K13 yet.
~~~

For Orbit, a player fires at a target, sees recharge feedback and can try again. Defer matchmaking. A single timing check cannot establish that the feedback is readable.

### 05 · Find out what the game already has

**Codex, read-only at the installed game root.** Use this to bring repository facts back to the design chat.

~~~text
Read AGENTS.md and Docs/Harness/OPERATIONS.md. Run
python -B Tools/BH/bh.py preflight
python -B Tools/BH/bh.py inventory
Report the game ID, synthetic flag, targets, branch, full HEAD,
active-task flag, relevant module roots and actual bound runner IDs.
Identify which game tests can measure [criteria]. Mark anything
unavailable. Return a short, shareable summary without private paths,
credentials, local bindings or raw logs. Do not edit, bind or plan.
~~~

An empty module list is normal for a new game. If no real test can measure the change, use 06. Otherwise continue to 07.

### 06 · Design a missing test before the first build

**Codex, read-only.** Use this for initial setup or a missing trusted runner. During an approved run Codex can add cases in writable paths that a pinned runner already exercises.

~~~text
Propose the smallest game-owned test for Orbit's firing rule. Given
a shot at tick 0, check denied input at 9, ready at 10 and a separately
reset control at 11. Explain how to catch a one-tick delay, which code
will actually run and how to distinguish a missing build from a failed
assertion. Suggest a protected helper path, runner ID, exact observations
and required dependencies. Return the design only. Do not invent a pass.
~~~

For the minimum boundary check, the producer could use the following mapping. The [runner guide](profiles/VERIFICATION.md) explains the evidence formats. Confirm the real binding with 05. A missing runner keeps the handoff in draft.

| Criterion | How to check it | Required evidence |
| --- | --- | --- |
| `Timing` · automated | Bind the reviewed `ShotTiming` runner. Reset before each attempt, fire at 0, then try 9 or 10. | Check `Boundary` expects both `early_denied` and `ready_at_10` with a minimum of two observations. |
| `Feedback` · human | Let a player try the candidate without explaining the cue. | Record the player's description of how they knew the weapon was ready. Leave it pending until observed. |

## Hand off to Codex

### 07 · Approve one milestone through verification

**Designer.** Use this after system approval. Supply the real inventory, runner evidence and [decision details](templates/PRODUCER.md#one-milestone-decision). Omit any request for capabilities you do not intend to authorize.

~~~text
Prepare [milestone ID/revision] from [approved system reference].
Resolve the exact owner/repo, branch, starting SHA and dependencies.
Show the handoff manifest, writable scope and exclusions. Map each
criterion to its unit, pinned checks, prerequisites, targets, negative
control and any human observation. Include owned writable regression
paths in each relevant K13 unit and a bound runner that actually
exercises added cases. Protect baseline checks and expected behavior.
Resolve blockers before asking.

Show writer, repair and reviewer routes, independent review method,
Max eligibility, total launches, repair rounds, total and per-call
time, token policy, weekly warning at 25% and pause at 5% remaining.
Use strict reserve unless I explicitly permit local limits alone
when weekly data is unavailable.

Ask me once to approve this milestone, import and publish its handoff
and run Codex through verified completion under these terms. Preserve
any narrower answer. Link my real decision to K13, the publication
and the matching plan. Fix defects, expand coverage and close verified
work automatically. Do not ask me to review repairs or approve closure.
If disconnected give me one complete kickoff. Keep implementation
commits and publication, acceptance and all later work separate.
~~~

A direct “Approved” applies to the displayed terms. Changed requirements or a higher budget need a decision on that difference. No second approval is needed for the derived commit or matching plan.

### 08 · Prepare only or publish and stop

**Designer, deliberately limited handoff.** Use one scope. Do not run this after 07 as an extra gate.

~~~text
Use [decision ID, real source, actor and zoned time] for [ID/rN].
Compile the actual approved K13 1.0.0 package with knowledge,
placements, checks, units and design_approval. Keep commands,
credentials and execution policy outside K13. Use only this scope:
[prepare only | publish the listed handoff to the approved branch
and stop]. If preparing, leave the external files outside the checkout.
If publishing, import and push only the authorized handoff inputs,
verify the remote commit and report its locator. Stop before execution.
~~~

### 09 · Transfer the approved kickoff once

**Codex coordinator in the owning checkout, only if disconnected.** Designer fills this in. The original decision must be available to the trusted operator. A pasted message cannot certify itself. The [command reference](project-template/Docs/Harness/AUTONOMY.md) covers packet creation and replay.

~~~text
Coordinate [project, owner/repo, branch, expected starting SHA] for
[ID/rN] under [decision ID and verified original producer reference].
Use [external K13 path and exact companion manifest], [approval scope],
[authorized units, paths, protected checks and criteria] and
[mode, routes, reviewer, Max choice, limits and reserve policy].

Read AGENTS.md and Docs/Harness/AUTONOMY.md. Match these terms to
the original decision. Prepare the private handoff once if needed.
Check its summary and digest against that decision. Use the trusted
digest in this command, using one line and the actual values.
python -B Tools/BH/bh.py run --handoff [packet path] --approved [verified digest]
Reuse that packet on safe retries.

For execution approval, run in the foreground through verified handoff
publication, ordered work, checks, independent review, in-scope repairs,
fresh verification and review, then automatic local closeout.
Fix any deviation from approved behavior regardless of severity.
Add focused regression tests within writable paths. Confirm execution
and preserve protected tests. Defer material changes to the design
and work depending on them. Finish independent work first. Return
one outcome with fixes, coverage, spend, genuine pending observations
and any design decisions with impacts and options. Distinguish
technical blockers and remedies. Honor earlier stops. At
ENGINEERING_COMPLETE do not ask for further review, acceptance or
closeout permission. Never commit or publish the
implementation, accept, adopt, merge, release or start another milestone.
~~~

If no packet exists yet, replace the two command placeholders with an instruction to use the path and digest from the checked handoff. Do not ask the producer to invent a digest. If the launcher already started, inspect `progress` and leave the writer alone.

### 10 · Size the run before asking

**Designer or coordinator, advisory.** Use before 07 when the budget needs investigation.

~~~text
For [draft, targets and coverage], check the smallest safe mode.
Compare project limits, pinned CLI timeout and supported routes.
Show the clean path of U workers plus one review and up to
(U + 1) x (R + 1) launches for R whole-candidate correction rounds.
Reserve a fresh review and keep overall elapsed time bounded.
Compare local token accounting with the weekly allowance policy.
Flag unavailable data and human requirements. Do not start any calls.
~~~

## Implement and verify

### 11 · Implement one authorized unit

**Codex, supervised manual writer.** Skip this prompt for an autonomous run. Use only in `EXECUTING` after the producer checks the current unit. Give the writer the exact scope.

~~~text
Read AGENTS.md, Docs/Harness/WORKER.md and [canonical package path].
The producer has approved plan [digest] at [base SHA]. Implement only
[current unit ID] in [approved paths] for [criterion IDs]. Inspect
existing owners and callers first. Reproduce the problem or record
the baseline. Make the smallest change and summarize changed files,
verification still needed and risks. Stop on any design conflict.
Leave protected tests, control files, coordinator commands, commits,
publication and delegation to the producer. Stop after this unit.
~~~

**Supervised path only.** Run `check` and `verify` after the edit. Repeat 11 for each next unit. After the last unit, run **one additional** `verify` without a profile. Look for `REVIEW`. A diagnostic profile alone cannot advance a unit.

### 12 · Investigate a failing check

**Codex, read-only.** Give one redacted failure and enough context to reproduce it.

~~~text
Inspect [check ID, target, candidate and redacted failure]. Compare
expected and observed behavior. Identify the first divergence, give
two plausible causes and the smallest test that separates them.
Distinguish a measured FAIL from BLOCKED prerequisites and ERROR
in the test infrastructure. Propose a scoped fix or the missing setup.
Do not change files, expected values, fixtures or receipts.
~~~

A measured failure in `FAILED` may allow the producer to run `repair` within the approved limits, then use 11 again. For environment errors, preserve the run and follow [recovery](project-template/Docs/Harness/OPERATIONS.md#recovery).

### 13 · Escalate a scope conflict

**ChatGPT Project.** Use only for material changes in the consolidated report after all safe independent work.

~~~text
Read the end-of-run report for [milestone, revision and plan].
For each material choice, identify the approved rule, evidence,
impact, deferred units and possible solutions. Recommend the smallest
coherent change. Group the decisions I need to make. Preserve completed
work and distinguish missing tools or proof from design changes.
~~~

### 14 · Recover after a pause or a budget stop

**Codex coordinator, original checkout.** Start here after an interruption. Keep the original local runtime intact.

~~~text
Check for a running writer before doing anything. If one is active,
report that and stop. Otherwise run preflight. Only if a plan exists,
read status, check and usage. Report branch, plan, phase, current unit,
last verified evidence, pending calls, limits and next safe action.
Do not resume, launch a worker, clear locks, edit state or discard work.
~~~

A budget stop and a saved `PAUSED` checkpoint need different actions. See [usage recovery](project-template/Docs/Harness/USAGE.md#when-automation-stops).

## Review the candidate

For an approved isolated reviewer the harness requests review automatically. Use the following prompts for a separate assessment, supervised workflow or investigation. Never present a second opinion from a writer's own conversation as an independent verdict.

### 15 · Review behavior and implementation

**Read-only reviewer at `REVIEW`.** Provide the approved package, base SHA, candidate digest, diff including new files and evidence. Use a separate assessor where required.

~~~text
Assess [candidate] against [base and package]. Review specification
compliance and implementation quality separately. Cover every
criterion ID, cite measured evidence, list pending human checks and
give a concrete reproducer for each issue. Check ownership, callers
and unintended behavior. Return a verdict matching .bh/verdict.schema.json
with verdict, findings, criteria and evidence. Use PASS only with
empty findings. Do not edit, run the coordinator or claim independence.
~~~

### 16 · Review a security-sensitive change

**Read-only reviewer.** Use when data, permissions, identity or authoritative state crosses a trust boundary.

~~~text
For [approved change], trace the input to the component authorized
to decide it. Compare ownership checks, rejected requests, duplicate
delivery, error disclosure and recovery against the protected policy.
For each concern cite the changed path, expected control and test
evidence. Separate untested assumptions from confirmed findings.
Use the supplied code and local evidence only. Do not contact services.
~~~

### 17 · Challenge test quality

**Read-only reviewer.** Ask this when all checks pass but you suspect a gap.

~~~text
Find one plausible incorrect implementation of [criterion] that the
current tests could accept. Show the missing assertion and a clean
control. For example, a cooldown ready one tick late can pass tests
at 9 and 11 if 10 is never checked. For visual work distinguish input,
simulation and rendered output. Propose the smallest additional test.
Do not modify the approved checks or invent run results.
~~~

**Supervised path only.** Review and record the real verdict against the candidate. Enhanced and Release require separate independent assessment. At `READY_FOR_HUMAN_REVIEW`, generate the return, inspect, commit, reconcile, verify and publish it using the [outbound procedure](github/EXCHANGE.md#outbound-path). Keep the checkout for acceptance.

## Return to ChatGPT

The automatic local return ends engineering work at ENGINEERING_COMPLETE. Prompts 18–20 support an optional audit, a playtest or a separate product decision. They are never required to close autonomous engineering. Use prompt 13 for a material design hold.

### 18 · Evaluate the engineering return

**ChatGPT Project.** Supply the [locator](templates/PRODUCER.md#game-locator). If the branch is inaccessible, attach the exact exported records and diff.

~~~text
Review [game repo, branch and full return commit]. Read [package path]
and [Docs/BH/State/M01/r1/actual-plan-digest/latest.json]. Follow the
referenced Implementation and Verification records for [candidate].
State what you could read. Compare the diff to the approved decisions.
For each criterion give expected, observed, evidence and remaining doubt.
Identify any material design conflicts, technical blockers and genuine
pending playtests. Do not request approval to close verified work.
~~~

### 19 · Run a focused human playtest

**ChatGPT Project and player.** Have the player use the named build before writing observations.

~~~text
For [candidate] make a short playtest card for each human criterion.
Give starting conditions, actions and a neutral question. Leave the
observation blank. For Orbit, ask when the player believed the weapon
was ready and which cue they used. Do not tell the player the expected
answer or infer an observation from automated tests.
~~~

### 20 · Record the decision or request a revision

**ChatGPT Project.** Supply the actual playtest findings and disposition. Never paste example observations as evidence.

~~~text
For [candidate and return commit], my decision is [accept, fix,
redesign or defer]. My actual observations by human criterion ID
are [observations]. Record my decision with [name, time and source].
For acceptance, draft the observations JSON using exactly those human
IDs and flag missing entries. For a change, describe the smallest
new revision and the tests to preserve. Do not overwrite a prior
revision, record terminal acceptance or publish anything.
~~~

**Optional acceptance record.** Only after acceptance, run `accept` for that digest, export again and repeat the publication checks. Review the catalog separately. Follow the [closing steps](QUICKSTART.md#close-the-milestone). For a revision preserve the old return and resolve the active plan before importing new work.

### 21 · Continue on a different device

**ChatGPT Project.** Copy the last confirmed locator into the next conversation.

~~~text
Resume [game] from [repo, branch, full SHA, milestone ID and revision,
package and latest State pointer if present]. Confirm which sources
are available. Summarize approved decisions, open work, unresolved
evidence and the next decision in under 150 words. If a source is
missing, ask for the specific file. Do not assume local execution
state moved with this conversation.
~~~

### 22 · Plan the next milestone

**ChatGPT Project.** Use the accepted build and real player feedback to decide what comes next.

~~~text
From [accepted commit and observations], identify the largest remaining
uncertainty about the player experience. Propose one small next milestone,
what it would teach us and what can wait. Separate game defects from
recurring harness gaps. Capture one reproducible example of any gap.
Stop before approving the work or changing the harness.
~~~

## Optional work

### 23 · Scope a browser or multiplayer check

**ChatGPT Project.** Use only when a real target is in scope. Start with [target evidence](project-template/Docs/Harness/TARGETS.md) or [K14](chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md).

~~~text
For [target and approved behavior], propose the least expensive
measurement that could disprove it. For browser play, trace an input
through game state to a visible change. For multiplayer, distinguish
relay delivery, server decisions and remote observation. Identify
existing evidence we can reuse, the missing proof and any permission
needed for a future run. Do not launch services or request secrets.
~~~

### 24 · Check a workstation before installing

**Codex, from the studio distribution.** Use when setting up a new game or diagnosing a prerequisite. This asks for a preview only.

~~~text
Check this BH Codex Harness v1.6.1.6 distribution and the separate
game Git root at [path]. Run python -B verify_release.py and inspect
the game branch, HEAD and existing work. If appropriate, preview
a manual installation with install.py preview. Derive the ID from Git
and the approved registry where applicable. Compare recommended
and existing targets. Explain conflicts, prerequisites and proposed
changes. Distinguish optional tools from actual blockers. Do not
apply, edit, push, run live probes or start another model session.
~~~

### 25 · Add a useful prompt to this library

**Maintainer.** Keep a new entry when it solves a recurring problem. Remove private details, confirm the example against the current workflow and update the index.

~~~text
Turn [recurring task] into one reusable prompt. Give it a descriptive
title, where to run it, prerequisites, one short copyable example,
the expected result and a clear stopping point. Use fictional inputs.
Explain which decision belongs to the producer. Return a draft for
review without modifying the repository.
~~~

## Choose and test a pattern

### 26 · Choose a design before handoff

**ChatGPT Project.** Use after defining the behavior and before freezing the milestone. Ask for a decision you can test.

~~~text
For [rule] in [milestone], identify the owner of each changing
value, its lifetime and what happens on reset or retry. Compare
the simplest direct implementation with one relevant game pattern.
Explain the failure each prevents and the added complexity.
Keep simulation decisions independent of rendering and transport.
Give me one counterexample and expected observations for K09.
Flag assumptions and any performance claim that needs measurement.
Return a proposed decision for my review. Do not change the package.
~~~

### 27 · Challenge a boundary and its evidence

**Codex, read-only in the game checkout.** Supply a real requirement and evidence paths. Adapt the example if your rule differs.

~~~text
Use bh-game-programming-patterns to review [unit and evidence].
For Orbit the weapon fires at tick 0 and becomes ready at tick 10.
Check fresh trials with a second trigger at 9, 10 and 11. Distinguish
consumed inputs from accepted shots. Count each transition and
compare native and Wasm results against independent expected rows.
Which case catches a one-tick delay even if both targets agree?
Cite the first differing tick, field and values or mark the evidence
missing. Check C++ ownership, lifetime, reset and tool coverage.
State which visible or multiplayer effects remain unverified.
Return findings only. Do not edit, bind, approve or accept work.
~~~

## Verify gameplay and design

### 28 · Review a portable C++ gameplay change

**Codex, read-only in the game checkout.** Use before accepting a candidate.

~~~text
Review [candidate and unit] with bh-game-programming-patterns.
Classify what varies as tuning, algorithm or legal transition.
Use the relevant SOLID questions to inspect a real caller and
its dependencies. Show who owns shared definitions and live state.
What would break if a second match ran without graphics or a HUD?
Identify a substitute that could violate an existing guarantee.
For each material risk, name the smallest distinguishing test,
the evidence present and any missing proof. Avoid speculative
refactors. Do not edit, approve or change test criteria.
~~~

### 29 · Investigate a browser gameplay failure

**Codex, read-only.** Supply approved expectations, the pinned build identity and a private evidence location.

~~~text
Inspect [approved scenario and evidence] for [build and target].
Identify the first differing checkpoint. Compare trusted input,
simulation tick and state, camera pose and measured PNG landmarks.
Check that hiding the visual kept the shot active, the late HUD
showed current hull, the idle tick added no hit and restart reset
the match. Distinguish stale or incomplete evidence from a measured
gameplay failure. Report the smallest reproduction, the likely owner
and what still needs human playtesting. Do not run a live service,
edit files or advance the plan.
~~~

## Design and test UI

### 30 · Specify one screen in ChatGPT

Use before system approval. Bring the existing style guide, devices, layout constraints and a scene if available.

~~~text
Use Uma UI to design [screen] for [player decision and scenario].
Draft a Design/Interface screen brief and an Architecture/InterfaceAdapter
page. Specify states, theme roles, exact displayed examples, focus path,
input owner, shortcuts, cancellation, error recovery and persistence.
Account for [viewports, language, motion and devices]. Include a value
that changes while the screen is open. Separate player judgment from
state, text and visual tests. Flag decisions and wait for my approval.
~~~

### 31 · Implement one approved screen in Codex

Use only for an authorized manual unit. Automated units use the normal coordinator.

~~~text
Implement [unit] within the approved paths using bh-game-ui.
Consult bh-input-systems for focus, shortcuts and device changes.
Read the approved interface contract, reuse existing components
and trace the authoritative value to the rendered text and gauge.
Check initial, changed and restored states and background input.
Stop on design conflicts. Leave bindings and approved checks intact.
Report changed paths, evidence, unsupported devices and limitations.
~~~

### 32 · Challenge the interface evidence

Use in read-only Codex review before playtesting.

~~~text
Use bh-ui-verify on [candidate, criterion IDs and evidence].
Compare visible text, graphic, committed state and focus at the same
checkpoint. Check that opening a modal suppresses fire without stopping
online updates and that closing it restores the intended control.
Review layout bounds, alternate cues, persisted settings, scan results
and the exact detected faults. Distinguish simulation, hardware and
player observations. Identify a wrong result that could still pass.
Do not edit, publish, run services or make acceptance decisions.
~~~

## Coordinate a framework change

### 33 · Identify the owner in the game checkout

~~~text
Use bh-placement and bh-coordination for [capability] in [milestone].
Compare the local catalog, [private registry path and revision], actual
callers and consumer pins. Identify any suitable API and the smallest
change. Separate game policy from portable behavior. If shared work
is needed, draft the FMR fields and acceptance cases. Show what blocks
the current unit and what can safely continue. Stay in this checkout.
Do not publish, change the frozen plan or grant new scope.
~~~

### 34 · Review the request in the framework checkout

~~~text
As framework coordinator, verify [packet] against [registry snapshot]
and [independently confirmed digest]. Review the local module, existing
contracts, affected consumers and regression risks. Propose a bounded
provider milestone with compatibility and rollback checks. Work only
under its own approval. After tests, identify the API, committed evidence
and exact revision for the producer's delivery decision. Leave the game
and shared registry untouched.
~~~

### 35 · Verify the delivery in the game checkout

~~~text
As game coordinator, verify [delivery packet] with [original registry]
and [confirmed digest]. Compare it with the request and review the provider
commit and evidence. For the approved integration, verify the build resolves
that exact revision. Run the consumer checks and challenge a wrong pin.
Record the observed results, prior pin and rollback. Present the outcome
for a decision. Prepare the receipt and proposed registry change only after
authorization. Do not alter the framework checkout or publish automatically.
~~~

## Route planned work

### 36. Identify a provider before implementation

~~~text
Check my installed catalog and the approved private framework registry.
Compare the master with the proposed provider's copy. Show matching
implementations and planned entries separately. Give the exact owner,
ID and path. If a plan matches, draft a creation request with a measurable
test and list dependent work that must wait. If code exists, verify its
API and commit and assess reuse or extension. Leave all pins unchanged.
~~~

## Inspect an installation

### 37 · Compare a checkout with its registration

**Read-only Codex.** Use from an installed checkout with approved absolute paths. See the [coordination check](INSTALLATION.md#check-both-sides-of-a-request).

~~~text
Inspect this checkout against [approved release.json] and [approved
registry path]. Compare Git identity, registered owner and role,
exact project ID, targets, local module catalog and dependencies.
Run the installed preflight with --release and --registry if supported.
Separate project declarations, compatible modules and actual build
evidence. Report discrepancies and unresolved checks. Keep URLs with
credentials private. Do not edit, publish or open a request.
~~~

### 38 · Preview a correction

**Codex in the distribution.** Use [the repair procedure](INSTALLATION.md#upgrade-or-correct-an-identity) before a controlled change.

~~~text
For [checkout root], compare the current configuration with [approved
registry path]. Investigate any mismatch. If a repair is needed, show
the ordinary preview result and a manual --repair preview with the
approved complete target list [targets]. Identify the proposed exact ID,
history requiring review, active work, locks, receipt state and rollback
requirements. Stop before acknowledgment, apply, or any file change.
~~~

## Develop and verify a Windows client

### 39 · Scope a native host

**ChatGPT Project.** Use the approved client architecture and the current system decision.

~~~text
Read [design, approval and current delivery order]. Map the portable
rules, shared presentation, Windows host, browser host and test owners.
Identify existing modules and planned requests. Keep the first offline
trial independent of services. Separate the build, render, controls
and packaging checks from the player's judgment. List every missing
decision. Draft only the next authorized scope. Preserve K13 at 1.0.0.
~~~

### 40 · Verify a staged Windows build

**Codex in the authorized checkout.** Use the [native guide](project-template/Docs/Harness/WINDOWS.md).

~~~text
For [approved plan and check], verify the reviewed package, executable,
runtime and shader inventory. Use the protected player bridge in an
isolated session. Measure movement, marker projection and HUD state.
Check focus loss, held disconnect, neutral, Resume, release and fresh
input. Preserve the suppressed-input observations. Recheck package and
cleanup. Distinguish real devices, virtual devices, offline monitoring
and physical display timing. Report unavailable checks separately.
Do not install tools, publish, change expectations or accept the build.
~~~

### 41 · Challenge a cross-client result

**Read-only reviewer.** Use [replay](project-template/Docs/Harness/PARITY.md) and [load reports](project-template/Docs/Harness/WINDOWS-METRICS.md).

~~~text
Inspect [native and web build pins, trace, expectations and results].
Check equivalent commands and edges at the approved fixed ticks and
30/60/144 presentation schedules. Compare both to the independent
expectations and to each other. Identify the first differing field,
tick, expected and actual value. Check whether a shared sign error,
frozen picture or stale HUD would pass. Separate hardware budgets from
virtual schedules. List evidence gaps without changing the candidate.
~~~
