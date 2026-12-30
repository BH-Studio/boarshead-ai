---
name: bh-game-programming-patterns
description: Choose or review the smallest gameplay pattern for an approved change to state ownership, timing, replay, input, event delivery, reuse or performance. Also use the C++ reference for portable game code.
---

# Choose a gameplay pattern

Follow AGENTS.md and the assigned role. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md. Investigate only unless the producer approved a writable unit. Reviewers stay read-only. Leave design decisions, acceptance checks and tool bindings with the producer. A missing decision that affects behavior goes back to ChatGPT.

1. Trace one input through the existing caller, state change and observable result. Identify the writer of each changed value, its lifetime and reset point, and the sources of time and randomness. Respect the approved placement. Keep an independent world per match.
2. Start from the simplest existing design. Use the table only for a decision the change actually needs. For a new abstraction, name the specific failure or measured cost the simpler approach leaves unresolved.
3. Identify the smallest test that could distinguish correct from incorrect behavior. Writers reproduce the baseline and change only owned paths. Reviewers inspect the actual assertion and measured cases.

| Situation | Choice | What to check |
| --- | --- | --- |
| One collaborator needs a result now | Direct typed call | The caller handles denial or failure. |
| Input needs ordering, replay or retry | Command with stable identity and tick or sequence | Distinguish intent, consumption and acceptance. A retry cannot apply a second effect. |
| Several listeners need a committed result | Event after the change. Queue only for an ordering or lifetime constraint. | Removing the HUD leaves rules unchanged. Restart cannot multiply callbacks. |
| A timer becomes several exclusive modes with cancellation | Replace the deadline with explicit state transitions where needed. | Illegal transitions leave the state intact. Test interruption and reset. |
| Optional behavior has its own lifecycle | Compose a component. Inject a narrow interface for platform services. | A second instance stays isolated. Check teardown and dependencies. |
| Iteration, allocation or queries exceed budget | Profile the hot path before changing layout, pooling objects or indexing space. | Compare equivalent workloads and verify behavior on both sides. |

## Load only the relevant reference

- **C++** — Apply [engineering checks](references/CPP.md) to the affected code. For a supported source and an approved run, see the [C++ diagnostic](../../../Docs/Harness/CPP.md).
- **Simulation, browser or performance** — Pick the matching [gameplay checks](references/GAMEPLAY.md). For exact integer replay use the [gameplay adapter](../../../Docs/Harness/GAMEPLAY.md) when approved.
- **Nakama** — Follow the approved integration profile and bh-nakama-verify. Never select a new topology here.

Use the existing return schema. For a material decision, the worker's `summary` can say “One weapon owns readiness. A deadline handles the cooldown. The reset trials distinguish an early or late shot.” Include actual results and limitations. A reviewer uses the quality conclusion in `evidence` and reports concrete gaps in `findings`. No separate decision file is required.
