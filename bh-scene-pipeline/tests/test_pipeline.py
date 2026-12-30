"""End-to-end offline checks and deliberate defects from PILOT.md."""

import copy
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

from bhscene import bundle, fixture
from bhscene.glb import read_parts
from bhscene.geometry import mesh_glb
from bhscene.io import decode, encode, sha

ROOT = Path(__file__).resolve().parents[1]


def replace_doc(data, edit):
    length = struct.unpack_from("<I", data, 12)[0]
    doc = decode(data[20:20+length])
    edit(doc)
    changed = encode(doc)
    changed += b" " * (-len(changed) % 4)
    rest = data[20+length:]
    return struct.pack("<4sIII4s", b"glTF", 2, 20+len(changed)+len(rest),
                       len(changed), b"JSON") + changed + rest


class PipelineTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="BH Scene ")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.src, self.out = self.root/"src", self.root/"out"
        fixture.generate(self.src)
        self.manifest = self.src / "source.json"
        self.raw = decode(self.manifest.read_bytes())

    def reject(self, change, pattern, pilot="base"):
        mutated = copy.deepcopy(self.raw)
        change(mutated["scene"])
        self.manifest.write_bytes(encode(mutated))
        with self.assertRaisesRegex(ValueError, pattern):
            bundle.pack(self.src, self.out, pilot=pilot)
        self.assertFalse(self.out.exists())
        self.assertFalse(list(self.root.glob(".bh-*")))

    def test_counts_and_required_objects(self):
        self.reject(lambda s: s["placements"].pop(0), "placements count 4.*module_a", None)
        self.reject(lambda s: s["markers"].pop(0), "spawn_a", None)
        self.reject(lambda s: s["markers"].pop(), "dock_a")
        self.reject(lambda s: s["collisions"].pop(), "box_d")
        self.reject(lambda s: s["placements"][0].update(asset="beacon"), "module count 3/4")
        self.reject(lambda s: s["placements"][0].update(asset="missing"), "missing asset")

    def test_conversion_and_poses(self):
        self.reject(lambda s: s["placements"][0].update(position=[-3, -2, 0]), "module_a.position")
        self.reject(lambda s: s["placements"][1].update(scale=[100]*3), "module_b.scale")
        self.reject(lambda s: s["placements"][2].update(position=[-300, 0, -800]), "module_c.position")
        self.reject(lambda s: s["placements"][3].update(rotation=[0, 0, 0, 1]), "module_d.rotation")
        self.reject(lambda s: s["placements"][0].update(scale=[0, 1, 1]), "invalid module_a.scale")
        self.reject(lambda s: s["markers"][0].update(position=[1.002, 2, 3]), "spawn_a.position")
        self.reject(lambda s: s["markers"][1].update(rotation=[0]*4), "unit quaternion")
        self.reject(lambda s: s["markers"][1].update(type="spawn"), "dock_a")
        self.reject(lambda s: s["collisions"][0].update(owner="module_b"), "owner module_a")
        self.reject(lambda s: s["collisions"][0].update(size=[1]*3), "box_a.size")

    def test_ids_versions_types(self):
        self.reject(lambda s: s["markers"][0].update(id="module_b"), "duplicate ID")
        self.reject(lambda s: s["markers"][0].update(id="aux"), "invalid ID")
        self.reject(lambda s: s.update(format="bh.scene/9"), "unsupported scene format")
        self.reject(lambda s: s.update(foo=True), "unexpected fields")
        self.reject(lambda s: s["markers"][0].update(position=[True, 2, 3]), "invalid spawn")
        self.reject(lambda s: s["markers"][0].update(position=[1, 2]), "invalid spawn")
        self.reject(lambda s: s["collisions"][0].update(type="capsule"), "unsupported shape")
        self.reject(lambda s: s["collisions"][0].update(owner="none"), "unknown owner")

    def test_strict_json(self):
        for token in ("NaN", "1e999", "-Infinity", "Infinity"):
            self.manifest.write_bytes(encode(self.raw).replace(b'"position":[', b'"position":['+token.encode()+b',', 1))
            with self.assertRaisesRegex(ValueError, "non-finite"):
                bundle.pack(self.src, self.out)
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            decode(b'{"a":1,"a":2}')

    def test_path_escape(self):
        for path in ("../outside.glb", "/tmp/module.glb", "assets/../module.glb",
                     "assets\\module.glb", "C:/a.glb", "assets/con.glb", "https://invalid/mesh"):
            with self.subTest(path=path):
                self.reject(lambda s: s["assets"][0].update(path=path), "unsafe asset path")

    def test_symlink_is_not_an_asset(self):
        link = self.src / "assets/module.glb"
        outside = link.rename(self.root / "outside.glb")
        try:
            link.symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        with self.assertRaisesRegex(ValueError, "link"):
            bundle.pack(self.src, self.out)

    def test_hardlink_is_not_an_asset(self):
        os.link(self.src/"assets/module.glb", self.root/"second.glb")
        with self.assertRaisesRegex(ValueError, "link"):
            bundle.pack(self.src, self.out)

    def test_absent_and_extra_content(self):
        bundle.pack(self.src, self.out)
        extra = self.out / "extra.dat"
        extra.write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "extra.dat"):
            bundle.validate(self.out)
        extra.unlink()
        (self.out/"assets/module.glb").unlink()
        with self.assertRaisesRegex(ValueError, "module.glb"):
            bundle.validate(self.out)
        (self.src/"assets/beacon.glb").unlink()
        with self.assertRaisesRegex(ValueError, "beacon.glb"):
            bundle.pack(self.src, self.root/"candidate")

    def test_modified_asset_scene_and_inventory(self):
        result = bundle.pack(self.src, self.out)
        self.assertEqual(result["pin"], sha((self.out/"inventory.json").read_bytes()))
        with self.assertRaisesRegex(ValueError, "inventory pin"):
            bundle.validate(self.out, pin="0"*64)
        for name in ("assets/module.glb", "scene.json"):
            path = self.out / name
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                bundle.validate(self.out)
            path.write_bytes(original)
        path = self.out / "inventory.json"
        inv = decode(path.read_bytes())
        for change, message in [({"format":"v99"}, "unsupported"), ({"revision":"0"*64}, "inventory mismatch"),
                                ({"files": dict(inv["files"], extra="x")}, "inventory mismatch")]:
            path.write_bytes(encode({**inv, **change}))
            with self.assertRaisesRegex(ValueError, message):
                bundle.validate(self.out)

    def test_failed_candidate_preserves_last_export(self):
        published = self.root / "published"
        result = bundle.pack(self.src, published)
        with self.assertRaisesRegex(ValueError, "output exists"):
            bundle.pack(self.src, published)
        (self.src/"assets/module.glb").write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "short GLB"):
            bundle.pack(self.src, self.out)
        self.assertFalse(self.out.exists())
        bundle.validate(published, pin=result["pin"])
        with self.assertRaisesRegex(ValueError, "outside"):
            bundle.pack(self.src, self.src/"candidate")

    def test_glb_subset_and_limits(self):
        raw = (self.src/"assets/module.glb").read_bytes()
        for mutation, msg in [
            (lambda g: g["buffers"][0].update(uri="../external.bin"), "unsupported GLB uri"),
            (lambda g: g["nodes"][0].update(translation=[1, 0, 0]), "untransformed"),
            (lambda g: g.update(extensionsRequired=["unsupported"]), "bake"),
            (lambda g: g["accessors"][0].update(count=1000000), "bounds"),
            (lambda g: g["meshes"][0]["primitives"][0].update(material=-1), "index out of range"),
            (lambda g: g["materials"][0]["pbrMetallicRoughness"].update(baseColorFactor=[1, 0, 0, 0]),
             "solid color"),
        ]:
            with self.subTest(msg=msg), self.assertRaisesRegex(ValueError, msg):
                read_parts(replace_doc(raw, mutation))
        corrupt = bytearray(raw)
        struct.pack_into("<f", corrupt, len(raw)-4, float("nan"))
        with self.assertRaisesRegex(ValueError, "non-finite GLB"):
            read_parts(corrupt)

    def test_lost_or_duplicated_faces_with_intact_bounds(self):
        path = self.src/"assets/module.glb"
        (name, color, hull), stripe = read_parts(path.read_bytes())
        for damaged in (hull[:4], hull[:10] + hull[:2]):
            path.write_bytes(mesh_glb([(name, color, damaged), stripe]))
            with self.assertRaisesRegex(ValueError, "triangle count|winding"):
                bundle.pack(self.src, self.out, pilot="base")

    def test_mirrored_visual_behind_valid_pose(self):
        path = self.src/"assets/module.glb"
        data = bytearray(path.read_bytes())
        length = struct.unpack_from("<I", data, 12)[0]
        doc = decode(data[20:20+length])
        start = 28 + length + doc["bufferViews"][2]["byteOffset"]
        for i in range(start, start+72, 12):
            struct.pack_into("<f", data, i, -struct.unpack_from("<f", data, i)[0])
        path.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "stripe"):
            bundle.pack(self.src, self.out, pilot="base")

    def test_optional_fallback_and_missing_required_feature(self):
        report = bundle.pack(self.src, self.root/"good")
        self.assertIn("beacon_pulse", report["warnings"][0])
        self.assertIn("Solid teal", report["warnings"][0])
        self.raw["features"][0]["required"] = True
        self.manifest.write_bytes(encode(self.raw))
        with self.assertRaisesRegex(ValueError, "required beacon_pulse unsupported.*baking"):
            bundle.pack(self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_rights_decisions(self):
        for status in ("unknown", "restricted"):
            self.raw["provenance"]["module"] = status
            self.manifest.write_bytes(encode(self.raw))
            path = self.root / status
            self.assertIn(status, str(bundle.pack(self.src, path)["warnings"]))
            with self.assertRaisesRegex(ValueError, "module provenance"):
                bundle.validate(path, public=True)
            with self.assertRaisesRegex(ValueError, "module provenance"):
                bundle.pack(self.src, self.out, public=True)
        del self.raw["provenance"]["module"]
        self.manifest.write_bytes(encode(self.raw))
        with self.assertRaisesRegex(ValueError, "provenance"):
            bundle.pack(self.src, self.out)

    def test_repeat_order_edit_and_stale_pair(self):
        repeat, edited = self.root/"repeat", self.root/"edited"
        bundle.pack(self.src, self.out, pilot="base", public=True)
        scene = self.raw["scene"]
        for key in ("assets", "placements", "collisions", "markers"):
            scene[key].reverse()
        self.manifest.write_bytes(encode(self.raw))
        bundle.pack(self.src, repeat, pilot="base")
        fixture.generate(self.root/"edit-src", edited=True)
        bundle.pack(self.root/"edit-src", edited, pilot="edited")
        result = bundle.compare(self.out, repeat, edited, public=True)
        self.assertNotEqual(result["basePin"], result["editedPin"])
        self.assertEqual(result["repeat"], "identical")
        shutil.copyfile(self.out/"inventory.json", edited/"inventory.json")
        with self.assertRaisesRegex(ValueError, "scene.json digest mismatch"):
            bundle.validate(edited)

    def test_second_edit_inside_tolerance_still_fails(self):
        repeat, edited = self.root/"repeat", self.root/"edited"
        bundle.pack(self.src, self.out)
        bundle.pack(self.src, repeat)
        markers = self.raw["scene"]["markers"]
        markers[0]["position"][0] = 2
        markers[1]["position"][0] = 0.0001
        self.manifest.write_bytes(encode(self.raw))
        bundle.pack(self.src, edited, pilot="edited")
        with self.assertRaisesRegex(ValueError, "only spawn_a"):
            bundle.compare(self.out, repeat, edited)

    def test_nondeterministic_asset_identified(self):
        bundle.pack(self.src, self.out)
        path = self.src / "assets/module.glb"
        path.write_bytes(path.read_bytes().replace(b"Hull", b"Body"))
        again = self.root / "again"
        bundle.pack(self.src, again)
        fixture.generate(self.root/"edit-src", edited=True)
        bundle.pack(self.root/"edit-src", self.root/"edit")
        with self.assertRaisesRegex(ValueError, "nondeterministic bytes.*module.glb"):
            bundle.compare(self.out, again, self.root/"edit")

    def test_blender_sidecar_contract(self):
        asset = self.root / "asset"
        asset.mkdir()
        data = (self.src / "assets/module.glb").read_bytes()
        (asset/"module.glb").write_bytes(data)
        meta = dict(format="bh.asset/1", id="module", adapter="blender", source="blend_module",
                    toolVersion="mock", provenance="restricted", sha256=sha(data),
                    collision=dict(type="box", size=[2]*3, center=[0]*3))
        (asset/"module.json").write_bytes(encode(meta))
        fixture.generate(self.root/"source2", module=asset)
        with self.assertRaisesRegex(ValueError, "restricted"):
            bundle.pack(self.root/"source2", self.out, public=True)
        (asset/"module.glb").write_bytes(data+b"x")
        with self.assertRaisesRegex(ValueError, "digest"):
            fixture.read_module(asset)

    def test_cli_inspect_and_first_failure(self):
        def run(*args):
            return subprocess.run([sys.executable, "-m", "bhscene", *args], capture_output=True,
                                  cwd=ROOT, timeout=30)
        proc = run("pack", self.src, self.out, "--pilot", "base", "--public")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        inspected = run("inspect", self.out, "--pin", report["pin"])
        self.assertEqual(inspected.returncode, 0, inspected.stderr)
        self.assertEqual(json.loads(inspected.stdout)["verification"]["counts"]["placements"], 5)
        invalid = run("validate", self.out, "--pilot", "edited")
        self.assertEqual(invalid.returncode, 1)
        self.assertIn("spawn_a", json.loads(invalid.stderr)["errors"][0])
        self.assertFalse(invalid.stdout)
