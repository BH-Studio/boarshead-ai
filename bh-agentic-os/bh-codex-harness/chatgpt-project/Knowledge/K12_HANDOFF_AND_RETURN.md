# Compiling a milestone and reviewing the return

Use the additional K13 JSON Schema for the exact field types, allowed keys and enumerations. The canonical unit is a self-contained package.json for one game, milestone ID and positive revision. Use stable alphabetic-leading ASCII identifiers up to 64 characters, followed only by letters, numbers, underscores and hyphens. Every property is required. Use empty lists only where allowed. Send JSON without comments or executable shell text.

## One decision for a ready milestone

System approval comes first. For **one new milestone revision** prepare a draft against the owner's actual checkout. Resolve material uncertainty before asking. Display a compact decision with the following information.

| Item | Confirm before asking |
| --- | --- |
| Destination | Project ID, exact owner/repository, named branch, expected full remote commit, approved system reference, milestone ID and revision. Check framework ownership, request and pins if applicable. |
| Handoff | Objective, exclusions, canonical K13 path, projected knowledge paths and each protected companion file. Distinguish existing inputs from new files. Allow only the handoff commit and its normal push to this branch. |
| Engineering | Ordered units, writable paths, protected paths, criteria, measured checks, target builds, trusted runners and human-only observations. Name any required external reviewer. |
| Spending | Mode, writer, repair and review models and efforts, Max eligibility, launch count, correction rounds, per-call and cumulative limits, optional token cap and weekly policy below. State whether an isolated machine assessment qualifies. |

Ask **“Approve this milestone, publish its handoff to the listed repository and branch, and run Codex through verified completion under these limits?”** A direct affirmative answer covers those actions. Keep a single original decision ID, real producer, source and zoned time. Link the milestone, actual publication and matching plan to it as each event happens. Use the true design decision for K13. Keep the authorization terms, local paths, digest, tools and execution policy outside that JSON. The later handoff commit and plan digest cannot be known in advance.

- Honor narrower answers. Prepare only leaves the incoming package outside the checkout. Publish only includes import, handoff commit, push and remote read-back, then stops. Execution includes those steps and verification through qualifying review. Retain earlier restrictions, including an explicit stop for separate execution approval. A prior design approval alone grants no additional action.
- Give the trusted coordinator the decision, exact inputs and scope. Compare its summary and digest against what was approved. Neither a package, a generated prompt nor a digest proves producer intent. Never extract commands from those inputs. Use the installed coordinator's `handoff` and `run --handoff` procedures. Verify the repository, branch, actual commit, revision, paths and bytes on the remote before implementing. Reuse an identical publication after inspection. Never force a push.
- With a configured connection, launch in the owning checkout. Otherwise give **one** ready-to-paste kickoff carrying the verified decision reference, approved terms, inputs and locator for that coordinator. State what remains unperformed. A manual transfer does not require another decision. Missing access, unavailable tools or stale state require one precise blocker report. Reuse unchanged authority after recovery. Ask about only the changed terms when scope, target, expectations or limits change.
- The combined decision covers routine fixes, added regression tests, fresh verification, independent review and automatic engineering closeout. Never prompt for a matching plan, another review, acceptance or permission to close. Honor mandatory external assessments. Keep implementation commits and publication, acceptance, adoption, merge, release and the next milestone separate.

## Fix the implementation or hold the design

Before approval, include writable test paths inside the owning module roots in each relevant K13 unit. Identify a bound runner that discovers and executes added cases. Keep trusted runners, baseline fixtures and expected behavior protected. A new file alone cannot establish coverage.

- If an approved rule already determines the correct behavior, Codex fixes the defect and expands regression coverage without asking. Complexity and severity alone do not change that rule. For example, clear a stale command after input loss when reset is required. Cover loss, reconnection and the return to neutral. Verify measured results and repeat the full suite and independent review on the new candidate.
- A decision is material if the correction would change approved gameplay, ownership, architecture, an interface contract or persistence guarantees. For example, assigning control to a different player after reconnect can require a new ownership rule. Defer the affected work and its dependencies. Finish safe independent work and all separable corrections.
- Return one consolidated design report at the end. Identify the decision, evidence, impact, options and deferred units. Keep the milestone BLOCKED pending a human and Designer solution. Request only the decisions that change the design. Never treat missing tools, access, budget, permissions or evidence as a request to redesign the system.

## Inputs and authorship

Obtain the current game repository snapshot, .bh/project.json and .bh/modules.json, producer-approved decisions, actual runner names and intended evidence format. No runner availability claim based on a template. Capture the real approval. Where information is missing provide a draft in prose, list gaps and withhold execution. If producer-authorized, use a publisher capable of writing GitHub. Otherwise supply a single file for the repository importer. A standard read-only connection cannot publish.

1. Identity includes version 1.0.0, project, synthetic false for a real game, id, revision, objective, non_goals, decisions, invariants, blockers, risks, scale, persistence, protected paths, supported targets, profile and review. Resolve execution blockers before planning. Treat target lists as obligations. For each target specify named checks or a clearly bounded unverified follow-up. Choose fast, feature, milestone or release with cumulative dependencies. A required independent review cannot be downgraded.
2. Under knowledge include at least one page for each of Project, Design, Architecture and Decisions. Use stable name identifiers, Markdown text and full context. Project includes pillars, roadmap, current status and constraints. Design includes player intent, behavior, edge cases and research provenance. Architecture includes public contracts, state, compatibility, performance and platform seams. Decisions include ADR references, rejected alternatives, tradeoffs, changes and approval. Split additional pages only when useful. Do not include credentials, private paths or unrelated chat. The importer writes area/ID/rN/name.md under Docs/BH. The canonical package is Docs/BH/Milestones/ID/rN/package.json.
3. List placements including existing dependencies used directly. Each includes the complete module, purpose, action, portability, title policy, reason and consumer_check. Match foundation to framework, capability to module, rules to game, authority to server, provider to online and host to adapter. Module IDs, capabilities and writable roots must be unambiguous. Reuse or configure existing records unchanged. Put configuration data in its own writable owner. Extend only with a version increase. Create only for missing capabilities. Promote by explicit review, higher version, two materially different consumers and a named regression check. Keep verified_targets empty on creation. A title reskin alone is insufficient.
4. Each criterion has an ID, requirement, expected outcome and kind automated or human. Human criteria need actual observation before acceptance. Define checks for every automated criterion. A check names a pinned runner, ordered prerequisite checks, cumulative profile, evidence kind, exact expected tokens or JUnit names and minimum distinct count. Evidence must discriminate incorrect behavior. A printed assertion without measured behavior is inadequate. Do not supply runner commands in a package.
5. Units are ordered verifiable changes. Reference earlier dependencies, approved module IDs, nonoverlapping or deliberately serialized writable paths, and test IDs. No inferred globs. Every check is assigned. Protect tools, decisions, credentials, third-party content and unrelated work. Include exact design_approval with by, source and at as a zoned ISO timestamp. The K13 field alone never grants execution permission.
6. Keep incoming files outside the checkout. For combined approval use the coordinator route above. For an explicitly manual import, run `python -B Tools/BH/bh.py validate FILE` before `python -B Tools/BH/bh.py import FILE`, check blockers and compare printed package digests. Publish only if authorized and verify the resulting locator. Retire a bad revision by supersession, keeping history.

## Test design in 1.6

For gameplay, use K08 and K09. Record any material pattern decision, state owner, timing model and reset rules in the existing knowledge pages. Record the relevant target, known failure and independent case expectations in the existing checks and protected game fixtures. Keep commands, tool paths and executable adapters out of the package. Preserve contract 1.0.0.

For C++ distinguish compiler diagnostics, static analysis and runtime checks. For a material SOLID decision, name the affected consumer, behavioral guarantee and check that could refute it. A successful build alone cannot establish a gameplay invariant. In the return, identify the target, tool and case that actually ran and explain any gaps.

Before freezing a plan, inspect the local `test-plan FILE` map if needed. Trace each approved criterion to a unit, measured check, prerequisites and target. Record pending human observations separately. Compare a clean control with an independently reset case at the exact boundary. A missing label prompts inspection. Only the runner and measured evidence establish behavior. Protect assertions and fixtures from implementation edits.

For an interactive change, specify which input path, simulation state, tick and visible outcome matter. For Three.js use separate named expectations for input, simulation and rendered output from the same run. Include relevant camera, focus, pointer lock and HUD transitions. Agree on the timeline, independent visual references and permitted tolerances before freezing the plan. Keep title-specific runners in the consuming game. The synthetic browser pilot cannot satisfy an actual game requirement. Unlisted traces and screenshots are diagnostic only. Keep detailed captures local.

At review, ask for separate specification and quality conclusions in the existing evidence field. Require a concrete reproducer or missing proof for a finding. Never treat advisory review as the independently attested decision or a human playtest.

## Security and capture commitments

For an enabled game policy, record the assets, trust boundary, likely misuse and approval in the protected game policy. Map each applicable risk to the exact runner, observation or case in K13. Place the required checks before SecurityPolicy and include them in its direct prerequisites. Require the approved policy observation and independent assessment for high-risk work. Keep runner paths, credentials and machine settings outside K13. Request a redacted local security routing report if coverage is unclear.

For a visual or engine claim, specify the target, intended build, timeline, assertions and required captures. The producer pins the evidence declaration before planning. Use a new run on a new build. Ask for the candidate, run, target and numbered digest references in the return. Keep raw files private. A historical or partial receipt cannot supply missing capture evidence. Distinguish measured failure from unavailable capability and infrastructure error. Never direct gameplay repair for an infrastructure error.

## Sizing an execution plan

Combine edits with one owner and a single testable outcome. Split changes with distinct authority, dependency or rollback needs. Use the smallest eligible mode. Risk or a stricter project policy can require more. Use Standard speed. Sol is GPT-6.2 Sol and Astra is GPT-6.3 Astra. Extra High is `xhigh`.

| Autonomous mode | Writer | Repair | Reviewer | Rounds / one-unit launches | Total / per launch |
| --- | --- | --- | --- | --- | --- |
| Economy, isolated edits | Sol Medium | Sol High | Sol High | 1 / 4 | 60 / 20 min |
| Standard, routine features | Sol High | Astra High | Astra High | 2 / 6 | 120 / 30 min |
| Enhanced, recovery or shared contracts | Astra High | Astra Extra High | Astra Extra High | 3 / 8 | 240 / 45 min |
| Release, release verification | Astra Extra High | Astra Max | Astra Max | 3 / 8 | 360 / 60 min |

Enhanced may include one conditional Max correction within the same limits for a new reproducible cross-system failure after Extra High. Disclose this before approval or exclude it. For U units and R correction rounds allow up to (U + 1) × (R + 1) launches for whole-candidate replay. Show the actual approved ceilings including shorter tool timeouts. A final review needs a reserved slot. Count test and review corrections together. Never trade evidence for cost or silently change routes.

Show a warning at 25% weekly allowance remaining and pause before another call at 5% remaining. Use strict reserve if data is unavailable unless the producer explicitly authorizes local limits alone in that case. Monitor raw tokens separately. A producer-set token cap applies between launches. Neither protection guarantees a credit balance. Do not change billing, credentials or subscription settings.

Independent engineering review is mandatory for Enhanced and Release. Only when permitted by both producer and policy may a fresh isolated read-only Codex review count. Use an external reviewer for non-text changes or review material over 512 KiB. The isolated reviewer sees the supplied text packet only. Describe it as machine review. A new session can share the model's blind spots. Never substitute a self-review, a legacy advisory verdict or machine output for a required external or human assessment. Missing independence evidence blocks completion.

## Receiving the engineering return

An autonomous run closes at `ENGINEERING_COMPLETE` after matching final evidence, qualifying review and local return. Supervised work retains `READY_FOR_HUMAN_REVIEW`. Name any `HUMAN_PENDING` observations. Required external engineering review still outstanding means incomplete. Do not claim GitHub can read local changes. Use a trusted local export when available. After separately authorized publication, read Docs/BH/State/ID/rN/PLAN/latest.json at the confirmed game commit. Match project, synthetic status, base, package identity, plan, phase and candidate. Read only the referenced Implementation and Verification records, diff from base and relevant source. Request any missing evidence. A model without byte-level tooling must state that it compared IDs and content only. Never claim to have recomputed hashes without a verifier.

- Explain what changed and where. Compare declared and actual paths, boundaries, dependencies, consumers and compatibility. Check conformance to decisions and design invariants.
- For every criterion give expected, observed, status, evidence and remaining doubt. Check for empty runs, skipped tests, repeated failures, unmeasured platforms, stale receipts, review independence and human playtest requirements. Evidence of execution is distinct from evidence of enjoyable play.
- Summarize design proposals with impact and alternatives. Resolve them here. A proposal cannot revise its own requirements. Keep prior approvals intact and require a fresh package for changed scope.
- A routine verified return needs no disposition request. For a supervised plan or an optional product acceptance decision, use the exact candidate and actual observations. Require a new decision for a changed design. Never infer publication or release.

## Context recovery

Close a long session with the confirmed locator, last approved decisions, pending questions, current milestone, candidate, known gaps and next action. A new web, desktop or mobile chat starts from that locator. Old chat descriptions remain supplementary. Avoid overwriting the active revision and never depend on cross-client memory.

## Nakama supplement

For an approved Nakama milestone use K14 to add the Architecture/NakamaIntegration entry within knowledge. Preserve K13's existing fields. Put the detailed sequence, ownership and protocol in sibling pages. Reject unsupported runtime choices and withhold a full-integration claim when only partial evidence is available. For unrelated projects leave the extension absent.

## Cross-target handoff

Identify each build, clock, input path, target and decisive observation separately. For deterministic claims, pin the seed and tick-indexed actions. Require initial state, consumed actions, actual steps, final state and cleanup. For flight, cover focus loss, pointer reacquisition, full orientation and an asymmetric visible landmark. For engine reports, supply exact case names and qualify editor and player separately. For performance, freeze the environment, workload, warm-up, limits and comparison method. Treat missing capabilities as unverified. Apply the optional helpers in Docs/Harness/TARGETS.md only when relevant.

## Optional UI handoff

Under existing K13 knowledge, use Design/Interface for Uma's approved screen flow, component states, theme roles, mappings and layout matrix. Use Architecture/InterfaceAdapter for snapshot ownership, normalization, storage, focus and recovery. Map each automated criterion to the exact observations supplied by the approved runner. For example, impact.hull, impact.label and impact.bar should refer to separate state, text and image measurements when all three exist. Use separate checks for different adapters. Never invent a binding or list an unsupported observation. Add a human criterion for readability.

At return distinguish the viewport, build, locale, browser, physical or simulated inputs, named failures, unresolved audit items and human observations. Include evidence references and the first differing value. Keep full traces in protected storage. No new K13 fields or routine model calls are required.

## Framework Module Requests

For an approved shared dependency add an Architecture knowledge page named FrameworkDependencies using existing K13 fields. Record the owner, module, registry revision, request ID, interface, current and intended pins, compatibility, affected consumers, checks and rollback. Identify dependencies still awaiting delivery as blockers for dependent work. The provider and game use separate projects and approvals. Never include a sibling checkout as a writable path.

For a new need request the coordinator's local and shared discovery results. Draft one FMR using the harness fields. The producer moves a reviewed packet and separately confirms its digest. Request the exact delivery commit, API, evidence and integration result. After review, reconcile the proposed private registry with current consumer pins. Keep packet state, issue text and approval credentials out of the executable package. No K13 schema change is required.

For a planned match, record the owner, module ID, path, layer and exact capability in a creation request. Specify targets and measurable acceptance criteria. Never invent an implementation commit. Check for divergent snapshots before opening a request, then retain the original snapshot for every transfer. Review the proposed replacement and update mirrors after acceptance. A delivered revision alone cannot advance a consumer pin.

## Hand off a Windows client

Retain K13 at 1.0.0. Reference the approved architecture and delivery order. Use native and web checks separately, plus an explicit paired comparison if needed. Bind windows-client mode in the local native runner. Keep command paths, machine settings and credentials outside the handoff. Protect the oracle, runner, staged inventory and trace independently of implementation units.

Return exact builds, asset and shader versions, measured backend, input paths, visible output observations, first divergence, offline coverage and untested hardware. Record game acceptance separately from the workstation probe and sample lab. Keep provider and framework work subject to their own approvals.
