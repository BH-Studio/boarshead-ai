"""Unit and contract tests for the Python bridge. No Unreal Editor evidence."""

import copy
import importlib.util
import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from adapters.unreal import bridge
from bhscene.bundle import compare, pack
from bhscene.geometry import cuboid
from bhscene.glb import read_parts
from bhscene.io import decode, sha

HALF = math.sqrt(0.5)
IDENTITY = [0, 0, 0, 1]
UNIT = [1, 1, 1]


def inputs():
    poses = {}
    for key, point in [
        ("beacon_a", (500, 700, 0)), ("module_c", (800, -300, 0)),
        ("module_a", (200, -300, 0)), ("module_d", (800, 300, 0)),
        ("module_b", (200, 300, 0)), ("dock_a", (600, 0, 100)), ("spawn_a", (-300, 100, 200)),
    ]:
        q = [0, 0, -HALF, HALF] if key == "module_d" else IDENTITY
        poses[key] = bridge.pose(point, q, UNIT)
    instances = [poses[key] for key in bridge.ANCHORS]
    return poses, instances, dict(type="box", size=[2, 2, 2], center=[0, 0, 0])


def native_module():
    tris = cuboid([0, 0, 0], [2, 2, 2])
    a, b = (101, 32.5, -80), (101, 32.5, 80)
    c, d = (101, 67.5, 80), (101, 67.5, -80)
    return tris + [bridge.face(t, (1, 0, 0)) for t in [(a, b, c), (a, c, d)]]


class BridgeTests(unittest.TestCase):
    def test_axes_and_rotation(self):
        result = bridge.pose((-300, 100, 200), [0, 0, -HALF, HALF], [2, 3, 4])
        self.assertEqual(result["position"], [1, 2, 3])
        self.assertEqual(result["scale"], [3, 4, 2])
        self.assertEqual(result["rotation"], [0, 0.70710678, 0, 0.70710678])
        self.assertEqual(bridge.local_cm([1, 2, 3]), (-300, 100, 200))
        self.assertEqual(bridge.pose([0]*3, [0, 0, HALF, -HALF], UNIT)["rotation"],
                         result["rotation"])

    def test_invalid_components(self):
        for params in [([math.nan, 0, 0], IDENTITY, UNIT), (UNIT, IDENTITY, [1, 0, 1]),
                       (UNIT, [0]*4, UNIT), (UNIT, IDENTITY, [-1, 1, 1])]:
            with self.subTest(params=params), self.assertRaises(ValueError):
                bridge.pose(*params)
        with self.assertRaisesRegex(ValueError, "degenerate"):
            bridge.face([UNIT]*3, UNIT)

    def test_ambiguous_or_stale_ism_fails_closed(self):
        poses, instances, _ = inputs()
        with self.assertRaisesRegex(ValueError, "count 3"):
            bridge.bind_instances(poses, instances[:-1])
        with self.assertRaisesRegex(ValueError, "module_a"):
            bridge.bind_instances(poses, [instances[0], *instances[:-1]])
        with self.assertRaisesRegex(ValueError, "module_d"):
            bridge.bind_instances(poses, instances[:-1] + [poses["spawn_a"]])

    def test_material_and_winding(self):
        triangles = native_module()
        self.assertEqual(bridge.fingerprint(triangles), bridge.fingerprint(reversed(triangles)))
        body, stripe = read_parts(bridge.direct_asset("module", triangles))
        self.assertEqual(len(body[2]), 12)
        self.assertEqual(len(stripe[2]), 2)
        self.assertAlmostEqual(stripe[2][0][0][2], -1.01)
        self.assertGreater(stripe[1][0], 0.99)
        bad = triangles[:-1] + [triangles[-1][::-1]]
        self.assertNotEqual(bridge.fingerprint(triangles), bridge.fingerprint(bad))
        with self.assertRaisesRegex(ValueError, "winding"):
            bridge.direct_asset("module", bad)
        wrong = cuboid([0, 0, 0], [1, 2, 1])
        with self.assertRaisesRegex(ValueError, "unapproved"):
            bridge.direct_asset("beacon", wrong)

    def test_linked_provenance_survives(self):
        linked = dict(toolVersion="mock", provenance="restricted", sha256=sha(b"test"),
                      source="mock_asset")
        raw = bridge.source("mock", *inputs(), linked)
        self.assertEqual(raw["provenance"]["module"], "restricted")
        self.assertEqual(raw["settings"]["digest"], linked["sha256"])
        self.assertEqual(raw["settings"]["module_source"], "mock_asset")

    def test_offline_capture_contract(self):
        poses, instances, proxy = inputs()
        triangles = native_module()
        beacon = bridge.direct_asset("beacon", cuboid([0, 0, 0], UNIT))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for key in ("base", "repeat", "edited"):
                if key == "repeat":
                    instances.reverse()
                    triangles.reverse()
                if key == "edited":
                    poses["spawn_a"] = bridge.pose((-300, 200, 200), IDENTITY, UNIT)
                raw = bridge.source("mock", poses, instances, proxy)
                module = bridge.direct_asset("module", triangles)
                src = root / ("source_" + key)
                bridge.write_source(src, raw, module, beacon)
                with self.assertRaisesRegex(ValueError, "output exists"):
                    bridge.write_source(src, raw, module, beacon)
                report = pack(src, root / key, pilot="edited" if key == "edited" else "base",
                              public=True)
                self.assertTrue(any("editor_materials" in w for w in report["warnings"]))
            compare(root / "base", root / "repeat", root / "edited", public=True)


    def test_mock_smoke_restores_on_capture_failure_and_success(self):
        # Exercise the real smoke orchestration and rollback, independent of the editor.
        def vec(x, y, z):
            return SimpleNamespace(x=x, y=y, z=z)

        transform = SimpleNamespace(translation=vec(-300, 100, 200), scale3d=vec(1, 1, 1),
                                    rotation=SimpleNamespace(x=0, y=0, z=0, w=1))
        marker = SimpleNamespace(value=transform)
        marker.get_actor_transform = lambda: copy.deepcopy(marker.value)

        def move(actor, value):
            actor.value = copy.deepcopy(value)
            return True

        mock = SimpleNamespace(Vector=vec, log=lambda _: None,
                               SystemLibrary=SimpleNamespace(get_engine_version=lambda: "mock"))
        spec = importlib.util.spec_from_file_location(
            "adapters.unreal._test_editor", Path(bridge.__file__).with_name("editor.py"))
        editor = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"unreal": mock}):
            spec.loader.exec_module(editor)
        editor._actors = lambda: SimpleNamespace(set_actor_transform=move)
        editor._selection = lambda: {"spawn_a": marker}

        def capture(out, module):
            if module and out.name == "edited":
                self.assertEqual(marker.value.translation.y, 200)
                raise ValueError("simulated disk failure")
            poses, instances, proxy = inputs()
            poses["spawn_a"] = editor._pose(marker.get_actor_transform())
            raw = bridge.source("mock", poses, instances, proxy)
            bridge.write_source(out, raw, b"mock_module", b"mock_beacon")
            return raw["scene"]

        editor.export_selected = capture
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "trial"
            with self.assertRaisesRegex(ValueError, "disk failure"):
                editor.smoke(dest, "simulate_failure")
            self.assertFalse(dest.exists())
            self.assertEqual(marker.value, transform)
            editor.smoke(dest)
            self.assertEqual(marker.value, transform)
            report = decode((dest / "editor.json").read_bytes())
            self.assertEqual(report["repeatByteDifferences"], [])
            self.assertEqual(set(report["elapsedMs"]), {"base", "repeat", "edited"})
            self.assertTrue(report["restored"])


if __name__ == "__main__":
    unittest.main()
