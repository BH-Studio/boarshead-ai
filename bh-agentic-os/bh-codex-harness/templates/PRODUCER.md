# Producer records

Use these forms in ChatGPT or a trusted producer log. Replace bracketed prompts with actual evidence. Do not import these forms as JSON. The [canonical schema](../contracts/bh.schema.json) and [complete lab package](../examples/lab/package.json) define the machine inputs. Synthetic decisions have no production authority.

## Game locator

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

## Execution authorization

I authorize work in [game] for [task and revision] at [base SHA] under [exact plan digest]. The approved paths, runner bindings, review policy and repair and time limits are those of this inspected plan. Publication, additional scope and human acceptance require separate decisions.

## Design change proposal

Use the change definition. Copy project, task and plan from status. Include current, proposed, reason, alternatives, impact, criteria, evidence and the literal status PROPOSED. Identify the smallest affected decision, costs, compatibility, rollback, tests and blocked units. Do not treat a proposal as accepted. The producer resolves the question in ChatGPT and approves a replacement revision.

## Return review

- Confirm the game locator plus exact candidate hash and return commit.
- For each criterion record expected, observed, evidence reference, status and uncertainty.
- Inspect changed paths, producer decisions, proposed module catalog and privacy of summaries.
- Identify which targets ran, which remained unavailable and which claims require player evaluation.
- Name the review author, method and degree of separation.
- Record accept, focused fix, redesign or defer, along with rationale and next action.

## Human acceptance

I reviewed [exact candidate] at [commit] for [task]. My observations for each human criterion are [ID and actual finding]. Remaining limitations are [items]. My disposition is [decision]. Record [actual producer, timestamp and durable source reference]. No release decision is implied.

## Retrospective

Record scope, starting autonomy, elapsed time, first-pass and eventual results, repairs, producer interventions, evidence gaps, review reversals, escaped defects, portability lessons and proposed changes. For each improvement identify the failure it would prevent, measurement, risk, negative control and rollback. Keep private details in the game repository.
