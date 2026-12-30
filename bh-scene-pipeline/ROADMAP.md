# BH Scene Pipeline roadmap

**December 30, 2026 · v0.1.0 pilot implemented · Live Unreal verification open · No production release**

This project owns the scene export work previously considered for harness 1.6.1.1. It can advance independently of [harness 1.6.2 multiplayer](../bh-agentic-os/bh-codex-harness/ROADMAP.md). Later milestones depend on what the first pilot demonstrates.

| Milestone | Deliverable | Evidence to advance |
| --- | --- | --- |
| **0.1.0 · Active pilot** | [Docking bay pilot](PILOT.md) with real Unreal and Blender adapters, a shared scene format, offline validation, a Three.js preview and a headless C++ reader. | Linux checks passed for the fixture, Blender asset and both consumers. Complete both Unreal routes on Raventhorn before advancing. |
| 0.2 · Studio trial, pending pilot | Exercise an authorized private modular kit, a construction Blueprint, a procedural placement tool and a complex material. Compare direct export with selective Blender repair. | Inventory what transferred, required baking, needed a replacement or was lost. Record rights, visual differences and hands-on repair time. No private content enters this repository. |
| 0.3 · Detailed environments | Add the highest-value generators from the trial. Preserve instances, material variants, simple collision and attachment points. Split large scenes into loadable sectors. | Verify placement counts, cross-sector boundaries, marker identities and collision. Measure draw calls, transfer size, memory and frame time on named hardware. |
| 0.4 · Iteration and game verification | Add incremental rebuilds, migration checks and an example of a game-owned verification adapter. | A single edit updates only dependent outputs. A stale inventory, wrong spawn or misaligned collider fails the consuming game's check. Validate without either editor installed. |
| 1.0 · Production qualification | Publish a compatibility matrix, reproducible builds, upgrade and rollback instructions and operator documentation. | Rebuild a representative approved scene from a clean checkout, compare two revisions in real consumers, recover a previous bundle and record known limitations. |

## Evidence and remaining work for 0.1.0

[Measured results](docs/RESULTS.md) cover 37 passing tests and two browser and headless comparisons. The real Blender 4.3.2 module and original synthetic geometry met the same placement, collision and rendered landmark checks. All four stripes stayed fixed after the one-metre spawn edit. Offline Unreal bridge tests passed. No editor or transfer claim follows from those tests.

1. [Rebuild and run on Windows](README.md#raventhorn). Record MSVC, Blender, browser and hardware renderer versions, any skipped checks and the first discrepancy.
2. [Run the direct Unreal trial](docs/UNREAL.md) in a clean 5.6 project. Save, rename a display label, reopen, export the repeated component and plain mesh, and verify the repeat and edit with both consumers. Exercise the missing-instance and unsupported-component cases.
3. Repeat in linked mode with the [Blender module](docs/BLENDER.md). Confirm that geometry and proxy match and that the linked GLB bytes survive export. Keep the two capture reports separate.
4. Compare missing components, orientation, material fallbacks, manual repair time and total iteration time. Resolve every required omission and explain any changed bytes. Decide whether the evidence warrants an authorized private kit trial.

Keep the harness, its installer, K13 and the multiplayer plan independent. [A future game-owned runner](docs/INTEGRATION.md) can consume the approved inventory with the current evidence contract.

## How to decide which tools to support

For each new tool, identify what remains after the level is saved and reopened. Reuse placed meshes and transforms directly. Bake generated geometry into a disposable output when supported. Capture persistent placement data before runtime-only effects. If a feature depends on the Unreal renderer, report the missing behavior and decide whether a Three.js implementation is worth its cost.

Track the time from an authoring change to a verified playable scene. Separate export time, manual repair, browser load and validation. A faster export that loses placements or changes gameplay fails the trial.

Consider interactive MCP access only after a recurring editing task justifies it. Keep automated builds reproducible from files and scripts.
