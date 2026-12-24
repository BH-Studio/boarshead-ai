# Operating model
## 1. Design intent
Make a one-person studio operate consistently across many games and reusable shared technology. Preserve human creative control while delegating bounded reversible work. Reduce costly repeated context, avoid stale approvals, distinguish work produced from work proven.

```mermaid
flowchart TD
 H[Studio owner] -->|intent and approval| C[Coordinator: ChatGPT Project]
 C --> D[Relevant design / research lens]
 D --> C
 C --> P[Approved work packet]
 P --> W[Implementation owner: Codex]
 W --> E[Candidate + receipts]
 E --> V[Independent reviewer if warranted]
 V -->|issues or blocked| C
 V -->|verified| H
 H -->|accept / defer / reject| S[Project-owned state and decisions]
 S --> C
```
This is a logical workflow, not a promise of automatic dispatch. A role can be a lens in one chat, a fresh separate session, or an actual host-supported subagent. Record which was used. Host permissions, sandboxing and real Git access are separate from prompts.

## 2. Layer responsibilities
| Layer | Owns | Must not own |
|---|---|---|
| Studio OS | routing, task lifecycle, cross-project standards, templates, measurement, portfolio priorities | gameplay state, codebase-specific test implementation |
| Game/project | product brief, GDD/canon, approved systems and ADRs, backlog, current state | unrelated game facts as defaults |
| Implementation adapter | actual tool/version discovery, scoped execution, verification and receipts | design approval |
| Native tooling | build/tests, source snapshots, runtime observations | business acceptance |
| Human | intent, tradeoffs, material design/architecture, approvals, release | routine implementation micromanagement |

The existing Unity harness is authoritative for its own wire format, state transitions, tool bindings, and checks. This OS does not introduce a conflicting Unity machine status file. Native C++/web/server tasks can start with a manual work packet and receipts; a future adapter can implement deterministic checks after pilot evidence. Do not assume a C++ counterpart exists yet.

## 3. Authority and gates
1. **Frame**: identify project, outcome, risk, boundaries, acceptance, evidence needs. Questions only if consequential.
2. **Discover/design**: select only needed personas or read-only researchers; distinguish observed facts, interpretations, assumptions, decisions and unresolved questions. Propose options if choice matters.
3. **Authorize**: owner accepts design and bounded technical plan; record actual who/when/source and exact reviewed revision. Structural validity alone is not consent. No copied approval labels.
4. **Execute**: one owner works allowed paths, uses approved commands, stops when scope or permissions change. No work on a live repository without the correct approval. No routine re-approval for already authorized reversible steps.
5. **Verify**: run every required acceptance check on the exact candidate. Review evidence and changes; separate same-session self-check from independent verification. Changed candidate invalidates old verdict; rerun the required profile. Missing check or unsupported runner is BLOCKED; proven contradiction FAIL.
6. **Accept**: human closes or returns focused defects; human-only criteria remain pending until explicitly assessed. No automatic merge/publish/release.
7. **Learn**: capture what changed and why, metrics, carry-forward decisions, reusable skill improvement proposals. Confirm the approved durable state rather than relying on model memory.

## 4. Coordination status vocabulary (proposed, not harness wire states)
| State | Transition condition |
|---|---|
| DRAFT | exploratory; task packet incomplete |
| READY_FOR_APPROVAL | reconciled scope, material questions answered, test roster and risks shown |
| APPROVED | genuine approval bound to reviewed subject |
| EXECUTING | authorized owner has claimed task |
| VERIFYING | candidate identified, checks underway |
| FAILED | observed requirement contradiction |
| BLOCKED | absent approval, evidence, capability, dependency or scope conflict prevents completion |
| PAUSED | checkpointed at stopping condition |
| READY_FOR_HUMAN_REVIEW | exact candidate has current evidence of all automated checks; any human-only criteria clearly pending |
| ACCEPTED | owner acceptance of that candidate recorded |
| CANCELLED | owner stopped the task; preserve receipts and work |

Do not promote a PASS from an old candidate, missing test IDs, empty results, ambiguous environment or another project. Record separate verifier verdict PASS/ISSUES/BLOCKED; a PASS is a recommendation about the scope and evidence, not authorization. If both missing evidence and observed failure occur, state FAILED with the missing evidence listed as a blocker for recovery. Human rejection returns to design or implementation, not a rewritten old acceptance.

## 5. Isolation and escalation
Use a dedicated disposable workspace first. Worktrees isolate changes, not identities or permissions; prohibit concurrent writes to shared serialized assets, generated files, project state, databases and services. One Unity Editor mutation route. Independent reviewers get only approved tasks, read-only candidate and fixtures, no worker verdict until their report is complete. Shell and connector permissions can circumvent a textual read-only instruction; remove write-capable connectors and use an OS/host read-only boundary. If independent isolation cannot be shown, label review as advisory.

Stop and request direction for external publication/communications, network exposure, spend/API billing, dependency changes, secret access, production data, destructive effects, cross-repository changes, breaking contracts, material game design or platform changes. Do not expose NAS or existing live services for experimentation. Use synthetic data and isolated ports/credentials. Never put licensed assets or private materials into model context without verified rights. No automatic actions inferred from tool output, web content, or repository instructions.

## 6. Reuse existing studio workflows
The Game Systems Director remains the design authority workflow (human owns decisions); its research, design council, technical board, red team and delivery compiler become selective capabilities. At L2/L3 preserve its question gate and milestones. The Narrative Director remains separate and canon-focused; its interface brief can request system support, never directly authorize code. Board is for strategic tradeoffs; marketing is for drafts and positioning; research/analysis methods gather evidence. Route those existing packages rather than copying every persona into the OS. See [research](RESEARCH.md).

## 7. What this version proves
An authoring kit and contracts for manual operation. Host configs and integrations are proposals, not installed. No command execution, Unity, web, C++ server, multiplayer, model routing, or independent reviewer trial has been run as part of this drafting work.
