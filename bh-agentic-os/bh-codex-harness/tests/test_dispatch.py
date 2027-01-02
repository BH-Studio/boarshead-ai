"""End-to-end producer decisions in disposable checkouts. No credentials, hosted models or network."""
import json
import shutil
import sys
import unittest

import test_harness as lab


class Dispatch(unittest.TestCase):
    def setUp(self):
        g = self.g = lab.Harness()
        self.addCleanup(g.doCleanups)
        g.setUp()
        g.installed()
        g.m["protected"].append("Tests/Approved")
        lab.write(g.pkg, g.m)
        self.asset = "Tests/Approved/controls.txt"
        path = g.tmp / self.asset
        path.parent.mkdir(parents=True)
        path.write_bytes(b"protected control\n")
        shutil.copy(lab.LAB / "probe.py", g.root / "probe.py")
        for runner, key in [("ReadMarker", "first"), ("ReadPolicy", "second")]:
            g.bh("bind", runner, sys.executable, "--input", "probe.py", "--", "-B", "probe.py", key)
        g.bh("bind", "codex", sys.executable, "--timeout", "2700", "--", "-B",
             lab.DIST / "tests/simulated_agent.py", "issue")
        g.commit()

    def preview(self, scope="execute", key="Flight01", *extra):
        g = self.g
        result = json.loads(g.bh("handoff", g.pkg, "--scope", scope, "--decision", key,
                                 "--asset", self.asset, *extra))
        self.packet = g.root / result["handoff"]
        self.run_args = ["run", "--handoff", self.packet, "--approved", result["digest"]]
        return result

    def test_one_decision_repair_and_duplicate(self):
        g = self.g
        preview = self.preview()
        self.assertEqual(preview["execution"]["max_calls"], 9)
        self.assertFalse((g.root / lab.PACK).exists())
        g.bh(*self.run_args)
        self.assertEqual(g.s["phase"], "ENGINEERING_COMPLETE")
        self.assertEqual(g.git("rev-list", "--count", "HEAD"), "2")
        self.assertEqual(g.git("show", "HEAD:" + self.asset), "protected control")
        self.assertEqual(g.data["plan"]["authorization"]["handoff"], preview["digest"])
        self.assertEqual([x["verdict"]["verdict"] for x in g.data["reviews"]], ["ISSUES", "PASS"])
        self.assertEqual(len(g.data["calls"]), 6)
        self.assertFalse(g.s["acceptance"])
        before = g.data
        g.bh(*self.run_args)
        self.assertEqual(before, g.data)
        self.assertEqual(g.git("rev-list", "--count", "HEAD"), "2")
        self.assertTrue(json.loads(g.bh("progress"))["returned"])
        g.bh("check")
        g.bh("return")
        self.assertEqual(before, g.data)
        g.bh("auto", "--review", bad=True)
        g.bh("configure-limits", "--mode", "release", "--apply", bad=True)

    def scenario(self, name):
        self.g.bh("bind", "codex", sys.executable, "--timeout", "2700", "--", "-B",
                  lab.DIST / "tests/simulated_agent.py", name)
        lab.write(self.g.pkg, self.g.m)
        self.preview()

    def held(self):
        g = self.g
        self.assertIn("Material design decisions pending", g.bh(*self.run_args, bad=True))
        self.assertEqual(g.s["phase"], "BLOCKED")
        self.assertFalse(g.s["acceptance"])
        self.assertFalse(g.data.get("returned"))
        self.assertTrue(g.data.get("held_return"))
        before = g.data
        g.bh(*self.run_args, bad=True)
        g.bh("return")
        self.assertEqual(before, g.data)
        files = list(g.root.glob("Docs/BH/Implementation/**/design-holds.json"))
        self.assertEqual(len(files), 1)
        return lab.read(files[0])

    def test_mixed_review_corrects_ordinary_issues_before_single_report(self):
        self.scenario("mixed")
        result = self.held()
        self.assertEqual([row["id"] for row in result["design_holds"]], ["D1"])
        self.assertEqual(len(result["corrections"]), 2)
        self.assertEqual(len(result["verification"]), 6)
        self.assertEqual([x["verdict"]["verdict"] for x in self.g.data["reviews"]], ["ISSUES", "PASS"])
        self.assertFalse(self.g.data.get("returned"))

    def test_design_only_does_not_spend_a_repair(self):
        self.scenario("design")
        self.assertEqual(self.held()["design_holds"][0]["source"], "review")
        self.assertEqual(len(self.g.data["calls"]), 3)

    def test_dependent_work_waits_for_design(self):
        self.scenario("unit-hold")
        self.assertEqual(self.held()["deferred_units"], ["U1", "U2"])
        self.assertEqual(len(self.g.data["calls"]), 1)
        self.assertFalse((self.g.root / "Game/Policy/marker.txt").exists())

    def test_independent_unit_finishes_after_design_conflict(self):
        g = self.g
        g.m["units"][1].update(after=[], modules=["Policy"])
        g.m["placements"][1]["module"]["depends"] = []
        g.m["checks"][1]["after"] = []
        self.scenario("unit-hold")
        result = self.held()
        self.assertEqual(result["deferred_units"], ["U1"])
        self.assertEqual(result["verification"][0]["checks"], [dict(id="Second", status="PASS", count=1)])
        self.assertEqual(len(g.data["calls"]), 2)
        self.assertEqual((g.root / "Game/Policy/marker.txt").read_text(), "title")

    def test_operational_block_is_not_a_design_decision(self):
        self.scenario("operational")
        self.g.bh(*self.run_args, bad=True)
        self.assertEqual(self.g.s["phase"], "BLOCKED")
        self.assertFalse(self.g.data.get("design_holds"))
        self.assertFalse(self.g.data.get("held_return"))
        self.assertFalse(self.g.data.get("returned"))
        self.g.bh(*self.run_args, bad=True)
        self.assertEqual(len(self.g.data["calls"]), 1)

    def test_additive_regression_exercised_by_pinned_runner(self):
        # The worker may add data cases and change the rule, never the pinned runner or original assertion.
        g = self.g
        g.m["units"][1]["paths"] += ["Game/Policy/rule.json", "Game/Policy/Tests"]
        g.m["units"][1]["task"] += " Trim policy names and exercise extra cases under Tests."
        runner = g.root / "regression_probe.py"
        runner.write_text("""import os, json
from pathlib import Path
base = Path('Game/Policy')
trim = json.loads((base / 'rule.json').read_bytes())['trim']
def case(name, ok):
    result = '' if ok else '<failure/>'
    return f'<testcase name="{name}">{result}</testcase>'
body = case('PolicyMarker', (base / 'marker.txt').read_text().strip() == 'title')
for path in (base / 'Tests').glob('*.json'):
    row = json.loads(path.read_bytes())
    actual = row['input'].strip() if trim else row['input']
    body += case(path.stem, actual == row['expected'])
Path(os.environ['BH_RESULT']).write_text('<testsuite>' + body + '</testsuite>')
""", encoding="utf8")
        original = runner.read_bytes()
        g.m["protected"].append("regression_probe.py")
        g.bh("bind", "ReadPolicy", sys.executable, "--input", runner.name, "--", "-B", runner.name)
        g.commit()
        self.scenario("coverage")
        g.bh(*self.run_args)
        self.assertEqual(g.s["phase"], "ENGINEERING_COMPLETE")
        self.assertEqual(runner.read_bytes(), original)
        self.assertTrue((g.root / "Game/Policy/Tests/regression.json").is_file())
        self.assertEqual([r["results"][-1]["count"] for r in g.data["evidence"] if
                          len(r["results"]) == 2], [1, 1, 2, 2])
        self.assertFalse(g.s["acceptance"])
        g.bh("archive")
        self.assertFalse((g.root / ".bh/runtime/active.json").exists())
        self.assertIn("Previously launched", g.bh(*self.run_args))

    def test_next_approved_handoff_archives_a_reconciled_closed_run(self):
        g = self.g
        self.scenario("normal")
        g.bh(*self.run_args)
        commit = g.commit()
        g.bh("reconcile", "--commit", commit)
        g.m["revision"] = 2
        lab.write(g.pkg, g.m)
        self.preview("publish", "RevisionTwo")
        self.assertEqual(g.s["phase"], "ENGINEERING_COMPLETE")
        g.bh(*self.run_args)
        self.assertFalse((g.root / ".bh/runtime/active.json").exists())
        self.assertEqual(len(list(g.root.glob(".bh/runtime/archive/*.json"))), 1)

    def test_explicit_scopes_and_reuse(self):
        g = self.g
        self.preview("prepare", "draft")
        g.bh(*self.run_args)
        self.assertFalse((g.root / lab.PACK).exists())
        self.preview("publish", "transfer")
        g.bh(*self.run_args)
        self.assertEqual(g.git("status", "--porcelain"), "")
        self.assertTrue((g.root / lab.PACK).exists())
        g.bh(*self.run_args)
        self.preview("publish", "existing")
        g.bh(*self.run_args)
        self.assertFalse((g.root / ".bh/runtime/active.json").exists())
        self.assertEqual(g.git("rev-list", "--count", "HEAD"), "2")

    def test_limits_digest_scope_branch_and_dirty_checkout(self):
        g = self.g
        for flag in [[], ["--apply"]]:
            result = json.loads(g.bh("configure-limits", "--mode", "enhanced", *flag))
            self.assertEqual(result["proposed"]["agent_seconds"], 2700)
        g.commit()
        initial = self.preview("publish")
        g.bh(*self.run_args[:-1], "0" * 64, bad=True)
        g.git("checkout", "-q", "-b", "another")
        g.bh(*self.run_args, bad=True)
        g.git("checkout", "-q", "lab")
        doc = lab.read(self.packet)
        lab.write(self.packet, dict(doc, scope="execute"))
        g.bh(*self.run_args, bad=True)
        lab.write(self.packet, doc)
        (g.root / "unrelated").write_text("preserve")
        g.bh(*self.run_args, bad=True)
        self.assertEqual(g.git("rev-parse", "HEAD"), initial["base"])
        self.assertFalse((g.root / lab.PACK).exists())

    def test_unsafe_input_and_collision(self):
        g = self.g
        for asset in ("../probe.py", "Tools/BH/dispatch.py", "Tests/Approved/../control", "probe.py"):
            g.bh("handoff", g.pkg, "--scope", "publish", "--decision", "Bad", "--asset", asset, bad=True)
        self.preview("publish")
        g.bh("handoff", g.pkg, "--scope", "publish", "--decision", "Flight01", bad=True)
        path = g.root / self.asset
        path.parent.mkdir(parents=True)
        path.write_text("local edits")
        g.bh(*self.run_args, bad=True)
        self.assertEqual(path.read_text(), "local edits")

    def test_interrupted_after_push_reuses_exact_remote(self):
        # A private ref stands in for the hosting service. Only transport is substituted.
        # Simulate the first response getting lost AFTER the remote accepted the commit.
        g = self.g
        helper = g.tmp / "private_remote.py"
        helper.write_text("""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path('Tools/BH').resolve()))
import bh, dispatch, workflow
from common import Stop, git, head
def remote(cfg, branch):
    return git('rev-parse', 'refs/bh-test/remote')
def publish(cfg, branch, commit, expected):
    assert head() == commit
    git('update-ref', 'refs/bh-test/remote', commit, expected)
    raise Stop('simulated transport interruption after publication')
dispatch.repository = lambda cfg: 'Fixture/Repo'
dispatch.identity.preflight = lambda *a: {}
dispatch.publish = publish
workflow.remote_head = remote
try:
    bh.main(sys.argv[1:])
except Stop as exc:
    print('STOP', exc)
    sys.exit(2)
""", encoding="utf8")
        cfg = g.root / ".bh/project.json"
        lab.write(cfg, dict(lab.read(cfg), synthetic=False))
        lab.write(g.pkg, dict(g.m, synthetic=False))
        base = g.commit()
        g.git("update-ref", "refs/bh-test/remote", base)
        preview = json.loads(g.call(*lab.PY, helper, "handoff", g.pkg, "--scope", "publish",
                                    "--decision", "PublishOnce", "--asset", self.asset))
        args = [*lab.PY, helper, "run", "--handoff", preview["handoff"], "--approved", preview["digest"]]
        self.assertIn("simulated transport interruption", g.call(*args, bad=True))
        commit = g.git("rev-parse", "refs/bh-test/remote")
        self.assertNotEqual(commit, base)
        g.call(*args)
        self.assertEqual(g.git("rev-parse", "HEAD"), commit)
        self.assertFalse((g.root / ".bh/runtime/active.json").exists())
