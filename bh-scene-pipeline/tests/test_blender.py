"""Real background Blender tests. No bpy imports in the host Python process."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "adapters" / "blender" / "export_module.py"
BLENDER = os.environ.get("BLENDER_BIN") or shutil.which("blender")


@unittest.skipUnless(BLENDER, "Blender not installed. Set BLENDER_BIN to run editor tests.")
class BlenderTests(unittest.TestCase):
    def launch(self, *args, script=ADAPTER, success=True):
        cmd = [BLENDER, "-b", "--factory-startup", "--disable-autoexec",
               "--python-exit-code", "1", "--python", str(script), "--", *map(str, args)]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding="utf-8", errors="replace", timeout=120)
        self.assertEqual(result.returncode == 0, success, result.stdout)
        return result.stdout

    def test_export_repeat_and_reload(self):
        with tempfile.TemporaryDirectory(prefix="BH Blender ") as temp:
            root = Path(temp)
            sample = root / "sample.blend"
            first, again, loaded = (root / name for name in ("first", "again", "loaded"))
            self.launch("--synthetic", "--out", first, "--save-source", sample)
            snapshot = sample.read_bytes()
            self.launch("--synthetic", "--out", again)
            self.launch("--source", sample, "--out", loaded)
            self.assertEqual(snapshot, sample.read_bytes())
            self.assertEqual(json.loads((loaded / "module.json").read_bytes())["provenance"],
                             "unknown")
            meta = json.loads((first / "module.json").read_bytes())
            data = (first / "module.glb").read_bytes()
            self.assertEqual(meta["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(meta["provenance"], "permitted")
            self.assertEqual(meta["collision"], dict(type="box", center=[0, 0, 0], size=[2, 2, 2]))
            self.assertEqual((first / "module.json").read_bytes(), (again / "module.json").read_bytes())
            for folder in (again, loaded):
                self.assertEqual(data, (folder / "module.glb").read_bytes())
            self.check_glb(data)
            failure = self.launch("--source", sample, "--out", first, success=False)
            self.assertIn("output exists", failure)
            self.assertEqual(data, (first / "module.glb").read_bytes())

    def check_glb(self, data):
        self.assertEqual(struct.unpack_from("<4sII", data), (b"glTF", 2, len(data)))
        length = struct.unpack_from("<I", data, 12)[0]
        doc = json.loads(data[20:20+length])
        self.assertEqual(len(doc["nodes"]), 1)
        self.assertEqual(len(doc["meshes"]), 1)
        parts = doc["meshes"][0]["primitives"]
        self.assertEqual(len(parts), 2)
        by_name = {doc["materials"][p["material"]]["name"]: p for p in parts}
        hull = doc["accessors"][by_name["Hull"]["attributes"]["POSITION"]]
        self.assertEqual([hull["min"], hull["max"]], [[-1] * 3, [1] * 3])
        stripe = by_name["Stripe"]["attributes"]
        self.assertIn("TEXCOORD_0", stripe)

        def vectors(attribute):
            acc = doc["accessors"][stripe[attribute]]
            view = doc["bufferViews"][acc["bufferView"]]
            start = 28 + length + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
            return [struct.unpack_from("<3f", data, start + i * view.get("byteStride", 12))
                    for i in range(acc["count"])]

        for x, y, z in vectors("POSITION"):
            self.assertAlmostEqual(abs(x - .5), .175, places=5)
            self.assertAlmostEqual(abs(y), .8, places=5)
            self.assertAlmostEqual(z, -1.01, places=5)
        for normal in vectors("NORMAL"):
            self.assertEqual(normal, (0, 0, -1))

    def test_invalid_authoring_inputs(self):
        result = self.launch("--inside-blender", script=Path(__file__).resolve())
        self.assertIn("BH_BLENDER_CHECKS_OK", result)


def exercise_checks():
    """Exercise editor data mutations in a single disposable Blender process."""
    import bpy
    sys.path.insert(0, str(ADAPTER.parent))
    import export_module as adapter

    test = unittest.TestCase()
    adapter.make_sample()
    obj = bpy.data.objects["module"]
    obj.name = "Renamed by artist"
    test.assertEqual(adapter.check_scene()[0], obj)
    obj.scale.x = 100
    with test.assertRaisesRegex(ValueError, "scale"):
        adapter.check_scene()
    obj.scale.x = 1
    obj.location.x = .2
    with test.assertRaisesRegex(ValueError, "pivot"):
        adapter.check_scene()
    obj.location.x = 0
    material = obj.data.materials[0]
    nodes = material.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    with test.assertRaisesRegex(ValueError, "missing texture"):
        adapter.check_scene()
    with tempfile.TemporaryDirectory() as temp:
        image = bpy.data.images.new("Lost", width=8, height=8)
        image.filepath = str(Path(temp) / "missing.png")
        texture.image = image
        with test.assertRaisesRegex(ValueError, "missing texture"):
            adapter.check_scene()
    nodes.remove(texture)
    noise = nodes.new("ShaderNodeTexNoise")
    with test.assertRaisesRegex(ValueError, "procedural"):
        adapter.check_scene()
    nodes.remove(noise)
    for datum in obj.data.uv_layers.active.data:
        datum.uv = (0, 0)
    with test.assertRaisesRegex(ValueError, "invalid UVs"):
        adapter.check_scene()
    obj.data.uv_layers.remove(obj.data.uv_layers.active)
    with test.assertRaisesRegex(ValueError, "UV"):
        adapter.check_scene()
    adapter.make_sample()
    bpy.data.objects["module"].data.polygons[0].flip()
    with test.assertRaisesRegex(ValueError, "normal"):
        adapter.check_scene()
    adapter.make_sample()
    bpy.data.objects["box"].data.vertices[0].co.x = -.5
    with test.assertRaisesRegex(ValueError, "box"):
        adapter.check_scene()
    adapter.make_sample()
    bpy.data.objects["module"].data.vertices[0].co.x = -100
    with test.assertRaisesRegex(ValueError, "2 m hull"):
        adapter.check_scene()
    print("BH_BLENDER_CHECKS_OK")


if __name__ == "__main__":
    if "--inside-blender" in sys.argv:
        exercise_checks()
    else:
        unittest.main()
