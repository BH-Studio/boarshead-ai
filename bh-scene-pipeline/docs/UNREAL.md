# BH Scene Exporter · Unreal Editor 5.6

**Editor status is open.** The Python data bridge and packaging tests ran on Linux. The editor code was syntax checked and its calls checked against Epic's 5.6 documentation. The setup, actual mesh readback, level persistence, marker edit and Blender transfer still need Raventhorn. Run the direct trial first to isolate any failure in the linked trial.

## Prepare Raventhorn

1. In Unreal Editor 5.6, create a disposable Blank project without starter content. Enable **Python Editor Script Plugin**, **Geometry Script** and **Editor Scripting Utilities** under Edit → Plugins. Restart. Use the full editor outside Play or Simulate. The adapter uses the embedded Python 3.11 interpreter.
2. Choose File → New Level → Empty Level. From Place Actors, place an Empty Actor. Reset its transform. In Details, use **Add** to add one **Instanced Static Mesh** component. Leave its mesh unset and its instances empty. Select only that actor.
3. Start PowerShell in `bh-scene-pipeline`. Complete the [README](../README.md) setup for the C++ reader and browser before verifying the captures. For the direct run use the block below as written. For the linked run first complete the [Blender synthetic export](BLENDER.md) in the same shell. Use a fresh empty level with a fresh empty actor and component. Switch `$linked` to `$true` and run the block again.

```powershell
$linked = $false
$trial = Join-Path $env:TEMP ("bh-ue-" + [guid]::NewGuid().ToString("N"))
$src = Join-Path $trial "sources"
$pyRoot = ConvertTo-Json -InputObject (Get-Location).Path -Compress
$pyOut = ConvertTo-Json -InputObject $src -Compress
$pyAsset = "None"
if ($linked) {
    if (!$asset -or !(Test-Path -LiteralPath "$asset/module.json")) {
        throw "Run the Blender synthetic export in this shell first"
    }
    $pyAsset = ConvertTo-Json -InputObject $asset -Compress
}
Write-Output "import sys; sys.path.insert(0, $pyRoot); import adapters.unreal.editor as bay; module = $pyAsset; out = $pyOut"
```

4. In Unreal, open Window → Output Log and switch its input to **Python**. Paste the single line printed by PowerShell. Then run the following command once.

```python
bay.setup(module)
```

5. Inspect in **Unlit** mode. The rack has four instances, three facing UE +X and the last facing −Y. Look for a blue body with a yellow patch on its +X side in local coordinates. The teal beacon is a separate static mesh actor. Four target points mark module pivots. Two more are spawn and dock. The eight actors carry persistent tags. New assets are under `/Game/BHScenePilot/Direct` or `/Game/BHScenePilot/Linked`. Setup refuses an existing route folder. If setup fails partway, preserve the first error and retry in a fresh disposable project.
6. Save the new level and its new assets. Rename a target point's **display label**. Close and reopen the level. If the interpreter restarted, paste the PowerShell output line again. In the Python console run each line separately.

```python
bay.select_bay()
bay.smoke(out, module)
```

Smoke writes three fresh source directories, `base`, `repeat` and `edited`. It physically moves `spawn_a` from UE (−300, 100, 200) to (−300, 200, 200) cm and restores the original transform in a cleanup block. Check the restored coordinates before saving. Smoke may mark the map dirty. The adapter never saves the map. The separate `editor.json` records elapsed times and any differences between repeated captures. Keep that file and any first error in the Output Log private.

7. In the same PowerShell window, package, compare and run both consumers. The linked trial also checks that all three captured module files are byte-for-byte copies of the original Blender GLB.

```powershell
if ($linked) {
    $expected = (Get-FileHash "$asset/module.glb" -Algorithm SHA256).Hash
    foreach ($runName in "base","repeat","edited") {
        $file = Join-Path $src "$runName/assets/module.glb"
        if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $expected) {
            throw "Linked module changed in $runName"
        }
    }
}
python verify.py --sources $src --reader build/bh-reader.exe --browser --out "$trial/verified"
if ($LASTEXITCODE) { throw "Unreal capture verification failed" }
Write-Output $trial
```

Record the exact editor build, route, elapsed times, any lost components, fallback warnings and results from [the independent probes](../PILOT.md). In particular, require matching unchanged captures, fixed stripe pixels, the correct one-metre spawn change in both consumers and collision hit at z = −1 with a miss at x = 0. Keep Unreal projects, exports and reports outside this repository. A missing plugin or missing browser is an unrun stage. An incorrect transform or lost stripe is a failure.

## Iterating and testing errors

For a normal read-only capture select all eight actors or call `bay.select_bay()`. Run `bay.export_selected(out + "_single", module)` with a fresh destination. Use `python -m bhscene pack "${src}_single" "$trial/single" --pilot base --public` for an unchanged synthetic pilot. Omit `--pilot base` for intentionally different layouts. Use `--public` only for approved sources.

- Move a **module target point** and use `bay.select_bay()` followed by `bay.sync_instances()`. This explicit edit replaces all generated rack instances from those four target points. Export itself only reads the instance transforms. Marker and beacon edits require no sync.
- In a copy, remove one rack instance and try a single capture. Expect an instance count error. Undo the change. Move one instance without moving its anchor and expect a pose error. Coincident identical poses are ambiguous and fail. Restore by undoing or syncing the pilot rack.
- Deselect the spawn target and export without calling `select_bay`. Expect a missing role error. Add a Point Light component to a target, then select the bay and try again. Expect an unsupported component error identifying the type and the need to bake or replace it. Remove the test component afterward.
- For linked data, substitute a modified GLB in a disposable copy without changing the sidecar. Expect a digest error. Changing the sidecar alone to match a different GLB still fails the rack's revision check.

## Implementation boundary

The [editor adapter](../adapters/unreal/editor.py) reads a deliberately small selected bay. A tagged target supplies identity for each placement. It matches exactly one ISM world transform within 0.00001 in metres, canonical quaternion components and scale. The editor supplies actual positions and orientations. Actor labels, selection order, file paths and ISM indices supply no persistent identity. The rack tag `bh.bay.boxcm.200,200,200` declares the centered local box size in UE axis order. Linked mode also requires agreement with the Blender proxy. Engine physics cooking is outside this pilot.

The [bridge](../adapters/unreal/bridge.py) converts UE centimetres (X, Y, Z) to metres (Y, Z, −X) / 100 and quaternion (x, y, z, w) to (−y, −z, x, w). Scale is reordered without sign changes. It resolves triangle winding against the transformed face normal. A fingerprint records quantized local triangles including winding, independent of enumeration order. A changed mesh requires review and setup of a new revision. The direct route reads source model LOD 0 and admits the original generated boxes and panel only. The linked route reads Blender's GLB and collision sidecar, builds an editor proxy in centimetres, then compares its triangles to the linked geometry at 10 µm precision. It copies the original GLB and carries forward its provenance. A reviewed linked revision requires a new setup.

Custom Unreal shaders, procedural generators, arbitrary models, streaming and runtime logic are outside this profile. The report identifies the editor material fallback. Extra unsupported selected components block export. Only the explicit selection is in scope. Keep required scene objects selected.

## API references

Epic's 5.6 references cover [Python setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.6), [Geometry Script setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/geometry-scripting-users-guide-in-unreal-engine?application_version=5.6), [actor selection and transforms](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorActorSubsystem?application_version=5.6), [instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InstancedStaticMeshComponent?application_version=5.6), [buffer import](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_MeshEdits?application_version=5.6), [new static assets](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_NewAssetUtils?application_version=5.6), [LOD extraction](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_AssetUtils?application_version=5.6), [triangle queries](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_MeshQueries?application_version=5.6) and [materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary?application_version=5.6). The editor Python API is experimental. Repeat both trials before qualifying another engine build.
