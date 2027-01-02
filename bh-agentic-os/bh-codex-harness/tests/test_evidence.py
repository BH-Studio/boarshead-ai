"""Focused behavioral tests for evidence parsers and ownership decisions."""
import copy
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import common
import rules
import runners


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        self.patch = patch.object(common, "ROOT", self.folder)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        bh = self.folder / ".bh"
        bh.mkdir()
        (bh / "bh.schema.json").write_bytes((DIST / "contracts/bh.schema.json").read_bytes())
        config = patch.object(common, "BH", bh)
        config.start()
        self.addCleanup(config.stop)

    def validate(self, xml):
        (self.folder / "result").write_text(xml, encoding="utf8")
        return runners.extract(dict(kind="junit", minimum=1), self.folder)

    def test_empty_failed_skipped_and_bad_xml(self):
        for raw in ["", "<testsuite/>", "<testsuites/>", "<broken",
                    '<testsuite failures="1"><testcase name="no"/></testsuite>',
                    '<testsuite><testcase name="no"><skipped/></testcase></testsuite>',
                    '<testsuite><testcase name="no"><error/></testcase></testsuite>',
                    '<testsuite><testcase status="notrun" name="no"/></testsuite>',
                    '<!DOCTYPE testsuite><testsuite><testcase name="no"/></testsuite>']:
            with self.subTest(raw=raw), self.assertRaises((ValueError, runners.ET.ParseError)):
                self.validate(raw)

    def test_observation_contract_and_zero_count(self):
        for value in [[], {"observations": []}, {"observations": [""]}, {"observations": ["a", "a"]}]:
            (self.folder / "result").write_text(json.dumps(value))
            with self.assertRaises(ValueError):
                runners.extract(dict(kind="observations", minimum=2), self.folder)

    def test_real_exit_and_prerequisite(self):
        check = dict(id="Run", criterion="Test", runner="Python", expect=["green"],
                     minimum=1, kind="output", after=[])
        for code, expected in [("print('green')", "PASS"), ("print('greenish')", "FAIL"),
                               ("print('green')\nraise SystemExit(1)", "FAIL"),
                               ("import time\ntime.sleep(10)", "ERROR")]:
            runner = dict(exe=sys.executable, sha256=common.sha(Path(sys.executable)),
                          args=["-B", "-c", code], inputs=[], timeout=1)
            work = self.folder / common.digest(code)
            with patch.object(runners, "bindings", return_value={"Python": runner}):
                result = runners.check_one(check, work, {}, time.monotonic() + 10)
                self.assertEqual(result["status"], expected, result)
        check["after"] = ["Other"]
        self.assertEqual(runners.check_one(check, self.folder, {"Other": "FAIL"}, 1)["status"], "BLOCKED")

    def test_junit_measurement_distinct_from_infrastructure(self):
        check = dict(id="Unit", criterion="Test", runner="Python", expect=["Boundary"],
                     minimum=1, kind="junit", after=[])
        for name, body, code, status in [
            ("Boundary", "", 0, "PASS"), ("Boundary", "<failure/>", 0, "FAIL"),
            ("Boundary", "<failure/>", 1, "FAIL"), ("Boundary", "<skipped/>", 0, "ERROR"),
            ("Boundary", "<error/>", 1, "ERROR"), ("Other", "", 0, "ERROR"),
            ("Boundary", "", 1, "ERROR"), ("Boundary", "", 3, "ERROR")]:
            raw = f'<testsuite><testcase name="{name}">{body}</testcase></testsuite>'
            script = ("import os;open(os.environ['BH_RESULT'],'w').write(" + repr(raw) +
                      ");raise SystemExit(" + str(code) + ")")
            item = dict(exe=sys.executable, sha256=common.sha(Path(sys.executable)),
                        args=["-B", "-c", script], inputs=[], timeout=5)
            work = self.folder / common.digest(script)
            row = runners.check_one(check, work, {}, 5, local={"Python": item})
            self.assertEqual(row["status"], status, row)
            if status == "FAIL":
                self.assertEqual(row["observed"], [])
                self.assertIn("local failed Boundary", row["detail"])

    def test_host_paths(self):
        for name in ["../out", "A/../B", "C:/data", "/root", "a:b", "bad.", ".git/config",
                     "COM1", "Dir/PRN.txt", "a\\b", "a//b", "a/ "]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                common.relative(name)


class Placement(unittest.TestCase):
    def setUp(self):
        self.m = common.read(DIST / "examples/lab/package.json")
        self.cfg = dict(project="Lab", synthetic=True, targets=["native"], protected=[], review="advisory")

    def test_promotion_requires_real_consumer_check(self):
        p = self.m["placements"][0]
        old = copy.deepcopy(p["module"])
        old.update(layer="game", version="0.0.1")
        p.update(action="promote")
        with patch.object(rules, "catalog", return_value=[old]):
            with self.assertRaisesRegex(ValueError, "promotion"):
                rules.validate(self.m, self.cfg)
            p["module"]["consumers"].append("SecondTitle")
            p["consumer_check"] = "First"
            self.assertIs(rules.validate(self.m, self.cfg), self.m)

    def test_read_only_reuse(self):
        p = self.m["placements"][0]
        p["action"] = "reuse"
        with patch.object(rules, "catalog", return_value=[p["module"]]):
            with self.assertRaisesRegex(ValueError, "read-only"):
                rules.validate(self.m, self.cfg)

    def test_reference_graph(self):
        self.assertEqual(rules.EDGES["framework"], {"framework"})
        self.assertFalse(rules.EDGES["module"] & {"adapter", "online", "game", "server"})
        self.assertNotIn("adapter", rules.EDGES["server"])
        self.assertNotIn("game", rules.EDGES["online"])


class PublishProtocol(unittest.TestCase):
    def test_transport_contract(self):
        import handoff
        cfg = dict(synthetic=False, remote="origin")
        old, new = "a" * 40, "b" * 40
        with patch.object(handoff, "head", return_value=new), patch.object(handoff, "clean"), \
                patch.object(handoff, "snapshot"), patch.object(handoff, "git", return_value="lab") as git:
            with patch.object(handoff, "remote_head", side_effect=[old, new]):
                handoff.publish(cfg, "lab", new, old)
            git.assert_any_call("merge-base", "--is-ancestor", old, new)
            git.assert_any_call("push", "--no-follow-tags", "--recurse-submodules=no",
                                "origin", new + ":refs/heads/lab")
            with patch.object(handoff, "remote_head", return_value=old):
                with self.assertRaisesRegex(ValueError, "remote moved"):
                    handoff.publish(cfg, "lab", new, "new")
                with self.assertRaisesRegex(ValueError, "not verified"):
                    handoff.publish(cfg, "lab", new, old)


if __name__ == "__main__":
    unittest.main()
