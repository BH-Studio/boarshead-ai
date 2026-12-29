"""Installed policy rehearsal. No services, images, external packages or inference."""
import json
import shutil
import sys
import unittest

import test_harness as lab

SEC = lab.DIST / "examples/security"
TARGET = "Tools/Tests/Security/"


class SecurityFlow(unittest.TestCase):
    def setUp(self):
        t = self.t = lab.Harness()
        self.addCleanup(t.doCleanups)
        t.setUp()
        t.m = lab.read(SEC / "package.json")
        t.configure()
        root = t.root / TARGET
        root.mkdir(parents=True)
        for name in ("policy.json", "authority.py", "requirements.txt", "Dockerfile"):
            shutil.copyfile(SEC / name, root / name)
        self.requirement = root / "requirements.txt"
        script = TARGET + "authority.py"
        t.bh("bind", "Authority", sys.executable, "--input", script, "--", "-B", script)
        t.bh("bind", "SecurityPolicy", sys.executable, "--input", "Tools/BH/security.py",
             "--input", TARGET + "policy.json", "--", "-B", "Tools/BH/security.py")

    def exercise(self, *, bad):
        t = self.t
        t.commit()
        t.bh("plan", lab.PACK)
        t.bh("approve", "--plan", t.s["plan"], *lab.WHO)
        t.bh("begin")
        t.marker()
        t.bh("verify")
        t.marker(True)
        message = t.bh("verify", bad=bad)
        receipt = t.data["evidence"][-1]
        self.assertEqual(receipt["results"][-2]["observed"], ["cross-account-denied", "durable-once"])
        self.assertEqual(receipt["results"][-1]["status"], "FAIL" if bad else "PASS")
        self.assertEqual(t.data["calls"], [])
        return message, receipt

    def test_read_only_inspection_and_missing_pin(self):
        t = self.t
        t.commit()
        before = t.git("status", "--porcelain", "--ignored")
        report = json.loads(t.bh("security", lab.PACK))
        self.assertEqual(len(report["risks"]), 5)
        self.assertEqual(report["required"], ["Authority", "SecurityPolicy"])
        self.assertTrue(report["ready"])
        self.assertEqual(before, t.git("status", "--porcelain", "--ignored"))
        self.assertFalse((t.root / ".bh/runtime/active.json").exists())
        t.bh("bind", "SecurityPolicy", sys.executable, "--", "-B", "Tools/BH/security.py")
        self.assertIn("pin", t.bh("plan", lab.PACK, bad=True))

    def test_denial_retry_policy_failure_and_corrected_closure(self):
        t = self.t
        self.requirement.write_text("ExampleLib>=1.0\n# token='private-lab-marker'\n")
        message, failed = self.exercise(bad=True)
        self.assertIn("native failed DEP-PIN, SECRET-LITERAL", message)
        self.assertNotIn("private-lab-marker", message + json.dumps(failed))
        self.assertEqual(t.s["phase"], "FAILED")
        t.bh("return")
        for path in (t.root / "Docs/BH").rglob("*"):
            if path.is_file():
                self.assertNotIn(b"private-lab-marker", path.read_bytes())
        t.bh("archive", "--cancel", "fixture policy correction")
        # A new producer-approved plan starts from a clean baseline without implementation markers.
        for p in ("Modules/Actions/marker.txt", "Game/Policy/marker.txt"):
            (t.root / p).unlink()
        shutil.copyfile(SEC / "requirements.txt", self.requirement)
        _, fixed = self.exercise(bad=False)
        for key in ("candidate", "plan", "run"):
            self.assertNotEqual(failed[key], fixed[key])
        t.bh("verify")
        self.assertEqual(t.s["phase"], "REVIEW")
        self.assertEqual(t.data["evidence"][-1]["results"][-1]["observed"], ["security-policy-pass"])
        candidate = t.s["candidate"]
        t.bh("review", SEC / "verdict.json", "--candidate", candidate, *lab.WHO, "--independent")
        t.bh("accept", "--candidate", candidate, *lab.WHO, "--observations", lab.LAB / "observations.json")
        self.assertEqual(t.s["phase"], "ACCEPTED")
        t.bh("return")


if __name__ == "__main__":
    unittest.main()
