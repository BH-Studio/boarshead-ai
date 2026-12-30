# Portable scene format 1

The CLI and adapter code in this pilot are version 0.1.0. The on-disk types have independent exact version strings. The [executable scene schema](../bhscene/schema.py), [single-mesh reader](../bhscene/glb.py) and [pilot probes](../bhscene/pilot.py) define the supported subset. Reject an unknown format. This first packager and preview also check the inventory producer version exactly. Retain the previous tools and bundle when changing versions. There is no implicit migration.

## From authoring to runtime

| Stage | Contents |
| --- | --- |
| Individual Blender asset | `module.glb` and `module.json` in a new directory. The `bh.asset/1` sidecar binds the local box, ID, source, provenance and Blender version to the GLB SHA-256. |
| Fixture or Unreal capture | A separate directory with `source.json` and `assets/<id>.glb`. The source object contains the portable scene under `scene` plus the six source metadata fields described below. |
| Packaged revision | `scene.json`, the referenced GLBs under `assets/`, `inventory.json` and `report.json`. No other files. Package into a fresh directory outside the source tree. |
| Verification | Separate private run directory containing `results.json` and the working inputs and bundles for the requested checks. The Unreal smoke command records `editor.json` beside its three source directories. Neither a runtime file nor an approval record, this report records timings and whether the marker was restored. |

To print a full example, run `python -m bhscene fixture out/source-example`, then `python -m bhscene pack out/source-example out/example --pilot base --public` and `python -m bhscene inspect out/example`.

## Scene, placements and collision

`scene.json` has exactly `format` (`bh.scene/1`), `id` and four arrays. Each row includes an `id` string. All scene IDs, including the top-level ID, are unique across the document. Use 1–63 lowercase ASCII letters, digits or underscores, beginning with a letter. Windows device names are reserved. Keep IDs immutable across display renames and source reordering. Changing a model revision preserves its asset ID and placement references. Allocate a new ID for a new logical object.

| Array | Additional fields | Meaning |
| --- | --- | --- |
| `assets` | `path` | Exactly `assets/<id>.glb`, with a forward slash. One GLB per asset. Every asset has at least one placement. |
| `placements` | `asset`, `position`, `rotation`, `scale` | References an asset ID. Flattened world pose and positive local-axis scale. |
| `markers` | `type`, `position`, `rotation` | World-space `spawn` or `dock` pose. Preview dots do not appear in the GLB. |
| `collisions` | `owner`, `type`, `center`, `size` | Owner placement ID. A local axis-aligned `box` with full positive side lengths. Apply the owner's transform once. |

For example, the fourth module has this placement.

~~~json
{
  "id": "module_d",
  "asset": "module",
  "position": [3, 0, -8],
  "rotation": [0, 0.70710678, 0, 0.70710678],
  "scale": [1, 1, 1]
}
~~~

The reserved scene ID `bay` requires the pilot IDs even when a user is testing a different layout. The `--pilot` checks add exact counts, types, relationships, transforms, geometry and the chosen marker expectation. Both variants require five placements including a separate beacon, two markers and four boxes. The named probe cases are in [PILOT.md](../PILOT.md).

## Coordinate contract

Use right-handed metres with +Y up. The marked front of this particular module points toward local −Z. The yellow panel center is (0.5, 0, −1.01) m. Do not add a compensating yaw based on a modeling tool's notion of forward. Both consumers read the stored positions directly.

| Boundary | Position | Rotation or conversion |
| --- | --- | --- |
| Unreal Editor | (Y, Z, −X) / 100 from world centimetres | Convert XYZW to (−y, −z, x, w). Reorder scale to (Y, Z, X). Check triangle winding against the converted source face normal. |
| Blender | (X, Z, −Y) from metric coordinates | The glTF exporter converts visuals once with Y-up. Convert the separate proxy center explicitly and reorder dimensions to (X, Z, Y). |
| Local GLB to world | Transform a point by `T * R * S` with column vectors | Scale first, then rotate about the model origin, then translate. No parent transform is left in the runtime data. |
| Headless collision | Transform segment endpoints by the inverse owner pose and subtract the box center | Clip against half the stored size and keep the earliest hit in the finite segment. |

Positions, centers, scales and sizes have three numbers in XYZ order. Quaternions are unit XYZW within 0.00001. The identity is [0, 0, 0, 1]. The last module turns +90° around +Y and faces −X. Use finite JSON numbers with absolute magnitude at most 1,000,000. Scales and lengths are at least 0.000001. The Unreal bridge rounds to eight decimal places. Mesh attributes use 32-bit floats. Pilot positions use a Euclidean 1 mm tolerance. Triangle matching compares coordinates quantized to 10 micrometres. The repeat and single-edit checks are stricter than a tolerance comparison.

## Supported mesh data

A [glTF 2.0 GLB](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) contains one scene, one untransformed node, one static mesh and a single internal binary buffer. Each triangle primitive has float32 positions and unit normals, an optional float32 UV set, optional unsigned indices and an opaque solid base color. No external resources, extensions, texture sampling, skins, animation, morph targets or instanced node transforms. Bake or replace unsupported authoring features before capture. The pilot validator checks its specific mesh profile, not every glTF conformance rule.

The pilot checks the actual hull and panel vertex sets and their winding, allowing either diagonal on a quad. It checks both the panel's bounds and its yellow color. It then measures rendered pixels separately. The four module placements share the same model. The beacon has its own mesh and no collider.

## Metadata, inventory and pinning

The source metadata follows the source into `bh.inventory/1`.

- `adapter` identifies `fixture`, `fixture_blender` or `unreal`. The mixed route uses real Blender visual and collision data with synthetic placements.
- `toolVersion` records the authoring interpreter or editor version. `source` is a portable logical source ID.
- `settings` contains named string settings. Blender-linked exports include the Blender version, source category and linked module digest. Unreal settings also name the exporter, geometry source and route.
- `provenance` maps every asset ID to `permitted`, `restricted` or `unknown`. Private packaging warns about the latter two. The public check rejects either one, absent entries and unsupported statuses. An operator must establish permission separately.
- `features` records unsupported features. A required feature blocks the build with its ID and reason. Each optional feature needs an explicit `fallback` and appears in the report. The fixture replaces an animated beacon shader with a static material.

The inventory adds `format`, `pipeline`, `files` and `revision`. The file map uses exact relative paths and lowercase SHA-256 of each file's raw bytes. The revision is SHA-256 of the encoded file map. The **pin** is SHA-256 of the complete inventory file, including provenance and settings. Receive a trusted pin through the consuming project. A digest copied from an unreviewed bundle can only detect accidental inconsistencies.

The writer sorts object keys and ID-bearing arrays and emits compact ASCII-escaped JSON with a single LF using Python's JSON number formatting. Strict readers reject duplicate JSON keys and non-finite numbers. Rebuilds use the same tool versions and settings. The [comparison command](../bhscene/bundle.py) reports which deterministic file changed, checks the inventory itself and compares the edited scene with a copy of the base where only the spawn X value changed. It rejects any additional pose or geometry edit.

`bh.report/1` records the adapter, versions, counts, checks, warnings, errors and timing. Its elapsed time covers preparation up to report generation. Timing is excluded from pins and equality checks. Validation recomputes the facts from disk and checks report identity. The report is informational and outside the inventory's integrity guarantee. Never use an old pass flag to skip validation.

Use a trusted private working directory with a single writer. The packer rejects unexpected content, symbolic links, reparse points and multiply linked regular files at the input boundary. Limits are 4 MiB per JSON document, 32 MiB per GLB, 64 assets and 500,000 expanded vertices per mesh. Each candidate is written to a temporary sibling, reopened, validated and renamed into a new destination. Publication refuses existing destinations. For rollback select the previously approved bundle and pin. Do not edit generated files in place.
