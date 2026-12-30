# Blender asset export

Use Blender for the individual docking module. The adapter creates a reusable local mesh and a separate collision record. It can run without Unreal, the harness, a network connection or a game. It targets Blender 4.3.2 with the bundled glTF exporter. Use a trusted source file and an empty output path for each run.

## Raventhorn smoke test

Start PowerShell in `bh-scene-pipeline`. The first command assumes Blender's standard 4.3 installation directory. Point `BLENDER_BIN` at the installed executable if it differs. The test runner needs a separate Python 3.10+ interpreter.

```powershell
$env:BLENDER_BIN = Join-Path $env:ProgramFiles "Blender Foundation\Blender 4.3\blender.exe"
if (!(Test-Path -LiteralPath $env:BLENDER_BIN -PathType Leaf)) { throw "Check BLENDER_BIN" }
& $env:BLENDER_BIN --version
python -m unittest discover -s tests -p "test_blender*.py" -v
if ($LASTEXITCODE) { throw "Blender smoke failed" }

$run = Join-Path $env:TEMP ("bh-bay-" + [guid]::NewGuid().ToString("N"))
$sample = Join-Path $run "sample.blend"
$asset = Join-Path $run "asset"
$again = Join-Path $run "reloaded"
$flags = @("-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
           "--python", "adapters/blender/export_module.py", "--")
& $env:BLENDER_BIN @flags --synthetic --out $asset --save-source $sample
if ($LASTEXITCODE) { throw "Sample export failed" }

$before = (Get-FileHash $sample).Hash
& $env:BLENDER_BIN @flags --source $sample --out $again
if ($LASTEXITCODE) { throw "Source reload failed" }
if ($before -ne (Get-FileHash $sample).Hash) { throw "Source changed" }
if ((Get-FileHash "$asset/module.glb").Hash -ne (Get-FileHash "$again/module.glb").Hash) {
    throw "GLB differs after reload"
}
Get-Content "$asset/module.json"
Write-Output $asset
```

Expect both tests to pass with no skips. Keep the printed asset directory for the [Unreal trial](UNREAL.md). The optional `--save-source` switch writes an editable sample only in synthetic mode. A regular `--source` run opens the file with embedded scripts disabled, uses a disposable Blender process and never saves the open file. The adapter refuses an existing output or sample path. A successful run prints `BH_ASSET`, the measured Blender version and the GLB digest.

To exercise the asset immediately using synthetic placements, continue in the same shell.

```powershell
python -m bhscene fixture "$run/source" --module $asset
if ($LASTEXITCODE) { throw "Asset import failed" }
python -m bhscene pack "$run/source" "$run/bundle" --pilot base --public
if ($LASTEXITCODE) { throw "Bundle failed" }
python -m bhscene validate "$run/bundle" --pilot base
if ($LASTEXITCODE) { throw "Validation failed" }
```

This route verifies the generated Blender asset with the fixture's placements. A successful run leaves Unreal authoring and transfer untested.

## Preparing a source

Open a copy of the sample to edit it. Use two mesh objects in the active scene with string custom property `bh_role`. Object display names may change. Use metric units at scale 1, unparented objects at the origin, identity rotation and scale, and Object mode. Bake modifiers in an asset copy first. A different coordinate system or unsupported geometry needs a separate adapter profile.

| Role | Pilot constraints |
| --- | --- |
| `module` | One visible convex 2 m hull and separate yellow decal in the same mesh. The front is Blender +Y. Center the 0.35 × 1.6 m decal at (0.5, 1.01, 0) with outward winding. Use one UV map and solid Principled colors. |
| `box` | A centered, axis-aligned 2 m cube with eight vertices and six quad faces. Its measured local bounds supply collision. The proxy stays out of the visible mesh. |

The script checks finite coordinates, pivot, applied scale, hull bounds, proxy geometry, outward face and corner normals, missing or collapsed UVs, and missing texture references. The outward check assumes the origin lies inside the hull. Complex node graphs and image textures require replacement with flat colors for this pilot. The browser and pilot validation check the visible stripe's actual placement.

Blender's exporter converts the visual once to glTF Y-up. The sidecar converts the proxy center from (x, y, z) to (x, z, −y) and reorders unsigned dimensions to (x, z, y). Keep `module.glb` and `module.json` together. The `bh.asset/1` sidecar contains stable ID `module`, local collision, exporter settings, tool version, source category, provenance and the SHA-256 of the GLB.

Generated originals are marked `permitted`. An existing file defaults to `unknown`, even for the reopened sample. Its sidecar will therefore differ from the generated sidecar. Set `--provenance restricted` for a restricted source. Use `--provenance permitted` only after checking the source and the allowed distribution. The declaration records the operator's decision. Review exported names and keep private source files and outputs outside the repository.

## Evidence and references

On Linux, Blender 4.3.2 with Khronos glTF Blender I/O 4.3.47 produced a 2,916-byte GLB containing 12 hull triangles and two stripe triangles. Two synthetic runs matched byte for byte for both files. Reloading the sample reproduced the GLB without changing the source. The installed build logged that optional Draco compression was unavailable. The pilot uses uncompressed geometry. Windows and Unreal transfer remain open.

The tests run real Blender subprocesses and skip if no executable is found. They inspect the serialized stripe positions and normals, exercise invalid authoring inputs, check a display rename, and confirm an attempted overwrite preserves the previous output. On Linux run `python -m unittest discover -s tests -p 'test_blender*.py' -v`. For a standalone export use `blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python adapters/blender/export_module.py -- --synthetic --out ../blender-out`.

Consult the [Blender 4.3 glTF manual](https://docs.blender.org/manual/en/4.3/addons/import_export/scene_gltf2.html), [command-line arguments](https://docs.blender.org/manual/en/4.3/advanced/command_line/arguments.html), [mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html) and [export operator API](https://docs.blender.org/api/current/bpy.ops.export_scene.html). The API links track current Blender. The tested operator arguments were checked against Blender 4.3.2's own runtime definitions.
