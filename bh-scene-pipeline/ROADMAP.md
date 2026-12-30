# BH Scene Pipeline roadmap

**December 30, 2026 · Planning complete for the first pilot · No released builds**

This project owns the scene export work previously considered for harness 1.6.1.1. It can advance independently of [harness 1.6.2 multiplayer](../bh-agentic-os/bh-codex-harness/ROADMAP.md). Later milestones depend on what the first pilot demonstrates.

| Milestone | Deliverable | Evidence to advance |
| --- | --- | --- |
| **0.1.0 · Next** | [Docking bay pilot](PILOT.md) with real Unreal and Blender adapters, a shared scene format, offline validation, a Three.js preview and a headless C++ reader. | Run the synthetic scene, catch deliberate errors and reproduce a one-marker edit. Report editor runs independently. Keep untested paths open. |
| 0.2 · Studio trial | Exercise an authorized private modular kit, a construction Blueprint, a procedural placement tool and a complex material. Compare direct export with selective Blender repair. | Inventory what transferred, required baking, needed a replacement or was lost. Record rights, visual differences and hands-on repair time. No private content enters this repository. |
| 0.3 · Detailed environments | Add the highest-value generators from the trial. Preserve instances, material variants, simple collision and attachment points. Split large scenes into loadable sectors. | Verify placement counts, cross-sector boundaries, marker identities and collision. Measure draw calls, transfer size, memory and frame time on named hardware. |
| 0.4 · Iteration and game verification | Add incremental rebuilds, migration checks and an example of a game-owned verification adapter. | A single edit updates only dependent outputs. A stale inventory, wrong spawn or misaligned collider fails the consuming game's check. Validate without either editor installed. |
| 1.0 · Production qualification | Publish a compatibility matrix, reproducible builds, upgrade and rollback instructions and operator documentation. | Rebuild a representative approved scene from a clean checkout, compare two revisions in real consumers, recover a previous bundle and record known limitations. |

## How to decide which tools to support

For each new tool, identify what remains after the level is saved and reopened. Reuse placed meshes and transforms directly. Bake generated geometry into a disposable output when supported. Capture persistent placement data before runtime-only effects. If a feature depends on the Unreal renderer, report the missing behavior and decide whether a Three.js implementation is worth its cost.

Track the time from an authoring change to a verified playable scene. Separate export time, manual repair, browser load and validation. A faster export that loses placements or changes gameplay fails the trial.

Consider interactive MCP access only after a recurring editing task justifies it. Keep automated builds reproducible from files and scripts.
