"""Positive and deliberately invalid evidence, from a local helper and installed CLI."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_harness as lab
sys.path.insert(0, str(lab.DIST / 'project-template/Tools/BH'))
import common
import evidence

SPEC = dict(version=1, target="native", build="ThirdParty/build.dat", files=["trace.json", "private.png"])
NAME = "ThirdParty/scenario.evidence.json"
PROBE = """
from pathlib import Path
import sys, os
sys.path.insert(0, str(Path("Tools/BH").resolve()))
from evidence import write_manifest
folder = Path(os.environ["BH_RUN"])
print("PRIVATE-LOG-SENTINEL")
(folder / "trace.json").write_text("{}")
(folder / "private.png").write_bytes(b"PRIVATE-CAPTURE")
(folder / "result").write_text('<testsuite><testcase name="PolicyMarker"/></testsuite>')
write_manifest(Path("ThirdParty/build.dat"))
"""


class Membership(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.run = self.root / ".bh/runtime"
        for module, name, value in [(common, "ROOT", self.root), (evidence, "ROOT", self.root),
                                    (evidence, "RUN", self.run)]:
            change = patch.object(module, name, value)
            change.start()
            self.addCleanup(change.stop)
        self.work = self.run / "runs" / ("a" * 32) / "Second"
        self.work.mkdir(parents=True)
        self.build = self.root / SPEC["build"]
        self.build.parent.mkdir(parents=True)
        self.build.write_bytes(b"build")
        self.spec = dict(SPEC, build_sha256=common.sha(self.build))
        self.env = evidence.context(self.spec, dict(run="a"*32, candidate="b"*64, plan="c"*64), "Second")
        self.env["BH_RUN"] = str(self.work)
        for f in ("stdout", "stderr", "result", *SPEC["files"]):
            (self.work / f).write_text(f)
        with patch.dict(os.environ, self.env):
            evidence.write_manifest(self.build)
        self.path = self.work / "evidence.json"
        self.document = lab.read(self.path)
        self.assertEqual(len(self.collect()), 6)

    def collect(self):
        return evidence.collect(self.work, {"kind": "junit"}, self.spec, self.env)

    def test_wrong_subject_or_short_duplicate_and_unapproved_manifest(self):
        for field in ("version", "run", "check", "candidate", "plan", "target", "build_sha256"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                lab.write(self.path, dict(self.document, **{field: True if field == "version" else "incorrect"}))
                self.collect()
        files = self.document["files"]
        for invalid in [files[:1], files + files, files[::-1], [dict(name="../x", sha256="a"*64)] + files]:
            with self.subTest(files=invalid), self.assertRaises(ValueError):
                lab.write(self.path, dict(self.document, files=invalid))
                self.collect()
        self.path.write_text('{"run":"stale","run":"new"}')
        with self.assertRaises(ValueError):
            self.collect()

    def test_names_sizes_and_build(self):
        for names in [[], ["log", "Log"], ["../x"], ["sub/x"], ["NUL.txt"], ["x."], ["stdout"],
                      ["evidence.json"], ["C:bad"], ["a"]*65, ["a"*121]]:
            with self.subTest(names=names), self.assertRaises(ValueError):
                lab.write(self.root / NAME, dict(SPEC, files=names))
                evidence.specification(NAME)
        self.build.write_text("wrong build")
        self.path.unlink()
        with patch.dict(os.environ, self.env), self.assertRaisesRegex(ValueError, "wrong build"):
            evidence.write_manifest(self.build)

    def test_exact_directory_and_aggregate_size(self):
        with patch.object(evidence, "SET_LIMIT", 32), self.assertRaises(ValueError):
            self.collect()
        p = self.work / "extra"
        p.mkdir()
        with self.assertRaises(ValueError):
            self.collect()
        p.rmdir()
        p = self.work / "trace.json"
        for size in [0, evidence.FILE_LIMIT + 1]:
            with self.subTest(size=size), self.assertRaises(ValueError):
                with p.open("wb") as f:
                    f.truncate(size)
                self.collect()
        p.unlink()
        with self.assertRaises(ValueError):
            self.collect()

    def test_hard_link_rejected_even_for_direct_output(self):
        os.link(self.work / "stdout", self.root / "linked")
        with self.assertRaises(ValueError):
            self.collect()

    def test_symlink_or_special_file_rejected(self):
        p = self.work / "trace.json"
        p.unlink()
        if hasattr(os, "mkfifo"):
            os.mkfifo(p)
            with self.assertRaises(ValueError):
                self.collect()
            p.unlink()
        try:
            p.symlink_to(self.build)
        except OSError:
            self.skipTest("symlink creation unavailable")
        with self.assertRaises(ValueError):
            self.collect()

    def test_pins_approval_and_target(self):
        lab.write(self.root / NAME, SPEC)
        item = dict(inputs=[dict(path=n, sha256=common.sha(self.root / n)) for n in (NAME, SPEC["build"])])
        files = [NAME, SPEC["build"]]
        m = dict(targets=["native"], units=[])
        evidence.approve(item, m, files, ["ThirdParty"])
        for params in [(dict(m, targets=["web"]), files, ["ThirdParty"]), (m, files[:1], ["ThirdParty"]),
                       (m, files, []), (dict(m, units=[dict(paths=["ThirdParty"])]), files, ["ThirdParty"])]:
            with self.assertRaises(ValueError):
                evidence.approve(item, *params)
        with self.assertRaises(ValueError):
            evidence.inputs([NAME], NAME)
        with self.assertRaises(ValueError):
            evidence.declaration(dict(inputs=item["inputs"][:1]))


class Decisions(unittest.TestCase):
    def prepare(self, script):
        t = lab.Harness()
        self.addCleanup(t.doCleanups)
        t.setUp()
        t.configure()
        lab.write(t.root / NAME, SPEC)
        (t.root / SPEC["build"]).write_bytes(b"fixture")
        (t.root / "ThirdParty/proof.py").write_text(script, encoding="utf8")
        t.bh("bind", "ReadPolicy", sys.executable, "--input", "ThirdParty/proof.py",
             "--evidence", NAME, "--", "-B", "ThirdParty/proof.py")
        t.commit()
        t.bh("plan", lab.PACK)
        t.bh("approve", "--plan", t.s["plan"], *lab.WHO)
        t.bh("begin")
        t.marker()
        t.bh("verify")
        t.marker(True)
        return t

    def test_decision_boundaries_and_redacted_export(self):
        t = self.prepare(PROBE)
        t.bh("verify")
        t.bh("verify")
        receipt = t.data["evidence"][-1]
        self.assertEqual(len(receipt["artifacts"]), 9)
        work = t.root / ".bh/runtime/runs" / receipt["run"] / "Second"
        image = work / "private.png"
        manifest = work / "evidence.json"
        candidate = t.s["candidate"]
        review = ("review", lab.LAB / "verdict.json", "--candidate", candidate, *lab.WHO)
        accept = ("accept", "--candidate", candidate, *lab.WHO, "--observations", lab.LAB / "observations.json")
        for path, data, cmd in [(image, b"substitution", review), (manifest, b'{"files":[]}', ("return",))]:
            raw = path.read_bytes()
            path.write_bytes(data)
            t.bh(*cmd, bad=True)
            self.assertEqual(t.s["phase"], "REVIEW")
            path.write_bytes(raw)
        t.bh(*review)
        original = image.read_bytes()
        image.unlink()
        t.bh(*accept, bad=True)
        image.write_bytes(original)
        (work / "extra").touch()
        t.bh("return", bad=True)
        (work / "extra").unlink()
        t.bh(*accept)
        t.bh("return")
        exported = next(t.root.glob("Docs/BH/Verification/**/" + receipt["run"] + ".json"))
        portable = lab.read(exported)
        self.assertEqual(portable, evidence.portable(receipt))
        for private in ["private.png", "PRIVATE-CAPTURE", "PRIVATE-LOG-SENTINEL"]:
            self.assertNotIn(private, exported.read_text())
        image.write_text("late edit")
        t.bh("return", bad=True)
        t.bh("reconcile", "--commit", t.commit(), bad=True)

    def test_malformed_manifest_stops_infrastructure_repair(self):
        t = self.prepare(PROBE + '\n(folder / "evidence.json").write_text("{}")\n')
        t.bh("verify", bad=True)
        row = t.data["evidence"][-1]["results"][-1]
        self.assertEqual((row["status"], t.s["phase"]), ("ERROR", "BLOCKED"))
        t.bh("repair", bad=True)

    def test_later_check_cannot_overwrite_sibling_evidence(self):
        t = self.prepare(PROBE + '\n(folder.parent / "First/stdout").write_text("changed")\n')
        t.bh("verify", bad=True)
        receipt = t.data["evidence"][-1]
        self.assertEqual([e["status"] for e in receipt["results"]], ["ERROR", "ERROR"])
        self.assertEqual(receipt["artifacts"], [])
        self.assertEqual(t.s["phase"], "BLOCKED")
        t.bh("repair", bad=True)

    def test_unavailable_is_blocked(self):
        t = self.prepare("raise SystemExit(2)")
        t.bh("verify", bad=True)
        self.assertEqual(t.data["evidence"][-1]["results"][-1]["status"], "BLOCKED")
        t.bh("repair", bad=True)


if __name__ == "__main__":
    unittest.main()
