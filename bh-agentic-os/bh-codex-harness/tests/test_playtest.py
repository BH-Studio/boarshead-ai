"""Offline regression tests for the optional diagnostic. No browser or optional dependencies."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PILOT = Path(__file__).resolve().parents[1] / "examples/playtest"
sys.path.insert(0, str(PILOT))
import audit
import probe
import run_pilot
sys.path.pop(0)


class FixtureTests(unittest.TestCase):
    def test_browser_input_uses_only_the_pinned_lf_bytes(self):
        approved = b"first\nsecond\n"
        with tempfile.TemporaryDirectory() as root, patch.object(
                run_pilot, "THREE", hashlib.sha256(approved).hexdigest()):
            source = Path(root) / "fixture.js"
            for raw in (approved, approved.replace(b"\n", b"\r\n")):
                source.write_bytes(raw)
                self.assertEqual(run_pilot.verified_three(source), approved)
                self.assertEqual(source.read_bytes(), raw)
            for raw in (b"first\r\nchanged\r\n", b"first\rsecond\r", b"X" * 1_048_577):
                source.write_bytes(raw)
                with self.assertRaises(ValueError):
                    run_pilot.verified_three(source)

    def test_k13_scopes_and_controls(self):
        for matrix in (True, False):
            m = run_pilot.package(matrix)
            self.assertTrue(m["synthetic"])
            self.assertIn("Tools/Tests", m["protected"])
            self.assertTrue(all(c["runner"] != "codex" for c in m["checks"]))
            self.assertEqual(m["units"][-1]["checks"][1:],
                             list(run_pilot.CASES) if matrix else ["WebClean"])
            self.assertEqual(m["checks"][2]["after"], ["Second"])

    def test_assertions_distinguish_state_and_render(self):
        rows = [dict(tick=t, presses=n, x=x, right=False, center=c, pixels=30, ammo=a, shots=3-a)
                for t, n, x, c, a in [(0, 1, -4, 119.5, 2), (9, 2, 0.5, 209.5, 2), (10, 3, 0.5, 209.5, 1)]]
        def misses():
            return [k for k, v in probe.assertions(dict(samples=rows, errors=[])).items() if not v]
        self.assertEqual(misses(), [])
        rows[2].update(ammo=2, shots=1)
        self.assertEqual(misses(), ["accept-t10"])
        rows[2].update(ammo=1, shots=2)
        rows[1].update(center=119.5)
        self.assertEqual(misses(), ["frame-motion"])
        rows[1].update(center=209.5, right=True)
        self.assertEqual(misses(), ["motion-release"])


class FrameEvidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / ("a" * 32)
        self.check = self.root / "WebClean"
        self.check.mkdir(parents=True)

        def write(name, content):
            (self.check / name).write_bytes(content)
            return hashlib.sha256(content).hexdigest()

        # These arbitrary bytes test the file chain only. The real pilot decodes PNGs.
        samples = [dict(frame=f, sha256=write(f + ".png", f.encode())) for f in ("t0", "t9", "t10")]
        trace = write("trace.json", json.dumps(dict(samples=samples)).encode())
        files = dict(stdout=write("stdout", ("{}\ntrace-sha256 " + trace + "\n").encode()),
                     stderr=write("stderr", b""), result=write("result", b"{}"))
        self.receipt = dict(run=self.root.name, results=[dict(id="WebClean", status="PASS")],
                            artifacts=[dict(path=f"runs/{self.root.name}/WebClean/{k}", sha256=v)
                                       for k, v in files.items()])
        self.record()

    def record(self):
        (self.root / "receipt.json").write_text(json.dumps(self.receipt), encoding="utf-8")

    def test_substitution_and_deletion_on_copies(self):
        run_pilot.check_frames(self.root, "WebClean")
        self.assertEqual((self.check / "t10.png").read_bytes(), b"t10")

    def test_altered_files_extra_paths_and_untrusted_names(self):
        for name in ("trace.json", "stdout", "stderr", "result", "t9.png", "extra.png"):
            with self.subTest(file=name):
                path = self.check / name
                before = path.read_bytes() if path.exists() else None
                path.write_bytes(b"wrong")
                with self.assertRaises(ValueError):
                    audit.audit(self.root, "WebClean")
                if before is None:
                    path.unlink()
                else:
                    path.write_bytes(before)
        with self.assertRaises(ValueError):
            audit.audit(self.root, "../WebClean")

    def test_receipt_identity_and_membership(self):
        for mutate in ("stale", "missing", "duplicate", "blocked"):
            with self.subTest(case=mutate):
                before = json.dumps(self.receipt)
                if mutate == "stale":
                    self.receipt["run"] = "b" * 32
                if mutate == "missing":
                    self.receipt["artifacts"].pop()
                if mutate == "duplicate":
                    self.receipt["artifacts"].append(self.receipt["artifacts"][0])
                if mutate == "blocked":
                    self.receipt["results"][0]["status"] = "BLOCKED"
                self.record()
                with self.assertRaises(ValueError):
                    audit.audit(self.root, "WebClean")
                self.receipt = json.loads(before)
