"""Offline coverage for the autonomous model, effort, usage and reserve controls."""
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import allowance
import common
import efficiency
import meter

LIMITS = dict(repairs=4, max_minutes=480, agent_seconds=4800)
ASTRA = "gpt-6.3-astra"
SOL = "gpt-6.2-sol"


def plan(**kw):
    return efficiency.autonomous(lab.read(lab.LAB / "package.json"), LIMITS, **kw)


def window(used):
    return dict(usedPercent=used, windowDurationMins=10080, resetsAt=int(time.time()) + 1000)


def pipe(*responses):
    return SimpleNamespace(stdin=io.BytesIO(), stdout=io.BytesIO(
        b"\n".join(json.dumps(row).encode() for row in responses) + b"\n"))


class Profiles(unittest.TestCase):
    def test_modes_and_repair_selection(self):
        expected = {
            "economy": (1, 60, 1200, SOL, "medium", SOL, "high"),
            "standard": (2, 120, 1800, SOL, "high", ASTRA, "high"),
            "enhanced": (3, 240, 2700, ASTRA, "high", ASTRA, "xhigh"),
            "release": (3, 360, 3600, ASTRA, "xhigh", ASTRA, "max"),
        }
        for mode, (rounds, minutes, seconds, writer, effort, reviewer, review_effort) in expected.items():
            with self.subTest(mode=mode):
                package = lab.read(lab.LAB / "package.json")
                package["units"] = package["units"][:1]
                if mode == "release":
                    package["profile"] = "release"
                policy = efficiency.autonomous(package, LIMITS, mode=mode)
                self.assertEqual(policy["limits"], dict(repairs=rounds, max_minutes=minutes, agent_seconds=seconds))
                self.assertEqual(policy["max_calls"], (rounds + 1) * 2)
                self.assertIsNone(policy["budget_tokens"])
                self.assertEqual(policy["speed"], "default")
                self.assertEqual(efficiency.route(policy, "worker"), dict(model=writer, effort=effort))
                self.assertEqual(efficiency.route(policy, "verdict"), dict(model=reviewer, effort=review_effort))
                self.assertEqual(efficiency.route(policy, "worker", True), policy["verdict"])
                self.assertEqual(bool(policy["escalation"]), mode == "enhanced")
        self.assertEqual(efficiency.route(plan(), "worker", True, True), dict(model=ASTRA, effort="max"))
        with self.assertRaises(common.Stop):
            efficiency.route(plan(allow_max=False), "worker", True, True)
        with self.assertRaises(common.Stop):
            efficiency.route(plan(), "verdict", True, True)

    def test_clamp_and_reserve_remaining_work(self):
        self.assertEqual(plan()["max_calls"], 12)
        limits = dict(repairs=2, max_minutes=90, agent_seconds=1200)
        policy = efficiency.autonomous(lab.read(lab.LAB / "package.json"), limits,
                                       binding_timeout=180, max_calls=50)
        self.assertEqual(policy["limits"], dict(limits, agent_seconds=180))
        self.assertEqual(policy["max_calls"], 9)
        self.assertEqual(policy["mode"], "enhanced")
        totals = dict(meter.summary([], None), calls=6)
        self.assertFalse(efficiency.reserve_calls(policy, totals, 2))
        self.assertIn("reserve", efficiency.reserve_calls(policy, dict(totals, calls=7), 2))
        self.assertFalse(efficiency.reserve_calls(policy, dict(totals, calls=8), 0))
        self.assertIn("call limit", efficiency.reserve_calls(policy, dict(totals, calls=9), 0))
        for kw in (dict(max_calls=2), dict(reserve="ignore"), dict(allow_max=1), dict(binding_timeout=0)):
            with self.assertRaises(common.Stop):
                plan(**kw)

    def test_model_denial_is_not_a_fallback(self):
        exe = Path.cwd() / ("codex.exe" if os.name == "nt" else "codex")
        row = dict(id=ASTRA, model=ASTRA, supportedReasoningEfforts=[
            dict(reasoningEffort=e) for e in ("high", "xhigh")])
        login = SimpleNamespace(stdout=b"Logged in using ChatGPT\n" + " ".join(allowance.EXEC_FLAGS).encode(),
                                stderr=b"")
        with patch.object(allowance, "_query", return_value=[row]), \
                patch.object(allowance, "_local", return_value=login), \
                patch.object(allowance, "_probed") as fallback:
            with self.assertRaisesRegex(common.Stop, "max"):
                allowance.qualify(exe, plan())
            self.assertEqual(allowance.qualify(exe, plan(allow_max=False)), "model/list")
            fallback.assert_not_called()
            login.stdout = b"Logged in using an API key"
            with self.assertRaisesRegex(common.Stop, "ChatGPT"):
                allowance.qualify(exe, plan())

    def test_catalog_alone_is_insufficient_for_offline_qualification(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp).resolve()
            exe = target / ("codex.exe" if os.name == "nt" else "codex")
            exe.write_bytes(b"test")
            receipt = dict(mode="codex", auth="chatgpt", executable=str(exe), sha256=common.sha(exe))
            preflight = target / "install/managed.json"
            login = SimpleNamespace(stdout=b"Logged in using ChatGPT", stderr=b"")
            help_text = SimpleNamespace(stdout=" ".join(allowance.EXEC_FLAGS).encode())
            bundled = SimpleNamespace(stdout=json.dumps(dict(models=[
                dict(slug=ASTRA, supported_reasoning_levels=["high", "xhigh", "max"])])))
            with patch.object(allowance, "_query", side_effect=allowance.Unavailable), \
                    patch.object(allowance, "_local", side_effect=[login, help_text, login, help_text,
                                                                  bundled, login, help_text]), \
                    patch.object(allowance, "BH", target), patch.object(common, "ROOT", target):
                lab.write(preflight, dict(preflight=receipt))
                with self.assertRaisesRegex(common.Stop, "probe"):
                    allowance.qualify(exe, plan())
                receipt["probe"] = dict(complete=True, routes=[
                    dict(model=ASTRA, effort=e, complete=True, total_tokens=20)
                    for e in ("high", "xhigh", "max")])
                lab.write(preflight, dict(preflight=receipt))
                self.assertIn("prior probes", allowance.qualify(exe, plan()))
                exe.write_bytes(b"changed")
                with self.assertRaisesRegex(common.Stop, "probe"):
                    allowance.qualify(exe, plan())

    def test_single_valid_thread_required(self):
        start = dict(type="thread.started", thread_id="uuid-1")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events"
            lab.write(path, start)
            self.assertEqual(meter.thread_id(path), "uuid-1")
            for rows in [[], [dict(type="thread.started")], [start, start],
                         [dict(start, model=SOL), dict(type="turn.completed", model=ASTRA)],
                         [dict(type="turn.started"), start], [start, dict(type="turn.completed", thread_id="other")]]:
                path.write_text("\n".join(json.dumps(r) for r in rows))
                with self.assertRaises(common.Stop):
                    meter.thread_id(path)

    def test_pilot_keeps_failed_and_paused_work_in_totals(self):
        package = lab.read(lab.LAB / "package.json")
        state = dict(task="fixture", phase="PAUSED", plan="frozen", review="",
                     history=[dict(phase="PAUSED", at="2027-01-02T12:01:00+00:00")])
        call = dict(model=ASTRA, effort="high", role="worker", unit="U1", status="failed",
                    usage=dict(complete=True, input_tokens=50, output_tokens=7))
        review = dict(verdict=dict(verdict="ISSUES"), assessment=dict(findings=[dict(id="R1")]))
        data = dict(plan=dict(config=dict(synthetic=True), execution=plan(), package=package), state=state,
                    started="2027-01-02T12:00:00+00:00", reviews=[review, review], calls=[call],
                    evidence=[dict(results=[dict(id=c["id"], status="PASS") for c in package["checks"]])])
        result = efficiency.report(data)
        pilot = result["pilot"]
        self.assertTrue(pilot["first_full_suite_pass"])
        self.assertFalse(pilot["first_review_pass"])
        self.assertEqual(pilot["repeated_findings"], 1)
        self.assertEqual(pilot["pauses"], 1)
        self.assertEqual(pilot["failed_calls"], 1)
        self.assertEqual(pilot["seconds_to_last_transition"], 60)
        self.assertEqual(result["summary"]["by_route"][0]["total_tokens"], 57)
        self.assertIsNone(pilot["tokens_per_verified_milestone"])


class WeeklyReserve(unittest.TestCase):
    def test_stdio_process_lifecycle_and_timeout(self):
        # Replace only the executable. Exercise real OS pipes, the timer and process cleanup.
        spawn = subprocess.Popen
        script = ("import sys, json\n"
                  "for line in sys.stdin:\n"
                  "    message=json.loads(line)\n"
                  "    if 'id' in message:\n"
                  "        print(json.dumps(dict(id=message['id'], result={'ok':1})), flush=True)")
        children = []

        def simulate(args, **kw):
            self.assertEqual(args[1:4], ["app-server", "--listen", "stdio://"])
            child = spawn([sys.executable, "-B", "-c", script], **kw)
            children.append(child)
            return child

        with patch.object(allowance.subprocess, "Popen", side_effect=simulate):
            self.assertEqual(allowance._query("unused", "account/rateLimits/read"), {"ok": 1})
            script = "import time; time.sleep(60)"
            with patch.object(allowance, "TIMEOUT", 0.25), self.assertRaises(allowance.Unavailable):
                allowance._query("unused", "account/rateLimits/read")
        self.assertTrue(all(p.returncode is not None for p in children))

    def test_strict_or_explicit_local_fallback(self):
        for sample in [None, {}, dict(rateLimits=dict(limitId="other", primary=window(20))),
                       dict(rateLimits=dict(primary=dict(window(20), resetsAt=0))),
                       dict(rateLimits=dict(primary=window(True))),
                       dict(rateLimits=dict(primary=dict(window(30), windowDurationMins=300)))]:
            self.assertTrue(allowance.assess(sample, plan())["pause"])
            result = allowance.assess(sample, plan(reserve="local"))
            self.assertFalse(result["pause"])
            self.assertIsNone(result["remaining"])
            self.assertEqual(result["status"], "unavailable")
        with patch.object(allowance, "_query", side_effect=allowance.Unavailable) as query:
            self.assertEqual(allowance.check("absent", plan(), synthetic=True)["status"], "ok")
            query.assert_not_called()
            self.assertTrue(allowance.check("absent", plan())["pause"])

    def test_real_thresholds_do_not_count_other_buckets(self):
        for number, status in [(0, "ok"), (74, "ok"), (75, "warn"), (94, "warn"), (95, "pause"), (100, "pause")]:
            row = dict(primary=dict(window(97), windowDurationMins=300), secondary=window(number))
            result = dict(rateLimitsByLimitId=dict(other=dict(primary=window(100)), codex=row),
                          rateLimits=dict(primary=window(100)), rateLimitResetCredits=dict(description="private"))
            value = allowance.assess(result, plan(reserve="local"))
            self.assertEqual(value["status"], status)
            self.assertEqual(value["remaining"], 100 - number)
            self.assertEqual(value["pause"], number >= 95)
            self.assertNotIn("private", str(value))
        value = allowance.assess(dict(rateLimits=dict(rateLimitReachedType="exhausted")), plan(reserve="local"))
        self.assertTrue(value["pause"])

    def test_stdio_handshake_and_pagination(self):
        stream = pipe(dict(id=1, result={}), dict(method="server/notification"),
                      dict(id=2, result=dict(data=[1], nextCursor="next")), dict(id=3, result=dict(data=[2])))
        self.assertEqual(allowance._stdio(stream, "model/list"), [1, 2])
        sent = list(map(json.loads, stream.stdin.getvalue().splitlines()))
        self.assertEqual([x["method"] for x in sent], ["initialize", "initialized", "model/list", "model/list"])
        self.assertEqual(sent[-1]["params"]["cursor"], "next")
        stream = pipe(dict(id=1, result={}), dict(id=2, result=dict(rateLimits={})))
        allowance._stdio(stream, "account/rateLimits/read")
        self.assertEqual(len(stream.stdin.getvalue().splitlines()), 3)
        with self.assertRaises(common.Stop):
            allowance._stdio(pipe(), "thread/start")

    def test_stdio_rejects_account_denial_and_unrelated_responses(self):
        denied = pipe(dict(id=1, result={}), dict(id=2, error=dict(code=403, message="private")))
        with self.assertRaises(common.Stop) as error:
            allowance._stdio(denied, "model/list")
        self.assertNotIn("private", str(error.exception))
        with self.assertRaises(allowance.Unavailable):
            allowance._stdio(pipe(dict(id=1, result={}), dict(id=4, result={})), "model/list")
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test", "CODEX_API_KEY": "test"}):
            for key in ("OPENAI_API_KEY", "CODEX_API_KEY"):
                self.assertNotIn(key, allowance._environment())


if __name__ == "__main__":
    unittest.main()
