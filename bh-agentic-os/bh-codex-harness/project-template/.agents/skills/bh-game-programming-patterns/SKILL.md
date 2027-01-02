---
name: bh-game-programming-patterns
description: Choose or review a gameplay pattern for an approved change to state ownership, entity creation, policies, modifiers, timing, replay, presentation or performance. Apply SOLID to portable C++ where relevant.
---

# Choose a gameplay pattern

Follow AGENTS.md and the assigned role. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md. Investigate only unless the producer approved a writable unit. Reviewers stay read-only. Leave design decisions, acceptance checks and tool bindings with the producer. A missing decision that affects behavior goes back to ChatGPT.

1. Trace one input through the existing caller, state change and observable result. Identify the writer of each changed value, its lifetime and reset point, and the sources of time and randomness. Respect the approved placement. Keep an independent world per match.
2. Start from the simplest existing design. Use the table only for a decision the change actually needs. For a new abstraction, name the specific failure or measured cost the simpler approach leaves unresolved.
3. Identify the smallest test that could distinguish correct from incorrect behavior. Writers reproduce the baseline and change only owned paths. Reviewers inspect the actual assertion and measured cases.

| Situation | Choice | What to check |
| --- | --- | --- |
| One collaborator needs a result now | Direct typed call | The caller handles denial or failure. |
| Instances share a definition | Type Object for validated tuning, Factory for construction. Consider Flyweight for shared immutable data. | An invalid ID publishes nothing. Mutating one instance leaves its peers and definition intact. |
| The same operation has different algorithms | Strategy. Start with a function. A parameter change alone belongs in data. | Find an input where results should differ. Test the guarantees every policy shares. |
| Effects can stack or expire independently | Decorator for behavior that wraps an existing operation. Simple numeric modifiers can use ordered data. | Check effect order, expiry, removal and restoration of the base result. |
| Input needs ordering, replay or retry | Command with stable identity and tick or sequence | Distinguish intent, consumption and acceptance. A retry cannot apply a second effect. |
| Several listeners need a committed result | Observer. Publish after the change. Queue only for an ordering or lifetime constraint. | Removing the HUD leaves rules unchanged. Restart cannot multiply callbacks. |
| History determines which actions are legal | State. Keep a single deadline for simple readiness. | Illegal transitions leave the state intact. Test interruption and reset. |
| A host displays gameplay results | Adapter at the host boundary. A Model View Presenter (MVP) design can map committed snapshots to the HUD and forward input as intent. | Compare headless, hidden and late-attached views. All must preserve simulation outcomes. |
| A reader needs a complete tick while simulation writes the next | Start with a copied snapshot. Consider Double Buffer if copying exceeds the budget. | Stall the reader for two ticks. Verify the writer cannot overwrite a snapshot still in use. |
| Optional behavior has its own lifecycle | Compose a component. Inject a narrow interface for platform services. | A second instance stays isolated. Check teardown and dependencies. |
| Iteration, allocation or queries exceed budget | Profile the hot path before changing layout, pooling objects or indexing space. | Compare equivalent workloads and verify behavior on both sides. |

## Load only the relevant reference

- **C++** — Apply [SOLID questions and engineering checks](references/CPP.md) to the affected code. For a supported source and an approved run, see the [C++ diagnostic](../../../Docs/Harness/CPP.md).
- **Simulation, browser or performance** — Pick the matching [gameplay checks](references/GAMEPLAY.md). For exact integer replay use the [gameplay adapter](../../../Docs/Harness/GAMEPLAY.md) when approved.
- **Nakama** — Follow the approved integration profile and bh-nakama-verify. Never select a new topology here.

Use the existing return schema. For a material decision, the worker's `summary` can say “One weapon owns readiness. A deadline handles the cooldown. The reset trials distinguish an early or late shot.” Include actual results and limitations. A reviewer uses the quality conclusion in `evidence` and reports concrete gaps in `findings`. No separate decision file is required.

For Windows hosts use bh-windows-client. Keep SDL and D3D12 lifetime and recovery with the host. Hand off a filtered view to each renderer. Use bh-client-parity to compare shared behavior independently.
