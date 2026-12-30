"""Run in Blender background mode. See docs/BLENDER.md for the asset profile."""

import argparse
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile

import bpy
from mathutils import Matrix


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def finished(result, operation):
    require("FINISHED" in result, f"{operation} failed: {result}")


# Blender coordinates in metres. +Y is the front. The exporter handles Y-up.
CORNERS = [(x, y, z) for z in (-1, 1) for x, y in
           [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def add_mesh(role, vertices, faces):
    mesh = bpy.data.meshes.new(role)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(role, mesh)
    obj["bh_role"] = role
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_sample():
    finished(bpy.ops.wm.read_factory_settings(use_empty=True), "clear scratch scene")
    settings = bpy.context.scene.unit_settings
    settings.system = "METRIC"
    settings.scale_length = 1
    stripe = [(.675, 1.01, -.8), (.325, 1.01, -.8),
              (.325, 1.01, .8), (.675, 1.01, .8)]
    visual = add_mesh("module", CORNERS + stripe, FACES + [(8, 9, 10, 11)])
    mesh = visual.data
    for name, color in [("Hull", (.025, .18, .48, 1)), ("Stripe", (1, .8, .01, 1))]:
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        material.use_backface_culling = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color
        material.diffuse_color = color
        mesh.materials.append(material)
    mesh.polygons[-1].material_index = 1
    uv = mesh.uv_layers.new()
    for face in mesh.polygons:
        for index, point in zip(face.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[index].uv = point
    proxy = add_mesh("box", CORNERS, FACES)
    proxy.display_type = "WIRE"
    proxy.hide_render = True


def check_material(material):
    require(material and material.use_nodes, "module needs a Principled material per slot")
    tree = material.node_tree
    for node in tree.nodes:
        if node.type == "TEX_IMAGE":
            image = node.image
            require(image and (image.packed_file or
                    Path(bpy.path.abspath(image.filepath, library=image.library)).is_file()),
                    f"{material.name}: missing texture, relink the image")
    require(sorted(n.type for n in tree.nodes) == ["BSDF_PRINCIPLED", "OUTPUT_MATERIAL"]
            and len(tree.links) == 1 and tree.links[0].to_socket.name == "Surface",
            f"{material.name}: replace textures or procedural shader with a flat Principled color")


def check_mesh(obj):
    role = obj["bh_role"]
    require(obj.type == "MESH" and obj.mode == "OBJECT", f"{role}: need a mesh in Object mode")
    mesh = obj.data
    require(not (obj.parent or obj.modifiers or obj.constraints or obj.animation_data
                 or mesh.shape_keys or mesh.animation_data or obj.is_instancer),
            f"{role}: bake modifiers and hierarchy to a static mesh first")
    require(all(math.isfinite(v) and abs(v - target) < 1e-6
                for row, reference in zip(obj.matrix_world, Matrix.Identity(4))
                for v, target in zip(row, reference)),
            f"{role}: center pivot at origin and apply rotation and scale")
    require(mesh.polygons and not mesh.validate(verbose=False),
            f"{role}: invalid or empty mesh")
    require(all(math.isfinite(x) for v in mesh.vertices for x in v.co),
            f"{role}: non-finite vertex")
    # The pilot uses a convex body plus a front decal. Outward normals point
    # away from the common origin, including on the separate decal.
    for face in mesh.polygons:
        require(face.area > 1e-8 and face.normal.dot(face.center) > 0,
                f"{role}: check degeneracy or inward normal on face {face.index}")


def check_visual(obj):
    mesh = obj.data
    # Catch unit mistakes even when a bad scale has been applied to the mesh.
    bounds = [(min(axis), max(axis)) for axis in zip(*(v.co for v in mesh.vertices))]
    require(all(abs(lo + 1) <= 1e-5 and abs(hi - expected) <= 1e-5
                for (lo, hi), expected in zip(bounds, [1, 1.01, 1])),
            "module: expected a centered 2 m hull and front stripe at +1.01 m")
    for slot in obj.material_slots:
        check_material(slot.material)
    require(obj.material_slots and len(mesh.uv_layers) == 1,
            "module: require material and one UV layer")
    require(len(mesh.corner_normals) == len(mesh.loops), "module: missing normals")
    for i, normal in enumerate(mesh.corner_normals):
        require(abs(normal.vector.length - 1) < 1e-5 and
                normal.vector.dot(mesh.vertices[mesh.loops[i].vertex_index].co) > 0,
                f"module: invalid corner normal {i}")
    uv = mesh.uv_layers.active.data
    for tri in mesh.loop_triangles:
        a, b, c = (uv[i].uv.copy() for i in tri.loops)
        area2 = (b - a).cross(c - a)
        require(math.isfinite(area2) and abs(area2) > 1e-8,
                f"module: invalid UVs on face {tri.polygon_index}")


def box_metadata(mesh):
    coords = [tuple(v.co) for v in mesh.vertices]
    lo = [min(axis) for axis in zip(*coords)]
    hi = [max(axis) for axis in zip(*coords)]
    require(len(coords) == 8 and set(coords) == set(itertools.product(*zip(lo, hi)))
            and len(mesh.polygons) == 6 and all(
                len(face.vertices) == 4 and max(map(abs, face.normal)) > .999999
                for face in mesh.polygons), "box: need an axis-aligned six-face proxy")
    center = [(a + b) * .5 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    require(all(abs(c) < 1e-6 for c in center) and all(abs(d - 2) < 1e-6 for d in size),
            "box: expected a centered 2 m cube")
    return {"type": "box", "center": [center[0], center[2], 0.0 - center[1]],
            "size": [size[0], size[2], size[1]]}


def check_scene():
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    require(scene.unit_settings.system == "METRIC" and scene.unit_settings.scale_length == 1,
            "use metric units with unit scale 1")
    roles = {obj.get("bh_role"): obj for obj in scene.objects}
    require(set(roles) == {"module", "box"} and len(scene.objects) == 2,
            "need exactly two objects with bh_role values module and box")
    for obj in roles.values():
        check_mesh(obj)
    check_visual(roles["module"])
    return roles["module"], box_metadata(roles["box"].data)


def export_asset(folder, args):
    visual, collision = check_scene()
    for obj in bpy.context.view_layer.objects:
        obj.select_set(False)
    require(visual.visible_get(), "module must be visible in the active view layer")
    visual.select_set(True)
    bpy.context.view_layer.objects.active = visual
    glb = folder / "module.glb"
    finished(bpy.ops.export_scene.gltf(
        filepath=str(glb), export_format="GLB", use_selection=True, use_active_scene=True,
        export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT",
        export_extras=False, export_animations=False, export_skins=False, export_morph=False,
    ), "glTF export")
    data = glb.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + length])
    require(not doc.get("extensionsUsed") and not doc.get("images"),
            "replace extended materials with plain Principled colors")
    require(len(doc["meshes"]) == len(doc["nodes"]) == 1 and doc["nodes"][0].get("mesh") == 0
            and not any(k in doc["nodes"][0] for k in ("matrix", "scale", "rotation", "translation"))
            and all({"POSITION", "NORMAL", "TEXCOORD_0"} <= p["attributes"].keys()
                    for p in doc["meshes"][0]["primitives"]),
            "expected one untransformed visual with positions, normals and UVs")
    metadata = {
        "format": "bh.asset/1", "id": "module", "adapter": "blender",
        "toolVersion": ".".join(map(str, bpy.app.version)),
        "source": "synthetic_module" if args.synthetic else "blend_module",
        "provenance": "permitted" if args.synthetic else args.provenance,
        "settings": {"exporter": doc["asset"]["generator"], "axes": "Y_up", "unit": "m"},
        "collision": collision, "sha256": hashlib.sha256(data).hexdigest(),
    }
    (folder / "module.json").write_bytes(
        (json.dumps(metadata, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    return metadata


def main(argv):
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--synthetic", action="store_true")
    mode.add_argument("--source", type=Path)
    parser.add_argument("--save-source", type=Path)
    parser.add_argument("--provenance", choices=["permitted", "restricted", "unknown"])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    require(bpy.app.background, "background only, launch Blender with -b")
    out = args.out.absolute()
    require(not os.path.lexists(out), "output exists, choose a new directory")
    if args.synthetic:
        require(not args.provenance, "--provenance only applies to --source")
        if args.save_source:
            path = args.save_source.absolute()
            require(path.suffix == ".blend" and not os.path.lexists(path)
                    and path != out and out not in path.parents,
                    "choose a new .blend outside the output directory")
        make_sample()
    else:
        require(not args.save_source, "--save-source only applies to --synthetic")
        args.provenance = args.provenance or "unknown"
        require(args.source.is_file() and args.source.suffix.lower() == ".blend",
                "expected a readable .blend source")
        finished(bpy.ops.wm.open_mainfile(filepath=str(args.source.absolute()),
                                          load_ui=False, use_scripts=False), "open source")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        staged = Path(temp) / "asset"
        staged.mkdir()
        metadata = export_asset(staged, args)
        if args.save_source:
            path.parent.mkdir(parents=True, exist_ok=True)
            finished(bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True), "save sample")
        require(not os.path.lexists(out), "output appeared during export")
        staged.rename(out)
    print("BH_ASSET", json.dumps(metadata, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
