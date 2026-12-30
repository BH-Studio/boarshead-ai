"""Target adapters, deliberately wrong outcomes and an installed evidence round trip."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

import test_harness as lab

spec = importlib.util.spec_from_file_location("target_lab", lab.DIST / "examples/targets/run.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
targets = fixture.targets


class Engine(unittest.TestCase):
    def test_pass_and_named_failure(self):
        for kind in ("unity", "unreal"):
            for failed in (True, False):
                outcome = targets.engine(kind, fixture.engine_data(kind, failed), fixture.CASES)
                self.assertEqual(outcome.failed, ["Flight.Roll"] if failed else [])
                self.assertEqual(outcome.passed, ["Flight.Brake"] if failed else fixture.CASES)

    def test_exact_case_membership(self):
        for kind in ("unity", "unreal"):
            raw = fixture.engine_data(kind)
            for bad in [raw.replace(b"Roll", b"Brake"), raw.replace(b"Roll", b"Slip"), b""]:
                with self.assertRaises(ValueError):
                    targets.engine(kind, bad, fixture.CASES)
            with self.assertRaises(ValueError):
                targets.engine(kind, raw, fixture.CASES[:1])

    def test_nunit_skip_error_and_invalid_totals(self):
        raw = fixture.engine_data("unity")
        for bad in [b"<!DOCTYPE test-run>" + raw, raw.replace(b'passed="2"', b'passed="1"'),
                    raw.replace(b'fullname=', b'runstate="Ignored" fullname='),
                    raw.replace(b'fullname=', b'label="Error" fullname='),
                    raw.replace(b'Passed', b'Inconclusive'), raw.replace(b'Passed', b'Skipped'),
                    raw.replace(b"</test-run>", b"<failure/></test-run>")]:
            with self.assertRaises(ValueError):
                targets.engine("unity", bad, fixture.CASES)

    def test_unreal_ambiguous_and_skipped(self):
        raw = fixture.engine_data("unreal")
        for bad in [raw.replace(b'"Success"', b'"NotRun"'), raw.replace(b'"errors": 0', b'"errors": 1'),
                    raw.replace(b'"warnings": 0', b'"warnings": 1'),
                    raw.replace(b'"failed": 0', b'"failed": 2, "failed": 0'),
                    raw.replace(b'"inProcess": 0', b'"inProcess": false')]:
            with self.assertRaises(ValueError):
                targets.engine("unreal", bad, fixture.CASES)

    def test_pie_all_six_axes_both_signs_hud_and_quality(self):
        profile = fixture.flight()
        self.assertEqual(len(targets.pie(profile, fixture.QUALITY).passed), 14)
        profile["samples"][0]["delta"] *= -1
        profile.update(hud_activated=False, active_quality={})
        self.assertEqual(targets.pie(profile, fixture.QUALITY).failed, ["forward.-1", "hud", "quality"])

    def test_pie_discontinuity_and_indirect_click(self):
        for change in [dict(epoch_after=2), dict(warped=True), dict(end_us=0), dict(delta=float("nan")),
                       dict(axis="pitch")]:
            profile = fixture.flight()
            profile["samples"][0].update(change)
            with self.assertRaises(ValueError):
                targets.pie(profile, fixture.QUALITY)
        with self.assertRaises(ValueError):
            targets.pie(dict(fixture.flight(), click_source="programmatic"), fixture.QUALITY)


class Multiplayer(unittest.TestCase):
    def test_roster_and_duplicate_retry(self):
        for n in (2, 4, 5, 20):
            a = targets.authority(*fixture.exchange(n))
            self.assertEqual(a.metrics, dict(simulated=n, headless=0, rendered=0))
            self.assertEqual(a.failed, [])
            self.assertIn("one-damage", targets.authority(*fixture.exchange(n, broken=True)).failed)

    def test_reconnect_and_match_integrity(self):
        data, *args = fixture.exchange(2)
        for update in [dict(match="other"), dict(reconnected="s0"), dict(closed=False),
                       dict(command="other"), dict(peers={}), dict(snapshots={}), dict(sessions={})]:
            with self.assertRaises(ValueError):
                targets.authority(dict(data, **update), *args)
        data["events"][3]["command"] = "other"
        with self.assertRaises(ValueError):
            targets.authority(data, *args)

    def test_remote_observation_and_convergence_required(self):
        data, *args = fixture.exchange(5)
        data["events"][1]["source"] = "client"
        self.assertIn("one-damage", targets.authority(data, *args).failed)
        data["events"][1]["source"] = "server"
        data["events"][2]["peer"] = "pilot0"
        data["snapshots"]["pilot4"] = 100
        outcome = targets.authority(data, *args)
        self.assertIn("shot-correlated", outcome.failed)
        self.assertIn("convergence", outcome.failed)


class Performance(unittest.TestCase):
    def test_warmup_and_nearest_rank(self):
        data, profile, limits = fixture.workload("load")
        self.assertEqual(profile["workload"], "snapshot-20")
        for i, row in enumerate(data["samples"]):
            row["frame_us"] = 99999 if i < 5 else (i - 4) * 100
        result = targets.performance(data, profile, limits)
        self.assertEqual(result.status, "PASS")
        self.assertEqual([result.metrics[f"frame_us_p{p}"] for p in (50, 95, 99)], [5000, 9500, 9900])
        self.assertEqual(targets.performance(data, profile, dict(limits, frame_us_p95=9499)).failed,
                         ["frame_us_p95"])

    def test_recovery_and_clean_separation(self):
        data, profile, limits = fixture.workload("impairment")
        self.assertEqual(targets.performance(data, profile, limits).metrics["recovery_ticks"], 1)
        data["samples"][-1]["divergence"] = 1
        self.assertEqual(targets.performance(data, profile, limits).failed, ["recovery_ticks", "recovered"])
        with self.assertRaises(ValueError):
            targets.performance(dict(data, impaired_indices=[]), profile, limits)
        data, profile, limits = fixture.workload("load")
        with self.assertRaises(ValueError):
            targets.performance(dict(data, impaired_indices=[4]), profile, limits)

    def test_wrong_renderer_profile_or_samples(self):
        data, profile, limits = fixture.workload("clean")
        for change in [dict(renderer="other"), dict(hardware="other"), dict(seed=123)]:
            with self.assertRaises(ValueError):
                targets.performance(data, dict(profile, **change), limits)
        gpu = dict(profile, renderer="ANGLE SwiftShader", source="gpu")
        with self.assertRaises(ValueError):
            targets.performance(dict(data, profile=gpu, hardware_accelerated=True), gpu, limits)
        for change in [dict(index=2), dict(frame_us=True), dict(memory_kib=-1), dict(tick_us=0)]:
            dirty = deepcopy(data)
            dirty["samples"][0].update(change)
            with self.assertRaises(ValueError):
                targets.performance(dirty, profile, limits)
        with self.assertRaises(ValueError):
            targets.performance(data, profile, {})

    def test_fixture_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = fixture.exercise(Path(tmp))
            self.assertEqual(len(summary["cases"]), 15)
            self.assertEqual(sum(row["status"] == "FAIL" for row in summary["cases"].values()), 5)
            self.assertEqual(summary["files"]["clean.dat"], summary["files"]["clean-repeat.dat"])


ADAPTER = '''
import sys
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
import targets
from common import digest
build = Path("ThirdParty/player.fixture")
request = targets.challenge(build, "synthetic-nunit", ["cases"])
raw = RAW
receipt = dict(request, cleaned=True, report_sha256=digest(raw))
CHANGE
raise SystemExit(targets.publish(request, receipt, build, raw,
                 targets.engine("unity", raw, ["Flight.Brake", "Flight.Roll"])))
'''


class Installed(unittest.TestCase):
    def run_adapter(self, change="", fail=False):
        t = lab.Harness()
        self.addCleanup(t.doCleanups)
        t.setUp()
        t.m["checks"][1].update(kind="observations", expect=fixture.CASES, minimum=2)
        t.configure()
        spec = "ThirdParty/cases.evidence.json"
        lab.write(t.root / spec, dict(version=1, target="native", build="ThirdParty/player.fixture",
                                      files=["report.dat", "measurement.json"]))
        (t.root / "ThirdParty/player.fixture").write_bytes(b"fixture only")
        adapter = "ThirdParty/convert.py"
        (t.root / adapter).write_text(ADAPTER.replace("RAW", repr(fixture.engine_data("unity", fail)))
                                     .replace("CHANGE", change), encoding="utf8")
        t.bh("bind", "ReadPolicy", sys.executable, "--input", adapter, "--evidence", spec,
             "--", "-B", adapter)
        t.commit()
        t.bh("plan", lab.PACK)
        t.bh("approve", "--plan", t.s["plan"], *lab.WHO)
        t.bh("begin")
        t.marker()
        t.bh("verify")
        t.marker(True)
        t.bh("verify", bad=bool(change) or fail)
        return t

    def test_full_closure_and_tamper(self):
        t = self.run_adapter()
        first = t.data["evidence"][-1]["run"]
        t.bh("verify")
        self.assertEqual(t.s["phase"], "REVIEW")
        runs = t.root / ".bh/runtime/runs"
        final = t.data["evidence"][-1]["run"]
        sids = [lab.read(runs / i / "Second/measurement.json")["receipt"]["session"] for i in (first, final)]
        self.assertNotEqual(*sids)
        (runs / final / "Second/report.dat").write_bytes(b"changed")
        t.bh("return", bad=True)

    def test_failure_is_measured(self):
        t = self.run_adapter(fail=True)
        result = t.data["evidence"][-1]["results"][-1]
        self.assertEqual((result["status"], result["observed"]), ("FAIL", ["Flight.Brake"]))

    def test_stale_session_stops_progress(self):
        t = self.run_adapter('receipt["session"] = "a"*32')
        self.assertEqual(t.data["evidence"][-1]["results"][-1]["status"], "ERROR")
        t.bh("repair", bad=True)


if __name__ == "__main__":
    unittest.main()
