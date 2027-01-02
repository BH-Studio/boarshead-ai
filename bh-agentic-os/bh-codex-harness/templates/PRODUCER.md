# Producer records

Use these forms in ChatGPT or a trusted producer log. Replace bracketed prompts with actual evidence. Do not import these forms as JSON. The [canonical schema](../contracts/bh.schema.json) and [complete lab package](../examples/lab/package.json) define the machine inputs. Synthetic decisions have no production authority.

## Game locator

Use this compact block with [handoff prompt 09](../PROMPTS.md#hand-off-to-codex) or [return prompt 18](../PROMPTS.md#return-to-chatgpt). Use one confirmed revision per block. For a design draft mark missing values as unknown. Never send a local path as a substitute for a readable remote file.

~~~text
Game ID                  [project ID]
Repository and branch    [owner/repo] [branch]
Confirmed Git commit     [full SHA, specify handoff or return]
Milestone and revision   [M01/r1]
Package                  Docs/BH/Milestones/M01/r1/package.json
Plan digest              [full digest when a plan exists]
Candidate digest         [full digest when returning work]
State pointer            [actual path printed by return, if present]
Decision needed          [one sentence]
~~~

Replace both occurrences of M01/r1. Git identifies the published commit. The plan digest identifies the approved work. The candidate digest identifies the files under review. Use the recorded value for each.

- Game project and repository [stable ID and owner/repository]
- Named branch and confirmed commit [branch and full SHA]
- Approved revision and path [ID, revision and package file]
- Accepted context [decision records and knowledge paths]
- Current State pointer [exact relative path and commit, if present]
- Decision needed [one sentence]
- Access limits [what the current client can actually read or write]

## System and milestone decisions

- Player problem, intended experience and selected design [state each]
- Alternatives, tradeoffs and rationale [strongest rejected option and why]
- Layers, contracts, version and dependencies [trace shared consumers]
- State owners, persistence, scale and compatibility [include recovery]
- Approved milestone scope and non-goals [name writable and protected roots]
- Criteria, real runner IDs, human checks and target coverage [include negatives]
- Unresolved blockers [explicit list]
- Actual producer, dated source and decision [record system and milestone separately]

## One milestone decision

Use this before [one kickoff](../PROMPTS.md#hand-off-to-codex). Complete the draft first. Show the proposed terms and resolve blockers. Keep the actual decision and later receipts in the trusted producer record. Store no credentials or private runtime files in Git.

~~~text
Decision ID and system reference    [ID] [approved system]
Owner and base                      [project] [owner/repo] [branch] [full starting SHA]
Milestone                           [ID/rN] [outcome] [exclusions]
Handoff files                       [package] [projected pages] [protected companions]
Implementation                      [ordered units and writable paths] [protected paths]
Regression coverage                 [owned writable test paths] [runner that executes new cases]
Proof                               [targets, criteria, runner IDs, observations] [human items]
Review                              [isolated machine if permitted, or external] [why]
Routes                              [mode, writer, repair, conditional Max, reviewer, effort]
Ceilings                            [rounds] [launches] [total and per-call time] [token cap or monitor]
Weekly reserve                      [warn at 25%, pause at 5%] [strict or explicit local fallback]

Approve this milestone, publish its handoff to this branch and run Codex
through fixes, expanded coverage and automatic verified closeout?
~~~

A direct “Approved” covers import, one handoff commit and push, remote read-back and the matching engineering run. An ENGINEERING_COMPLETE return closes verified work. Defer material design changes and bring one report of impacts, options and affected units after completing independent work. Record narrower instructions verbatim. Keep preparation only, publication only and legacy decisions within their original scope. No implementation commit, implementation publication, acceptance, adoption, release or next milestone follows automatically.

| Record | Capture when available |
| --- | --- |
| Original response | Decision ID, actor, decision source, zoned time, actual wording and authorized scope |
| Verified handoff | Same ID, approved manifest, repository, branch, base, resulting commit and verified paths |
| Engineering run | Same ID, verified coordinator digest, local plan, candidate, final evidence, reviewer provenance, usage, remaining observations and local return pointer or blocker |

These are linked records of one decision. Never invent additional approvals or enter placeholder references. See the [coordinator guide](../project-template/Docs/Harness/AUTONOMY.md).

## Execution authorization

Use this separate form only for supervised plans or an explicit earlier stop before execution.

I authorize work in [game] for [task and revision] at [base SHA] under [exact plan digest]. The approved paths, runner bindings, review policy and repair and time limits are those of this inspected plan. Publication, additional scope and human acceptance require separate decisions.

## Design change proposal

Use the change definition. Copy project, task and plan from status. Include current, proposed, reason, alternatives, impact, criteria, evidence and the literal status PROPOSED. Identify the smallest affected decision, costs, compatibility, rollback, tests and blocked units. Do not treat a proposal as accepted. The producer resolves the question in ChatGPT and approves a replacement revision.

## Return review

Use this for optional product review and supervised delivery. Autonomous closeout needs no further decision.

- Confirm the game locator plus exact candidate hash and return commit.
- For each criterion record expected, observed, evidence reference, status and uncertainty.
- Inspect changed paths, producer decisions, proposed module catalog and privacy of summaries.
- Identify which targets ran, which remained unavailable and which claims require player evaluation.
- Name the review author, method and degree of separation.
- If a product decision was requested, record it with rationale and the next action.

## Human acceptance

I reviewed [exact candidate] at [commit] for [task]. My observations for each human criterion are [ID and actual finding]. Remaining limitations are [items]. My disposition is [decision]. Record [actual producer, timestamp and durable source reference]. No release decision is implied.

## Retrospective

Record scope, starting autonomy, elapsed time, first-pass and eventual results, repairs, producer interventions, evidence gaps, review reversals, escaped defects, portability lessons and proposed changes. For each improvement identify the failure it would prevent, measurement, risk, negative control and rollback. Keep private details in the game repository.
