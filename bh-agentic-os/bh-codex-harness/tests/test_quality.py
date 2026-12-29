"""Offline test-planning and review checks. No CLI account, browser or network needed."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import bh
import common
import runners
import testplan


class TestDesign(unittest.TestCase):
    def setUp(self):
        self.m = lab.read(lab.LAB / "package.json")

    def test_tick_gap_is_local_to_the_criterion(self):
        self.m["criteria"][0]["expected"] = "Available at tick 10."
        self.m["checks"][0]["expect"] = ["denied-t9", "allowed-t11"]
        self.m["checks"][1]["expect"] = ["other-t10"]
        def hints():
            return testplan.build(self.m)["criteria"][0]["boundaries"]
        self.assertEqual(hints(), [dict(tick=10, samples=[9, 10, 11], unlabeled=[10])])
        self.m["checks"][0]["expect"].append("start-tick-10")
        self.assertEqual(hints()[0]["unlabeled"], [])
        self.m["criteria"][0]["expected"] = "Available after 0 ticks."
        self.assertEqual(hints()[0]["samples"], [0, 1])

    def test_default_route_and_risk_questions(self):
        report = testplan.build(self.m)
        self.assertEqual(report["defaults"], dict(mode="standard", review="advisory", reasons=[]))
        self.assertIn("receiving module", str(report["focus"]))
        self.assertNotIn("duplicate delivery", str(report["focus"]))
        self.m["units"][0]["paths"] = ["Modules/Actions/Session.cpp"]
        strict = testplan.build(self.m)
        self.assertEqual(strict["defaults"]["review"], "independent")
        self.assertIn("sensitive path", strict["defaults"]["reasons"])
        self.assertIn("duplicate delivery", str(strict["focus"]))
        self.m["profile"] = "release"
        self.assertIn("rollback", str(testplan.build(self.m)["focus"]))

    def test_planning_invokes_no_tool_or_lock(self):
        cfg = dict(project="Lab", synthetic=True, targets=["native"], protected=[], review="advisory")
        with patch.object(bh, "project", return_value=cfg), patch.object(bh, "lock") as lock, \
                patch.object(runners, "launch") as launch, patch("subprocess.Popen") as process, \
                contextlib.redirect_stdout(io.StringIO()) as out:
            bh.main(["test-plan", str(lab.LAB / "package.json"), "--json"])
        lock.assert_not_called()
        process.assert_not_called()
        launch.assert_not_called()
        self.assertEqual(json.loads(out.getvalue())["package_sha256"], common.digest(self.m))

    def test_verdict_questions_stay_out_of_worker_context(self):
        self.m["risks"] = ["Private control sentinel"]
        folders = tempfile.TemporaryDirectory()
        self.addCleanup(folders.cleanup)
        role_prompts = {}

        def capture(item, args, folder, seconds, prompt):
            mode = args[args.index("--sandbox") + 1]
            role_prompts[mode] = prompt
            result = (dict(verdict="PASS", findings=[], criteria=["Neutral", "Specific", "Inspect"],
                           evidence=["Specification checked", "Quality checked"]) if mode == "read-only"
                      else dict(outcome="IMPLEMENTED", summary="No action", limitations=[]))
            lab.write(folder / "response.json", result)
            return 0

        with patch.object(runners, "bindings", return_value={"codex": dict(args=[])}), \
                patch.object(runners, "safe", side_effect=lambda path: path), \
                patch.object(runners, "launch", side_effect=capture) as launch:
            for role in ("worker", "verdict"):
                runners.agent(role, self.m, {}, {}, 10, folder=Path(folders.name) / role)
        self.assertEqual(launch.call_count, 2)
        for phrase in ("specification compliance", "implementation quality", "wrong behavior"):
            self.assertIn(phrase, role_prompts["read-only"])
            self.assertNotIn(phrase, role_prompts["workspace-write"])
        self.assertNotIn("Private control sentinel", str(role_prompts))


class InstalledTestPlan(unittest.TestCase):
    def setUp(self):
        self.game = lab.Harness()
        self.addCleanup(self.game.doCleanups)
        self.game.setUp()
        self.game.installed()

    def test_trace_and_prerequisite_closure_without_state(self):
        g = self.game
        g.m["checks"].append(dict(g.m["checks"][1], id="Third", after=["Second"]))
        g.m["units"][0]["checks"].append("Second")
        g.m["units"][1]["checks"] = ["Third"]
        g.m["blockers"] = ["Design pending"]
        lab.write(g.pkg, g.m)
        before = sorted(g.root.rglob("*"))
        out = g.bh("test-plan", g.pkg, "--json")
        self.assertEqual(g.bh("test-plan", g.pkg, "--json"), out)
        report = json.loads(out)
        self.assertEqual(report["blockers"], g.m["blockers"])
        self.assertEqual(report["criteria"][1]["units"], ["U1", "U2"])
        self.assertEqual(report["criteria"][2]["checks"], [])
        self.assertEqual(report["units"][1]["assigned"], ["Third"])
        self.assertEqual(report["units"][1]["effective"], ["First", "Second", "Third"])
        self.assertEqual(report["final_checks"], ["First", "Second", "Third"])
        self.assertIn("Producer observation required", g.bh("test-plan", g.pkg))
        self.assertEqual(sorted(g.root.rglob("*")), before)

    def test_same_validator_rejects_invalid_input(self):
        g = self.game
        for mutate in ("dup", "dependency", "project"):
            with self.subTest(mutate=mutate):
                package = lab.read(lab.LAB / "package.json")
                if mutate == "dup":
                    g.pkg.write_text('{"id":"A","id":"B"}')
                else:
                    if mutate == "dependency":
                        package["checks"][0]["after"] = ["Second"]
                    else:
                        package["project"] = "Another"
                    lab.write(g.pkg, package)
                self.assertEqual(g.bh("validate", g.pkg, bad=True),
                                 g.bh("test-plan", g.pkg, "--json", bad=True))
