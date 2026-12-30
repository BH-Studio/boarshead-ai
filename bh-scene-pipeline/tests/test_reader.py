"""Read the same scene bytes through a separately compiled C++17 consumer."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from bhscene import fixture
from bhscene.io import encode

ROOT = Path(__file__).resolve().parents[1]
READER = Path(os.getenv("BH_READER", ROOT/"build"/("bh-reader.exe" if os.name == "nt" else "bh-reader")))


@unittest.skipUnless(READER.is_file(), "Build the headless reader first or set BH_READER")
class ReaderTests(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source"
            fixture.generate(source)
            self.scene = json.loads((source/"source.json").read_bytes())["scene"]

    def invoke(self, *args, valid=True):
        proc = subprocess.run([READER.resolve(), "-", *args], input=encode(self.scene),
                              capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 0 if valid else 1, proc.stderr)
        return json.loads(proc.stdout) if valid else proc.stderr.decode()

    def test_base_and_edit(self):
        a = self.invoke("base")
        self.assertEqual(a["markers"]["spawn_a"]["position"], [1, 2, 3])
        self.assertAlmostEqual(a["placements"]["module_d"]["front"][0], -1)
        self.assertEqual(a["hit"]["point"], [-3, 0, -1])
        self.assertIsNone(a["miss"])
        self.assertIn("spawn_a", self.invoke("edited", valid=False))
        self.scene["markers"][0]["position"] = [2, 2, 3]
        a["markers"]["spawn_a"]["position"][0] = 2
        self.assertEqual(a, self.invoke("edited"))

    def test_independent_misorientation_and_loss(self):
        self.scene["placements"][3]["rotation"] = [0, 0, 0, 1]
        self.assertIn("module_d front", self.invoke("base", valid=False))
        self.scene["markers"].pop()
        self.assertIn("counts", self.invoke("base", valid=False))

    def test_format_ownership_and_identity(self):
        self.scene["format"] = "bh.scene/2"
        self.assertIn("format", self.invoke(valid=False))
        self.scene["format"] = "bh.scene/1"
        self.scene["collisions"][0]["owner"] = "missing"
        self.assertIn("box_a", self.invoke(valid=False))
        self.scene["markers"][0]["id"] = "module_a"
        self.assertIn("duplicate", self.invoke(valid=False))

    def test_local_box_rotation_nonuniform_scale_and_segment_end(self):
        # Rotate a non-cubic box. Its local X extent must now set the Z hit.
        self.scene["placements"][0].update(rotation=[0, 2**-0.5, 0, 2**-0.5], scale=[2,1,1])
        self.scene["collisions"][0].update(size=[0.5, 2, 3], center=[0.25, 0, 0])
        self.assertAlmostEqual(self.invoke()["hit"]["point"][2], -2)
        self.scene["placements"][0]["position"] = [-3, 0, -5]
        self.assertIsNone(self.invoke()["hit"])

    def test_order_does_not_choose_hit(self):
        self.scene["placements"][2]["position"] = [-3, 0, 0]
        self.scene["collisions"].reverse()
        self.assertEqual(self.invoke()["hit"]["id"], "box_c")
