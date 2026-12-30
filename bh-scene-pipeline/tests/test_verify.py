"""Pilot result reporting and source identity. No editor evidence is produced."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bhscene import fixture
from bhscene.io import encode
from verify import check_capture

ROOT = Path(__file__).resolve().parents[1]


class RunnerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def verify(self, *args):
        out = self.root/"run"
        process = subprocess.run([sys.executable, "verify.py", "--out", out, *args], cwd=ROOT,
                                 capture_output=True, timeout=30)
        self.assertTrue((out/"results.json").exists(), process.stderr)
        return process.returncode, json.loads((out/"results.json").read_bytes())

    def test_no_consumer_is_not_a_consumer_pass(self):
        code, result = self.verify()
        self.assertEqual(code, 0)
        self.assertEqual(set(result["checks"].values()), {"not run"})
        self.assertEqual(result["staleInventory"], "rejected")
        self.assertEqual(result["comparison"]["repeat"], "identical")

    def test_missing_reader_is_blocked(self):
        code, result = self.verify("--reader", self.root/"missing.exe")
        self.assertEqual((code, result["status"]), (2, "blocked"))

    def test_mislabeled_capture_is_not_editor_evidence(self):
        inputs = self.root/"sources"
        for name in ("base", "repeat", "edited"):
            fixture.generate(inputs/name, edited=name == "edited")
        code, result = self.verify("--sources", inputs)
        self.assertEqual(code, 1)
        self.assertIn("editor.json", result["firstDiscrepancy"])
        fake = dict(adapter="unreal", exporter="0.1.0", route="unreal", toolVersion="mock",
                    repeatByteDifferences=[], restored=True, elapsedMs={"base":0,"repeat":0,"edited":0})
        for changes, error in [({}, "disagrees"), ({"restored":False}, "restoration"),
                               ({"repeatByteDifferences":["source.json"]}, "non-repeatable")]:
            (inputs/"editor.json").write_bytes(encode({**fake, **changes}))
            with self.assertRaisesRegex(ValueError, error):
                check_capture(inputs)
