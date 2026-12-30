# v0.1.0 pilot · One docking bay, two consumers

**Goal** — Determine whether a designer can keep using Unreal's world-building tools and Blender's modeling tools while a browser client and a headless server agree about the resulting scene. Use original synthetic geometry. These are proposed test values, independent of any game's design.

## Build the small case first

1. **Blender** — Script a simple asymmetric dock module with a front face, a contrasting stripe, a known pivot and a box collision proxy. Check scale, UVs, normals and missing textures. Export a reusable GLB with its local metadata. Support a background run that leaves the source unchanged.
2. **Unreal Editor** — Place the module in a small test level. Use a repeated mesh component for four placements, place a spawn and a docking marker, then export the selected bay. Include a separate plain Unreal mesh so the direct Unreal route is exercised. Keep the level editable. Collect the instance transforms, marker data and collision explicitly. Do not rely on GLB to carry gameplay semantics.
3. **Standalone tools** — Validate, package and inspect the export without an editor. Provide a tiny equivalent fixture generator that runs on a clean machine even if neither editor is available. Compare its output with each real adapter when available. Label the origin of every run.
4. **Consumers** — Load the packaged visuals and placements in a local Three.js preview. Use an independent headless C++17 reader for placement, marker and collision data. The reader must run without Three.js, a GPU, Unreal, Blender or the game server.

## Proposed bundle

| Output | Contents |
| --- | --- |
| `scene.json` | Format version, stable IDs, local asset references, placement transforms, marker types and poses, simple collision shapes and their owners. |
| `assets/*.glb` | Reusable visual geometry with supported materials. Keep placement in one place so transforms are applied once. |
| `inventory.json` | Scene revision, adapter and tool versions, recorded source provenance, export settings, and SHA-256 digests of the scene and every referenced asset. Use portable relative paths. |
| `report.json` | Separate diagnostics with measured counts, warnings, errors, stage results and timing. Keep variable timings outside reproducible scene data. |

Document units, axes, rotation representation, pivot, hierarchy, transform order, precision and version compatibility. Convert units and handedness exactly once at each source boundary. Keep attachment IDs stable across reordering and renaming. Never treat array position or a local file path as persistent identity.

## Independent expectations

Use metres, right-handed coordinates and +Y up in the bundle. The test bay faces −Z. These reference values are in the exported coordinate system. Construct the corresponding authoring inputs independently. Do not derive expected positions by calling the exporter's conversion function.

| Probe | Expected result |
| --- | --- |
| Repeated module | Four distinct placement IDs reference one module asset. Centres are (−3, 0, −2), (3, 0, −2), (−3, 0, −8) and (3, 0, −8). Turn the last module 90° about +Y so its −Z face points toward −X. |
| Landmarks | `spawn_a` starts at (1, 2, 3). `dock_a` is at (0, 1, −6). Client and headless reader agree with both reference positions within 1 mm. |
| Collision | Use a centred 2 × 2 × 2 m box on each module. A segment from (−3, 0, 1) to (−3, 0, −4) hits the first box at z = −1. The same segment at x = 0 misses. Keep the extra visual mesh outside both paths. |
| Single edit | Move only `spawn_a` one metre along exported +X. Both consumers report (2, 2, 3). IDs, geometry, other poses and collision stay unchanged. Reject the previous inventory paired with the revised scene. |
| Repeat export | Re-export unchanged inputs with the same tool versions and settings. Check stable ordering, identity, transforms and content. Report any nondeterministic bytes separately. |

Measure the rendered result as well as scene data. Use a fixed test camera that can see the stripe and both spawn positions. Draw a temporary marker at the loaded spawn. Read its pixel position before and after the one-metre edit and compare it with the independent projection of the two reference points. The stripe should stay put. A mirrored module or a stale first frame must fail even if the JSON is correct. Keep the marker out of shipped geometry.

## Failures worth keeping

- Drop one instance, swap axes, apply a 100× scale or omit a required marker. Each case must identify the affected count, transform or ID.
- Reject a duplicate ID, an invalid or non-finite transform, a missing asset, a modified file and a reference outside the bundle. Reject unexpected format versions. Leave the last valid export intact.
- Include a material or generated object that needs an unavailable feature. Identify it and explain the required bake or replacement. An omitted required component blocks the export. A documented optional fallback must be visible in the report.
- Validate source eligibility before public distribution. Use synthetic examples of permitted, restricted and unknown provenance. Never publish licensed test inputs to demonstrate this rule.

## Record results

Report the Blender run, Unreal run, cross-editor transfer, offline tools, browser and headless reader separately. Include actual versions, commands, measured results and the first discrepancy. Distinguish a measured failure from a missing dependency. A fixture-only run can validate the file contract while the editor tests remain open. Supply exact Windows reproduction steps for any untested path.

The pilot ends with a recommendation based on scene fidelity, missed components and iteration time. Keep the [next stage](ROADMAP.md) open until the real editor paths have evidence.
