# Compiling a milestone and reviewing the return

Use the additional K13 JSON Schema for the exact field types, allowed keys and enumerations. The canonical unit is a self-contained package.json for one game, milestone ID and positive revision. Use stable alphabetic-leading ASCII identifiers up to 64 characters, followed only by letters, numbers, underscores and hyphens. Every property is required. Use empty lists only where allowed. Send JSON without comments or executable shell text.

## Inputs and authorship

Obtain the current game repository snapshot, .bh/project.json and .bh/modules.json, producer-approved decisions, actual runner names and intended evidence format. No runner availability claim based on a template. Capture the real approval. Where information is missing provide a draft in prose, list gaps and withhold execution. If producer-authorized, use a publisher capable of writing GitHub. Otherwise supply a single file for the repository importer. A standard read-only connection cannot publish.

1. Identity includes version 1.0.0, project, synthetic false for a real game, id, revision, objective, non_goals, decisions, invariants, blockers, risks, scale, persistence, protected paths, supported targets, profile and review. Resolve execution blockers before planning. Treat target lists as obligations. For each target specify named checks or a clearly bounded unverified follow-up. Choose fast, feature, milestone or release with cumulative dependencies. A required independent review cannot be downgraded.
2. Under knowledge include at least one page for each of Project, Design, Architecture and Decisions. Use stable name identifiers, Markdown text and full context. Project includes pillars, roadmap, current status and constraints. Design includes player intent, behavior, edge cases and research provenance. Architecture includes public contracts, state, compatibility, performance and platform seams. Decisions include ADR references, rejected alternatives, tradeoffs, changes and approval. Split additional pages only when useful. Do not include credentials, private paths or unrelated chat. The importer writes area/ID/rN/name.md under Docs/BH. The canonical package is Docs/BH/Milestones/ID/rN/package.json.
3. List placements including existing dependencies used directly. Each includes the complete module, purpose, action, portability, title policy, reason and consumer_check. Match foundation to framework, capability to module, rules to game, authority to server, provider to online and host to adapter. Module IDs, capabilities and writable roots must be unambiguous. Reuse or configure existing records unchanged. Put configuration data in its own writable owner. Extend only with a version increase. Create only for missing capabilities. Promote by explicit review, higher version, two materially different consumers and a named regression check. Keep verified_targets empty on creation. A title reskin alone is insufficient.
4. Each criterion has an ID, requirement, expected outcome and kind automated or human. Human criteria need actual observation before acceptance. Define checks for every automated criterion. A check names a pinned runner, ordered prerequisite checks, cumulative profile, evidence kind, exact expected tokens or JUnit names and minimum distinct count. Evidence must discriminate incorrect behavior. A printed assertion without measured behavior is inadequate. Do not supply runner commands in a package.
5. Units are ordered verifiable changes. Reference earlier dependencies, approved module IDs, nonoverlapping or deliberately serialized writable paths, and test IDs. No inferred globs. Every check is assigned. Protect tools, decisions, credentials, third-party content and unrelated work. Include exact design_approval with by, source and at as a zoned ISO timestamp. Design approval never grants execution permission.
6. Keep the incoming file outside the game checkout. From the installed game root, the producer runs `python -B Tools/BH/bh.py validate FILE`, checks the blocker list and then runs `python -B Tools/BH/bh.py import FILE`. Compare the printed package digests. The publisher reviews the generated diff, commits and publishes the handoff. Verify repository, branch, commit, package path, project ID and revision. Transfer this locator into the next chat. Retire a bad revision by supersession, keeping history.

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

Keep scope and test obligations fixed. Combine edits with one owner and a single testable outcome. Split changes with distinct authority, dependency or rollback needs. Give the producer a separate estimate of automatic sessions equal to the number of units plus optional review and any retry reserve. Avoid guessing token counts or a remaining account balance. Reuse measured history from comparable work if available.

Suggest Economy for a small isolated change, Standard for ordinary work, Enhanced for trust boundaries or shared infrastructure and Release for a release verification profile. The local planner may raise the minimum. Flag risks even when filenames are generic. Enhanced and Release require independently attested review. Keep model choice, limits, effort and mode outside the JSON. An implementation budget cannot alter evidence requirements.

## Receiving the engineering return

Read Docs/BH/State/ID/rN/PLAN/latest.json at the confirmed game commit. Match project, synthetic status, base, package identity, plan, phase and candidate. Read only the referenced Implementation and Verification records, diff from base and relevant source. Request any missing evidence. A model without byte-level tooling must state that it compared IDs and content only. Never claim to have recomputed hashes without a verifier.

- Explain what changed and where. Compare declared and actual paths, boundaries, dependencies, consumers and compatibility. Check conformance to decisions and design invariants.
- For every criterion give expected, observed, status, evidence and remaining doubt. Check for empty runs, skipped tests, repeated failures, unmeasured platforms, stale receipts, review independence and human playtest requirements. Evidence of execution is distinct from evidence of enjoyable play.
- Summarize design proposals with impact and alternatives. Resolve them here. A proposal cannot revise its own requirements. Keep prior approvals intact and require a fresh package for changed scope.
- Recommend accept, focused fix, redesign or defer. Include precise candidate, issuer, evidence references and unresolved human criteria in the decision request. On acceptance, supply the producer's human observation mapping and reference. The producer records acceptance in the game checkout, exports the updated return and reviews any catalog changes. Do not infer integration, publication or release.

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
