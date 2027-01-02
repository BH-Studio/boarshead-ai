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
        self.assertEqual(g.s["phase"], "READY_FOR_HUMAN_REVIEW")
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
        g.bh("auto", "--review", bad=True)
        g.bh("configure-limits", "--mode", "release", "--apply", bad=True)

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
