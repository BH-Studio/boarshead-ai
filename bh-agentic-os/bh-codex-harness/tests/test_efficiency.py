"""Offline 1.2 checks with real temporary Git roots and a synthetic CLI."""
import copy
import json
import sys
import unittest
from pathlib import Path
import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import common
import efficiency
import meter
import runners


class Policy(unittest.TestCase):
    def setUp(self):
        self.package = lab.read(lab.LAB / "package.json")

    def test_modes_effort_and_risk(self):
        p = self.package
        self.assertEqual(efficiency.select(p)["mode"], "standard")
        self.assertEqual(efficiency.select(p, mode="economy")["worker"]["effort"], "low")
        p["review"] = "independent"
        self.assertEqual(efficiency.select(p, mode="economy")["review"], "independent")
        p["review"] = "advisory"
        with self.assertRaisesRegex(common.Stop, "release verification"):
            efficiency.select(p, mode="release")
        for name in ("Auth.cpp", "Login.cc", "network/session.cpp", "PersistentInventory.h"):
            p["units"][0]["paths"] = ["Modules/Actions/" + name]
            self.assertEqual(efficiency.select(p)["mode"], "enhanced")
            with self.assertRaisesRegex(common.Stop, "enhanced"):
                efficiency.select(p, mode="economy")
        p["units"][0]["paths"] = ["Modules/Actions/plain.cpp"]
        for layer in ("server", "online", "framework"):
            p["placements"][0]["module"]["layer"] = layer
            self.assertEqual(efficiency.select(p)["review"], "independent")
        p["profile"] = "release"
        self.assertEqual(efficiency.select(p)["mode"], "release")
        with self.assertRaisesRegex(common.Stop, "at least release"):
            efficiency.select(p, mode="enhanced")

    def test_nakama_and_policy_digest(self):
        n = lab.read(lab.DIST / "examples/nakama/package.json")
        policy = efficiency.select(n)
        self.assertIn("Nakama", policy["reasons"])
        self.assertEqual(policy["verdict"]["effort"], "high")
        self.assertEqual(policy["review"], "independent")
        for k, v in dict(max_calls=2, budget_tokens=4, model="model-A", review_model="model-B",
                         effort="high", review_effort="low").items():
            self.assertNotEqual(common.digest(policy), common.digest(efficiency.select(n, **{k: v})))

    def test_reject_bad_options_and_interrupted_launch(self):
        for opts in [dict(budget_tokens=0), dict(max_calls=-1), dict(max_calls=True),
                     dict(model="--other"), dict(review_model="a b"), dict(effort="n/a")]:
            with self.assertRaises(common.Stop):
                efficiency.select(self.package, **opts)
        totals = meter.summary([dict(role="worker", unit="U1", status="pending", usage=None)], None)
        self.assertIn("interrupted", efficiency.blocked(efficiency.select(self.package), totals))

    def test_receipt_is_bounded(self):
        failure = dict(id="One", detail="a" * 900, status="FAIL", observed=["secret-result"])
        receipt = dict(results=[failure] * 500, run="run-id", candidate="x",
                       artifacts=["private-path"] * 300)
        review = dict(verdict=dict(verdict="ISSUES", findings=["x" * 1000] * 30))
        compact = runners.compact_context("head", receipt, review)
        self.assertEqual(compact["failed"], 500)
        self.assertEqual(compact["finding_count"], 30)
        self.assertLess(len(json.dumps(compact)), 2500)
        self.assertNotIn("private-path", str(compact))
        self.assertNotIn("secret-result", str(compact))


class Execution(unittest.TestCase):
    def setUp(self):
        self.game = lab.Harness()
        self.addCleanup(self.game.doCleanups)
        self.game.setUp()

    def start(self, *options, scenario="normal"):
        g = self.game
        g.configure()
        g.bh("bind", "codex", sys.executable, "--", "-B", lab.DIST / "tests/simulated_agent.py", scenario)
        g.bh("plan", lab.PACK, *options)
        g.bh("approve", "--plan", g.s["plan"], *lab.WHO)
        return g

    def report(self, *args):
        return json.loads(self.game.bh("usage", "--json", *args))["plans"][0]

    def test_routes_receipts_acceptance_and_history(self):
        g = self.start("--model", "worker-test", "--review-model", "review-test", "--effort", "low",
                       "--review-effort", "high", "--max-calls", "3", "--budget-tokens", "310",
                       scenario="routing")
        result = g.bh("auto", "--review")
        for threshold in [70, 85, 95]:
            self.assertEqual(result.count(f"WARNING {threshold}%"), 1)
        self.assertEqual(g.s["phase"], "READY_FOR_HUMAN_REVIEW")
        r = self.report()
        self.assertEqual(r["summary"]["total_tokens"], 300)
        self.assertEqual(r["summary"]["cached_input_tokens"], 150)
        self.assertEqual(r["summary"]["reasoning_output_tokens"], 24)
        self.assertEqual(r["summary"]["by_role"]["worker"]["calls"], 2)
        self.assertEqual(r["summary"]["by_unit"]["@review"]["total_tokens"], 100)
        self.assertIsNone(r["tokens_per_accepted_unit"])
        self.assertEqual([x["usage"]["model"] for x in r["invocations"]],
                         ["worker-test", "worker-test", "review-test"])
        self.assertNotIn("unpublished simulator transcript", str(r))
        g.bh("accept", "--candidate", g.s["candidate"], *lab.WHO,
             "--observations", lab.LAB / "observations.json")
        g.bh("return")
        for file in (g.root / "Docs/BH").rglob("*.json"):
            self.assertNotIn("unpublished simulator transcript", file.read_text(encoding="utf8"))
        g.bh("archive")
        archived = self.report("--history")
        self.assertTrue(archived["archived"])
        self.assertEqual(archived["tokens_per_accepted_unit"], 150)
        self.assertIn("no active plan", g.bh("usage", bad=True))

    def test_cap_between_units_survives_pause_manual_finish(self):
        g = self.start("--budget-tokens", "95", "--mode", "economy")
        self.assertIn("token budget reached", g.bh("auto", bad=True))
        self.assertEqual(g.s["unit"], 1)
        g.bh("pause")
        g.bh("resume", *lab.WHO)
        g.bh("auto", bad=True)
        self.assertEqual(self.report()["summary"]["calls"], 1)
        g.marker(True)
        g.bh("verify")
        g.bh("verify")
        self.assertEqual(g.s["phase"], "REVIEW")
        self.assertIn("token budget reached", g.bh("auto", "--review", bad=True))
        g.bh("review", lab.LAB / "verdict.json", "--candidate", g.s["candidate"], *lab.WHO)
        self.assertEqual(g.s["phase"], "READY_FOR_HUMAN_REVIEW")

    def test_retry_reserves_call_before_optional_verdict(self):
        g = self.start("--max-calls", "3", scenario="retry")
        self.assertIn("call limit reached", g.bh("auto", "--review", bad=True))
        self.assertEqual(g.s["phase"], "REVIEW")
        stats = self.report()["summary"]
        self.assertEqual((stats["repairs"], stats["calls"], stats["by_unit"]["U1"]["calls"]), (1, 3, 2))
        self.assertEqual(stats["total_tokens"], 300)
        g.bh("check")

    def test_missing_usage_stops_budgeted_launch(self):
        g = self.start("--budget-tokens", "500", scenario="missing")
        self.assertIn("incomplete token telemetry", g.bh("auto", bad=True))
        stats = self.report()["summary"]
        self.assertEqual(stats["incomplete"], 1)
        self.assertEqual(stats["calls"], 1)
        self.assertEqual(g.s["unit"], 1)

    def test_optional_session_failure_preserves_receipt(self):
        g = self.start(scenario="review-failure")
        self.assertIn("Verification retained", g.bh("auto", "--review", bad=True))
        self.assertEqual(g.s["phase"], "REVIEW")
        self.assertEqual(self.report()["invocations"][-1]["status"], "failed")
        self.assertEqual(self.report()["summary"]["calls"], 3)
        g.bh("check")
        g.bh("review", lab.LAB / "verdict.json", "--candidate", g.s["candidate"], *lab.WHO)

    def test_worker_failure_is_metered_and_blocks(self):
        g = self.start(scenario="failure")
        g.bh("auto", bad=True)
        self.assertEqual(g.s["phase"], "BLOCKED")
        self.assertEqual(self.report()["invocations"][0]["status"], "failed")
        self.assertEqual(self.report()["summary"]["total_tokens"], 100)

    def test_enhanced_review_is_independent_even_for_advisory_package(self):
        g = self.start("--mode", "enhanced")
        g.bh("auto", "--review")
        self.assertEqual(g.s["phase"], "REVIEW")
        args = ("review", lab.LAB / "verdict.json", "--candidate", g.s["candidate"], *lab.WHO)
        g.bh(*args, bad=True)
        g.bh(*args, "--independent")
        self.assertEqual(g.s["phase"], "READY_FOR_HUMAN_REVIEW")

    def test_monitor_only_and_earlier_archives(self):
        g = self.start(scenario="missing")
        g.bh("auto")
        self.assertEqual(g.s["phase"], "REVIEW")
        self.assertEqual(self.report()["summary"]["incomplete"], 2)
        old = copy.deepcopy(g.data)
        del old["plan"]["execution"], old["calls"]
        old["state"]["plan"] = common.digest(old["plan"])
        lab.write(g.root / ".bh/runtime/archive/legacy.json", dict(data=old, sha256=common.digest(old)))
        rows = json.loads(g.bh("usage", "--history", "--json"))["plans"]
        self.assertEqual([r["metered"] for r in rows], [True, False])
