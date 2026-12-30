# BH Scene Pipeline

**Project brief · December 30, 2026 · First implementation planned for v0.1.0**

Build a scene once, edit it in its original tools and use the exported result in an engine-free game. The first test is a docking bay. Moving a spawn marker in Unreal should move it by the same distance in the browser and the headless simulation, without an artist rebuilding the bay.

Start with the [implementation prompt](START-NEW-CHAT.md), [pilot and acceptance checks](PILOT.md) and [roadmap](ROADMAP.md). This folder currently contains the project brief and handoff. No exporter has been released.

## Who owns each part

| Owner | Responsibility |
| --- | --- |
| Unreal Editor | Assemble the world with existing kits, construction tools, repeated structures and procedural placements. Preserve the editable level and generators. |
| Blender | Create or repair individual models, UVs, pivots, normals, collision proxies and textures. Export a model directly when a level is unnecessary. |
| BH Scene Pipeline | Provide two editor adapters, shared validation, a versioned scene format, packaging and diagnostics. The Unreal adapter is the **BH Scene Exporter**. |
| Game | Choose content, gameplay rules, budgets and approved build. Three.js renders the scene. The portable C++ simulation and authoritative server consume the data they need without graphics. |
| [BH Codex Harness](../bh-agentic-os/bh-codex-harness/) | Verify the pinned game build and its observable behavior when requested. The game owns the check that connects the two projects. |

## Design decisions

- Use a direct Unreal export for supported scenes. Pass an asset through Blender only when the edit adds value. Keep a stable link between asset revisions and their placements.
- Allow a Blender-only asset export. A developer validating an existing bundle should need neither editor. A normal build should require no MCP connection, model call, always-on service or game server.
- Keep the authored source, generated bundle and verification results separate. Fix the source or exporter, then regenerate. Hand edits to generated scene files make the next export unreliable.
- Keep engine and editor dependencies in their adapters. Give the command line and file formats their own versions. A change to an editor plugin should not force every game to upgrade the harness.
- Keep this public project game-neutral. Commit original synthetic fixtures, tests and documentation. Keep studio source projects, purchased packs, exports of licensed assets, local paths, private reports and game-specific code in their approved private locations.

## What connects to the harness

The pipeline builds an inventory of the files it produced. A consuming game pins the approved inventory and checks the actual files it loads. A game-owned runner can then measure a browser landmark or a server collision and publish its result using the existing [evidence protocol](../bh-agentic-os/bh-codex-harness/project-template/Docs/Harness/EVIDENCE.md). Keep large assets outside the evidence folder. A successful export alone cannot establish that the game interpreted the scene correctly.
