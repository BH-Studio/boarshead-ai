"""Disposable coordinator exercises. No real accounts or game checkouts."""
import json
import sys
import unittest

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import independent
from common import Stop
sys.path.pop(0)

BOOT = """
import sys
from pathlib import Path
sys.path.insert(0,"Tools/BH")
from common import lock, now, project, read, head, Stop
from workflow import prepare, Session, ACTIVE
import efficiency
import allowance
with lock():
    try:
        if ACTIVE.exists():
            run = Session()
        else:
            package = Path("Docs/BH/Milestones/M01/r1/package.json")
            cfg = project()
            policy = efficiency.autonomous(read(package),cfg["limits"],mode="enhanced",
                                           max_calls=int(sys.argv[2]) or None,binding_timeout=180)
            auth = dict(decision="Fixture",by="FixtureProducer",source="fixture-only",
                        at=now(),handoff="a"*64,publication=head(),reviewer=sys.argv[1])
            run = prepare(cfg,package,execution=policy,authorization=auth)
            run.approve(run.s["plan"],auth["by"],auth["source"])
        if sys.argv[3] == "reserve":
            allowance.check = lambda *args,**kwargs: dict(status="pause",remaining=4,reset=1,
                                                          pause=True,reason="weekly reserve")
        if sys.argv[3] == "pending":
            run.begin()
            run.data["calls"].append(dict(id="a"*32,role="worker",unit="U1",status="pending",usage=None))
            run.persist()
        run.run_autonomous()
    except Stop as e:
        print("STOP",e)
        sys.exit(2)
"""


class Autonomous(unittest.TestCase):
    def fixture(self, scenario="normal"):
        g = lab.Harness()
        self.addCleanup(g.doCleanups)
        g.setUp()
        g.m["review"] = "independent"
        g.configure()
        g.bh("bind", "codex", sys.executable, "--", "-B", lab.DIST / "tests/simulated_agent.py", scenario)
        return g

    def execute(self, g, reviewer="isolated", cap=0, mode="normal", bad=False):
        return g.call(*lab.PY, "-c", BOOT, reviewer, cap, mode, bad=bad)

    def test_review_correction_fresh_proof_and_return(self):
        g = self.fixture("issue")
        self.assertIn("Engineering verified", self.execute(g))
        d = g.data
        self.assertEqual(g.s["phase"], "ENGINEERING_COMPLETE")
        self.assertFalse(g.s["acceptance"])
        self.assertEqual(len(d["reviews"]), 2)
        first, final = d["reviews"]
        self.assertEqual(len(first["units"]), 5)
        self.assertEqual(len(final["assessment"]["resolved"]), 5)
        self.assertNotEqual(first["receipt"], final["receipt"])
        self.assertNotEqual(first["provenance"]["candidate"], final["provenance"]["candidate"])
        self.assertEqual([c["effort"] for c in d["calls"]], ["high", "high"] + ["xhigh"]*4)
        self.assertEqual(len({c["proof"]["session"] for c in d["calls"]}), 6)
        self.assertEqual(len(d["allowance"]), 6)
        self.assertEqual(len(d["evidence"]), 6)
        self.assertTrue(json.loads(g.bh("progress"))["returned"])
        self.assertIn("HUMAN_PENDING", next(g.root.glob("Docs/BH/Implementation/**/RETURN.md")).read_text())
        self.execute(g)
        self.assertEqual(g.data["calls"], d["calls"])
        pointer = next(g.root.glob("Docs/BH/State/**/latest.json"))
        commit = g.commit()
        g.bh("inspect-return", pointer.relative_to(g.root).as_posix(), "--commit", commit)

    def test_reserve_recovery_and_review_capacity(self):
        g = self.fixture("issue")
        self.assertIn("weekly reserve", self.execute(g, cap=5, mode="reserve", bad=True))
        self.assertEqual((g.s["phase"], len(g.data["calls"])), ("PAUSED", 0))
        self.assertFalse(g.data["started"])
        self.assertIn("reserve review", self.execute(g, bad=True))
        started = g.data["started"]
        self.assertTrue(started)
        self.execute(g, bad=True)
        self.assertEqual((g.s["phase"], len(g.data["calls"])), ("PAUSED", 3))
        self.assertEqual(g.data["started"], started)
        self.assertFalse(g.s["review"])
        self.assertFalse(g.s["receipt"])

    def test_reused_session_rejected(self):
        g = self.fixture("reused")
        self.assertIn("reused Codex session", self.execute(g, bad=True))
        self.assertEqual(g.s["phase"], "BLOCKED")
        self.assertTrue(g.s["receipt"])
        self.assertFalse(g.s["review"])
        self.assertEqual(g.data["calls"][-1]["status"], "failed")

    def test_external_assessment_is_a_separate_gate(self):
        g = self.fixture("external")
        self.assertIn("External assessment required", self.execute(g, "external", bad=True))
        self.assertEqual(g.s["phase"], "REVIEW")
        self.assertEqual(len(g.data["calls"]), 2)
        g.bh("review", lab.LAB / "verdict.json", "--candidate", g.s["candidate"], *lab.WHO, bad=True)
        g.bh("review", lab.LAB / "verdict.json", "--candidate", g.s["candidate"], *lab.WHO, "--independent")
        self.assertIn("Engineering verified", self.execute(g))
        self.assertEqual(len(g.data["calls"]), 2)

    def test_conditional_escalation_needs_reproduced_integration_failure(self):
        g = self.fixture("escalate")
        self.execute(g)
        self.assertEqual(g.s["phase"], "ENGINEERING_COMPLETE")
        self.assertEqual(g.s["failures"], 2)
        raised = [c for c in g.data["calls"] if c["escalated"]]
        self.assertEqual([(c["unit"], c["effort"]) for c in raised], [("U2", "max")])
        self.assertEqual(sum(r["results"][-1]["status"] == "FAIL" for r in g.data["evidence"]), 2)

    def test_pending_spend_survives_retry(self):
        g = self.fixture()
        for mode in ("pending", "normal"):
            self.assertIn("interrupted launch", self.execute(g, mode=mode, bad=True))
            self.assertEqual(len(g.data["calls"]), 1)
            self.assertEqual(json.loads(g.bh("progress"))["usage"]["pending"], 1)


class Assessment(unittest.TestCase):
    def test_missing_proof_and_out_of_scope_rejected(self):
        package = lab.read(lab.LAB / "package.json")
        path = "Modules/Actions/marker.txt"
        result = dict(verdict="PASS", design_changes=[], criteria=["Neutral", "Specific", "Inspect"], human_pending=["Inspect"],
                      specification="Measured", quality="Checked", findings=[],
                      resolved=[dict(id="A", evidence="Verified")])
        independent.assess(result, package, {"A"}, [path])
        for change in (dict(resolved=[]), dict(human_pending=[]), dict(quality=""), dict(criteria=["Neutral"]),
                       dict(approval=True), dict(verdict="ISSUES"), dict(verdict="ISSUES", findings=[
                           dict(id="B", criterion="Quality", path="probe.py", detail="Defect", reproducer="Case")])):
            with self.subTest(change=change), self.assertRaises(Stop):
                independent.assess(dict(result, **change), package, {"A"}, [path])

    def test_tools_are_disallowed_in_isolated_review(self):
        from unittest.mock import patch
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp, patch("independent.safe", side_effect=lambda p: p), \
                patch("evidence.safe", side_effect=lambda p: p):
            folder = Path(tmp)
            lab.write(folder / "response.json", {"verdict": "PASS"})
            events = [dict(type="thread.started", thread_id="unique"), dict(type="turn.started"),
                      dict(type="item.completed", item=dict(type="mcp_tool_call")), dict(type="turn.completed")]
            (folder / "stdout").write_text("\n".join(map(json.dumps, events)))
            with self.assertRaisesRegex(Stop, "reviewer used tools"):
                independent.log_proof(folder, True)
