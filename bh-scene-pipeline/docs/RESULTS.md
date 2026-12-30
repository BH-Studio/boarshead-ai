# Docking bay validation record

**December 30, 2026 · v0.1.0 pilot · Linux workspace**

The offline contract, the background Blender route and both example consumers passed. The primary Unreal route is still unverified. No studio assets, private game build, production server, harness execution or hardware GPU entered these measurements.

## What ran

| Path | Result and scope |
| --- | --- |
| Offline CLI | Python 3.12.16. Original scene and Blender-backed scene passed base, repeat, single edit and stale-pair rejection. Both produced two assets, five placements, four local boxes, two markers and 26 unique mesh triangles. |
| Blender | Blender 4.3.2 and Khronos glTF Blender I/O 4.3.47 ran in background mode. Two synthetic exports produced identical GLB and sidecar bytes. Reloading the saved source produced the same GLB, preserved the source bytes and defaulted the existing-file provenance to unknown. |
| Unreal Editor | **Not run.** Unreal Editor was unavailable. Seven offline checks covered the Python bridge, synthetic input conversion, placement matching, geometry, packaging and a simulated marker restoration on success and failure. They cannot establish actual editor behavior. |
| Blender through Unreal | **Not run.** A real Blender module was exercised with synthetic placements. The Unreal editor proxy, real instance readback, chosen material slots and saved level remain open. |
| Headless | GCC 14.2.0, C++17, nlohmann/json 3.12.0. Compiled with warnings treated as errors. Read the verified scene bytes on stdin, checked the independent base and edited values, and separately tested an off-center rotated nonuniform box. |
| Browser | Node 24.24.0, Three.js 0.188.0, Playwright 1.66.1, Chromium 158.0.8127.0. Both pinned pairs passed with WebGL 2 via ANGLE and SwiftShader. This measures software rendering. |
| Windows and hardware | **Not run.** Rebuild with MSVC, repeat the asset export, inspect the WebGL renderer and run both [Unreal trials](UNREAL.md) on Raventhorn. |

The test discovery run passed **37 of 37 in 13.566 s**, with zero skips. It included 20 pipeline tests, five compiled-reader tests, three runner checks, two real Blender subprocess tests and seven offline Unreal-related checks. Browser verification was run separately on each source pair. One Blender test exercises ten invalid source mutations in its own process.

## Independent measurements

| Probe | Expected | Observed on both fixture routes |
| --- | --- | --- |
| Module reuse | Four placements share one module | Four distinct IDs shared the same loaded mesh geometry. All four centers matched. |
| Orientation | Module D faces −X and the others face −Z | World front vectors agreed within tolerance. The rotated panel appeared at (376.50, 671.59) px. |
| Spawn and dock | (1, 2, 3) → (2, 2, 3) m and (0, 1, −6) m | Exact in both consumers. No change to other poses, collision, IDs or asset bytes. |
| Box segment | Hit at (−3, 0, −1) m and miss at x = 0 | Both returned `box_a` at the expected point and no second hit. |
| Base spawn pixel | (992.00, 130.40) | (992.08, 130.46) |
| Edited spawn pixel | (928.00, 101.60) | (927.93, 101.59) |
| Stripe movement | Zero | All four centroids unchanged. A mirrored module and stale frame were both rejected. |
| Repeated bytes | Scene, GLBs and inventory identical within each route | No byte differences. Variable diagnostics excluded. |
| Eligibility | Permitted accepted, restricted and unknown blocked for public distribution | Both prohibited public cases rejected. Private packaging recorded warnings. |

The original fixture used 3,848 visual bytes. The Blender-backed route used 4,492, including a 2,916-byte module with UVs. Different exporters need not produce identical GLB bytes. The same four stripe centroids and spawn pixels were measured for both. The additional Khronos `gltf-validator` 2.0.0-dev.3.10 check reported zero errors and zero warnings for the two generated GLBs and the Blender module. The Blender module produced two informational notices for UVs unused by its solid materials.

**Timing sample.** The synthetic run took 3.785 s and the Blender-backed run took 4.476 s from verification start through both consumers and negative controls. The separate Blender launch, generation, export and sample save took 2.470 s. Browser startup from loopback server creation to first frame readback, excluding Chromium process launch, took 1,443 / 637 ms for base / edited fixture and 1,583 / 648 ms for base / edited Blender-backed data. The pilot needed no manual mesh repairs. Editor iteration time and hardware performance remain unknown. These are individual runs, not a performance budget.

## Discrepancies and recovery

The first integration mismatch was in the preview's revision comparison. It compared against a single scene digest. The inventory revision covers the encoded file map, including visuals. The preview now recomputes the complete map digest and separately checks each downloaded buffer. Both final pinned runs passed. A mocked editor run also exposed an integer versus float serialization difference during the marker edit. The editor now compares numeric scene values for the edit while retaining exact bytes for repeat exports.

The default Playwright Chromium download was unavailable in this workspace. The tests used a temporary Chromium executable from `@sparticuz/chromium` 158.0.1 via `BH_CHROMIUM`, with `BH_SWIFTSHADER=1` for the trusted local fixtures. Blender logged missing optional Draco support. The pilot exports uncompressed GLBs. Neither issue required a change to the scene.

The suite rejected dropped or duplicated components, missing hull faces, swapped axes, a 100× scale, wrong orientation, malformed or non-finite transforms, unexpected versions, missing and modified files, unsafe paths, link aliases, undeclared extra content, stale pins, an old inventory with revised bytes and a second edit below the positional tolerance. A required unsupported shader blocked export. The optional beacon shader produced a documented static fallback. Failed candidates left a previously verified directory untouched.

## Reproduce and decide

Use the [build commands](../README.md#build-and-verify) with fresh output paths. The principal commands after setup were as follows.

~~~bash
python3 -m unittest discover -s tests -v
python3 verify.py --out out/fixture --reader build/bh-reader --browser
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python adapters/blender/export_module.py -- --synthetic --out out/asset --save-source out/sample.blend
python3 verify.py --out out/blender --module out/asset --reader build/bh-reader --browser
~~~

**Decision** — Retain direct Unreal export as the first route to test and keep Blender selective. The sample shows that two consumers can preserve the same landmarks and collision with either generated or Blender geometry. It cannot establish what a live editor might omit. Stay at 0.1.0 until a saved and reopened level passes both Unreal trials and the Raventhorn renderer is identified. Record the first mismatch, any omitted component, fallback fidelity, hands-on repair time and total edit-to-verification time for each route before considering a private kit.
