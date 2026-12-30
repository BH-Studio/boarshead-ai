"""BH Scene Exporter for Unreal Editor 5.6. Import from the editor's Python console."""

import time
from pathlib import Path

import unreal as ue

from bhscene.fixture import read_module
from bhscene.glb import read_parts
from bhscene.io import check, encode, publish, sha
from bhscene.pilot import geometry_probe
from . import bridge as bh

# Native authoring values in cm, UE yaw degrees. Used only by setup.
AUTHOR = {
    "module_a": (200, -300, 0, 0), "module_b": (200, 300, 0, 0),
    "module_c": (800, -300, 0, 0), "module_d": (800, 300, 0, -90),
    "spawn_a": (-300, 100, 200, 0), "dock_a": (600, 0, 100, 0),
    "beacon_a": (500, 700, 0, 0),
}
PREFIX = "bh.bay."


def _actors():
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    check(actors is not None, "EditorActorSubsystem unavailable, open the full editor")
    return actors


def _values(actor, key):
    prefix = PREFIX + key + "."
    return [str(s)[len(prefix):] for s in actor.get_editor_property("tags")
            if str(s).startswith(prefix)]


def _value(actor, key):
    data = _values(actor, key)
    check(len(data) == 1, f"expected exactly one BH {key} tag on {actor.get_actor_label()}")
    return data[0]


def _tag(actor, role, **metadata):
    tags = list(actor.get_editor_property("tags"))
    tags.extend(f"{PREFIX}{k}.{v}" for k, v in dict(role=role, **metadata).items())
    actor.set_editor_property("tags", tags)
    actor.set_actor_label("BH " + role)


def _components(actor, kind=None):
    allowed = {"SceneComponent", "ArrowComponent", "BillboardComponent"}
    if kind:
        allowed.add(kind.__name__)
    for component in actor.get_components_by_class(ue.ActorComponent):
        name = component.get_class().get_name()
        check(name in allowed, f"unsupported {name} on {actor.get_actor_label()}, bake or replace")
    if kind:
        items = actor.get_components_by_class(kind)
        check(len(items) == 1, f"need exactly one {kind.__name__} on {actor.get_actor_label()}")
        return items[0]


def _selection():
    actors = {}
    for actor in _actors().get_selected_level_actors():
        key = _value(actor, "role")
        check(key in bh.ROLES and key not in actors, f"unknown or duplicate role {key}")
        actors[key] = actor
    missing = sorted(set(bh.ROLES) - actors.keys())
    check(not missing, f"missing selected actors {missing}")
    for k in (*bh.ANCHORS, *bh.MARKERS):
        check(isinstance(actors[k], ue.TargetPoint), "expected TargetPoint for " + k)
        _components(actors[k])
    return actors


def select_bay():
    """Restore selection by persistent tags after saving, renaming and reloading."""
    actors = [a for a in _actors().get_all_level_actors() if _values(a, "role")]
    _actors().set_selected_level_actors(actors)
    _selection()


def _xyz(v):
    return v.x, v.y, v.z


def _pose(transform):
    check(transform is not None, "missing world transform")
    q = transform.rotation
    return bh.pose(_xyz(transform.translation), (*_xyz(q), q.w), _xyz(transform.scale3d))


def _triangles(mesh):
    check(mesh is not None, "missing static mesh")
    dynamic, outcome = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(
        mesh, ue.DynamicMesh(), ue.GeometryScriptCopyMeshFromAssetOptions(use_build_scale=True),
        ue.GeometryScriptMeshReadLOD(lod_type=ue.GeometryScriptLODType.SOURCE_MODEL))
    check(outcome == ue.GeometryScriptOutcomePins.SUCCESS, "cannot read source model LOD 0")
    query = ue.GeometryScript_MeshQueries
    result = []
    for i in range(query.get_num_triangle_i_ds(dynamic)):
        valid, a, b, c = query.get_triangle_positions(dynamic, i)
        if valid:
            normal, ok = query.get_triangle_face_normal(dynamic, i)
            check(ok, "missing triangle normal")
            result.append(bh.face([_xyz(p) for p in (a, b, c)], _xyz(normal)))
    check(result, "empty source model")
    return result


def _material(folder, name, color):
    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        name, folder, ue.Material, ue.MaterialFactoryNew())
    check(mat, f"cannot create {name}")
    edit = ue.MaterialEditingLibrary
    node = edit.create_material_expression(mat, ue.MaterialExpressionConstant3Vector, -320, 0)
    check(node, "material expression unavailable")
    node.set_editor_property("constant", ue.LinearColor(*color, 1.0))
    check(edit.connect_material_property(node, "", ue.MaterialProperty.MP_BASE_COLOR),
          f"cannot apply {name} color")
    edit.recompile_material(mat)
    return ue.StaticMaterial(material_interface=mat, material_slot_name=name)


def _append(dynamic, index, triangles_cm):
    vertices, faces = [], []
    for tri in triangles_cm:
        base = len(vertices)
        vertices.extend(ue.Vector(*p) for p in tri)
        faces.append(ue.IntVector(base, base+1, base+2))
    buffers = ue.GeometryScriptSimpleMeshBuffers(vertices=vertices, triangles=faces)
    ue.GeometryScript_MeshEdits.append_buffers_to_mesh(dynamic, buffers, material_id=index)


def _create_mesh(folder, name, linked_parts=None):
    dynamic = ue.DynamicMesh()
    ue.GeometryScript_Materials.enable_material_i_ds(dynamic)
    if linked_parts:
        # The basis reflection and Unreal clockwise front convention cancel.
        # Build a disposable editor proxy. The linked GLB retains its original UVs.
        colors = []
        for i, (_, color, triangles) in enumerate(linked_parts):
            _append(dynamic, i, [[bh.local_cm(p) for p in t] for t in triangles])
            colors.append(color)
    else:
        size = 100 if name == "beacon" else 200
        ue.GeometryScript_Primitives.append_box(
            dynamic, ue.GeometryScriptPrimitiveOptions(), ue.Transform(), size, size, size,
            origin=ue.GeometryScriptPrimitiveOriginMode.CENTER)
        colors = [bh.BEACON if name == "beacon" else bh.BODY]
        if name == "module":
            a, b = (101, 32.5, -80), (101, 32.5, 80)
            c, d = (101, 67.5, 80), (101, 67.5, -80)
            _append(dynamic, 1, [(a, b, c), (a, c, d)])
            colors.append(bh.STRIPE)
    mesh, outcome = ue.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dynamic, folder + "/SM_" + name, ue.GeometryScriptCreateNewStaticMeshAssetOptions(
            enable_recompute_normals=True, enable_recompute_tangents=True))
    check(mesh and outcome == ue.GeometryScriptOutcomePins.SUCCESS, f"cannot create {name}")
    slots = [_material(folder, f"M_{name}_{i}", color) for i, color in enumerate(colors)]
    mesh.set_editor_property("static_materials", slots)
    return mesh


def _linked(module):
    if module is None:
        return None, None, None
    meta, data = read_module(Path(module))
    parts = read_parts(data)
    check(len(parts) == 2 and sum(len(t) for _, _, t in parts) == 14,
          "linked route needs the Blender pilot body and stripe quad")
    geometry_probe("module", parts)
    check(meta["collision"] == dict(type="box", size=[2, 2, 2], center=[0, 0, 0]),
          "expected the Blender pilot proxy")
    return meta, data, parts


def _compare_linked(parts, triangles):
    original = [tri for _, _, group in parts for tri in group]
    check(bh.fingerprint(original) == bh.fingerprint(triangles),
          "editor proxy diverged from Blender GLB, check axis, pivot, units and winding")


def setup(module=None):
    """Populate the selected empty ISM actor once, in a disposable blank level."""
    ed = _actors()
    selected = ed.get_selected_level_actors()
    check(len(selected) == 1, "select only the new empty ISM actor")
    rack = selected[0]
    check(not any(_values(a, "role") for a in ed.get_all_level_actors()), "bay already exists")
    ism = _components(rack, ue.InstancedStaticMeshComponent)
    check(not ism.static_mesh and not ism.get_instance_count(), "need an empty ISM")
    meta, data, parts = _linked(module)
    folder = "/Game/BHScenePilot/" + ("Linked" if data else "Direct")
    assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    check(assets is not None, "EditorAssetSubsystem unavailable")
    check(not assets.does_directory_exist(folder), f"{folder} already exists, use a clean project")
    check(assets.make_directory(folder), f"cannot create {folder}")
    module_mesh = _create_mesh(folder, "module", parts)
    beacon_mesh = _create_mesh(folder, "beacon")
    geometry = _triangles(module_mesh)
    if meta:
        _compare_linked(parts, geometry)
    else:
        bh.check_original("module", geometry)
    bh.check_original("beacon", _triangles(beacon_mesh))
    check(ism.set_static_mesh(module_mesh), "cannot assign module mesh")
    _tag(rack, "rack", mesh=bh.fingerprint(geometry),
         source=sha(data) if data else "direct", boxcm="200,200,200")
    for role, (x, y, z, yaw) in AUTHOR.items():
        cls = ue.StaticMeshActor if role == "beacon_a" else ue.TargetPoint
        actor = ed.spawn_actor_from_class(cls, ue.Vector(x, y, z), ue.Rotator(yaw=yaw))
        check(actor, "failed to spawn " + role)
        if role == "beacon_a":
            component = _components(actor, ue.StaticMeshComponent)
            check(component.set_static_mesh(beacon_mesh), "cannot assign beacon mesh")
            _tag(actor, role, mesh=bh.fingerprint(_triangles(beacon_mesh)))
        else:
            _tag(actor, role)
    select_bay()
    sync_instances()
    ue.log("BH bay ready. Inspect in Unlit view and save the new level and assets.")


def sync_instances():
    """Explicit edit command for the generated rack only. Export never calls it."""
    actors = _selection()
    rack = actors["rack"]
    ism = _components(rack, ue.InstancedStaticMeshComponent)
    check(bh.fingerprint(_triangles(ism.static_mesh)) == _value(rack, "mesh"),
          "unrecognized rack geometry")
    transforms = [actors[k].get_actor_transform() for k in bh.ANCHORS]
    poses = {k: _pose(t) for k, t in zip(bh.ANCHORS, transforms)}
    bh.bind_instances(poses, list(poses.values()))
    with ue.ScopedEditorTransaction("Sync BH pilot instances"):
        ism.modify()
        ism.clear_instances()
        for transform in transforms:
            check(ism.add_instance(transform, world_space=True) >= 0, "failed to add ISM instance")


def export_selected(out, module=None):
    """Read selected level data and new or linked visuals without mutating the level."""
    started = time.perf_counter()
    actors = _selection()
    rack, beacon = actors["rack"], actors["beacon_a"]
    ism = _components(rack, ue.InstancedStaticMeshComponent)
    plain = _components(beacon, ue.StaticMeshComponent)
    poses = {k: _pose(actors[k].get_actor_transform()) for k in (*bh.ANCHORS, *bh.MARKERS)}
    poses["beacon_a"] = _pose(plain.get_world_transform())
    instances = [_pose(ism.get_instance_transform(i, world_space=True))
                 for i in range(ism.get_instance_count())]
    meta, data, parts = _linked(module)
    check(_value(rack, "source") == (sha(data) if data else "direct"),
          "wrong linked module revision or route")
    triangles, beacon_triangles = _triangles(ism.static_mesh), _triangles(plain.static_mesh)
    for actor, surface in ((rack, triangles), (beacon, beacon_triangles)):
        check(bh.fingerprint(surface) == _value(actor, "mesh"),
              "unapproved source mesh change, review provenance and rebuild")
    sx, sy, sz = (float(v) for v in _value(rack, "boxcm").split(","))
    proxy = dict(type="box", center=[0, 0, 0], size=[sy/100, sz/100, sx/100])
    if meta:
        _compare_linked(parts, triangles)
        check(proxy == meta["collision"], "collision disagrees with Blender sidecar")
        proxy = meta["collision"]
    else:
        data = bh.direct_asset("module", triangles)
    version = ue.SystemLibrary.get_engine_version().split("-")[0]
    manifest = bh.source(version, poses, instances, proxy, meta)
    bh.write_source(out, manifest, data, bh.direct_asset("beacon", beacon_triangles))
    ue.log(f"BH Unreal {version}, {len(instances)} instances, "
           f"{len(triangles)} module and {len(beacon_triangles)} beacon triangles, "
           f"{time.perf_counter() - started:.3f} s")
    return manifest["scene"]


def smoke(out, module=None):
    """Measure two captures and one actual marker movement, then restore the marker."""
    ed = _actors()
    marker = _selection()["spawn_a"]
    initial = marker.get_actor_transform()
    check(_pose(initial)["position"] == [1, 2, 3], "start with the original spawn")
    timings, changed = {}, []
    with publish(out) as root:
        def capture(key):
            start = time.perf_counter()
            scene = export_selected(root / key, module)
            timings[key] = round(1000 * (time.perf_counter() - start), 3)
            return scene

        base = capture("base")
        capture("repeat")
        for name in ("source.json", "assets/module.glb", "assets/beacon.glb"):
            if (root / "base" / name).read_bytes() != (root / "repeat" / name).read_bytes():
                changed.append(name)
                ue.log_warning(f"BH repeat bytes differ in {name}. Compare both captures.")
        try:
            moved = marker.get_actor_transform()
            moved.translation = ue.Vector(-300, 200, 200)
            check(ed.set_actor_transform(marker, moved), "cannot move spawn_a")
            edited = capture("edited")
            next(m for m in base["markers"] if m["id"] == "spawn_a")["position"] = [2, 2, 3]
            check(base == edited, "unexpected changes after spawn edit")
        finally:
            check(ed.set_actor_transform(marker, initial) and _pose(marker.get_actor_transform()) ==
                  _pose(initial), "restore spawn_a manually before saving")
        report = dict(adapter="unreal", exporter=bh.VERSION,
                      toolVersion=ue.SystemLibrary.get_engine_version().split("-")[0],
                      route="blender" if module else "unreal", elapsedMs=timings,
                      repeatByteDifferences=changed, restored=True)
        (root / "editor.json").write_bytes(encode(report))
    ue.log("BH editor captures ready for offline validation and both consumers.")
