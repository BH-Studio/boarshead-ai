"""Original deterministic fixtures. These controls cannot qualify D3D12 or an actual controller."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import test_harness as lab
sys.path.insert(0, str(lab.DIST))
sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
from examples.windows import run as windows
import common
import evidence
import native_client as win
import runners
import targets
import testplan
import rules
del sys.path[:2]

NONCE = "a" * 32


def fake_frame(index):
    data = bytearray(640*360*3)

    def panel(x, y, w, h, color):
        for j in range(y, y+h):
            off = (640*j+x)*3
            data[off:off+3*w] = bytes(color)*w
    panel(393-20*index, 113, 14, 14, [255, 215, 0])
    panel(315, 215, 10, 10, [0, 210, 255])
    if index:
        panel(40, 320, 100, 8, [0, 255, 128])
    return b"P6\n640 360\n255\n" + data


def fake_report(**changes):
    frames = [dict(tick=i*60, x=i, speed=min(i, 1)) for i in range(3)]
    document = dict(version=1, nonce=NONCE, driver="direct3d12", frames=frames, virtualPad=True,
                    blocked8=True, resume9=True, fresh=True, cleaned=True)
    return {"report.json": json.dumps(document | changes).encode(),
            **{n: fake_frame(i) for i, n in enumerate(windows.IMAGES)}}


class Client(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.package = self.root / "package"
        self.package.mkdir()
        for name in (windows.ENTRY, *windows.REQUIRED):
            (self.package / name).write_bytes(name.encode())
        self.args = [windows.ENTRY, windows.REQUIRED]
        self.inventory = json.dumps(win.inventory(self.package, *self.args)).encode()

    def test_inventory_only_includes_exact_package(self):
        self.assertEqual(win.verify_package(self.package, self.inventory, *self.args), self.package / windows.ENTRY)
        for p in [self.package / "unexpected.dll", self.package / "scene.ps.dxil"]:
            p.write_bytes(b"stale")
            with self.assertRaisesRegex(ValueError, "drift"):
                win.verify_package(self.package, self.inventory, *self.args)
            p.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            win.inventory(self.package, *self.args)

    def test_inventory_names_and_required_content(self):
        for name in ["../untrusted", "CON", "d:/file", "a\\b", "misc.", "/absolute", windows.ENTRY]:
            with self.assertRaises(ValueError):
                win.inventory(self.package, windows.ENTRY, [name])
        with self.assertRaises(ValueError):
            windows.record(self.package, self.package / "inventory.json")
        with self.assertRaises(ValueError):
            win.verify_package(self.package, b'{"version":1,"version":1}', *self.args)

    def test_build_cannot_install_after_ctest_failure(self):
        tools = [self.root / name for name in ("cmake.exe", "ctest.exe", "dxc.exe")]
        for tool in tools:
            tool.touch()
        with patch.object(windows.subprocess, "run", side_effect=[None, None, OSError("failed tests")]) as run:
            with self.assertRaisesRegex(OSError, "failed tests"):
                windows.build(self.root / "new", self.root, tools[2], tools[0])
            self.assertEqual(run.call_count, 3)
            self.assertIn("--no-tests=error", run.call_args.args[0])

    def test_capture_membership(self):
        files = fake_report()
        for name, raw in files.items():
            (self.root / name).write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "membership"):
            win.capture(self.root, windows.FILES)
        with self.assertRaises(ValueError):
            win.marker(b"truncated", 640, 360, b"123")
        self.assertEqual(win.marker(b"P6\n2 1\n255\n012345", 2, 1, b"123")[0], 0)

    def test_lab_clean_and_frozen_frame(self):
        data = fake_report()
        self.assertEqual(windows.evaluate(data, NONCE).failed, [])
        data["frame2.ppm"] = data["frame1.ppm"]
        self.assertEqual(windows.evaluate(data, NONCE).failed, ["landmark-2"])
        data["frame1.ppm"] = data["frame0.ppm"]
        self.assertIn("bar-1", windows.evaluate(data, NONCE).failed)

    def test_wrong_backend_recovery_and_stale_receipt(self):
        for key in ["resume9", "fresh", "blocked8", "virtualPad"]:
            self.assertEqual(windows.evaluate(fake_report(**{key: False}), NONCE).failed, [key])
        self.assertEqual(windows.evaluate(fake_report(driver="software"), NONCE).failed, ["d3d12"])
        for changes in ({"cleaned": False}, {"extra": 0}, {"nonce": "b"*32}, {"fresh": 1}, {"version": True}):
            with self.assertRaises(ValueError):
                windows.evaluate(fake_report(**changes), NONCE)

    def test_offline_requires_attempt_monitor(self):
        monitor = dict(session=NONCE, credentials_removed=True, blocked=True, complete=True, attempts=0,
                       covered=["start", "restart", "exit"])
        self.assertEqual(win.offline(monitor, NONCE).status, "PASS")
        self.assertEqual(win.offline(dict(monitor, attempts=1), NONCE).status, "FAIL")
        for change in (dict(complete=False), dict(blocked=False), dict(session="old"), dict(covered=["start"])):
            with self.assertRaises(ValueError):
                win.offline(monitor | change, NONCE)

    def test_latency_evidence_cannot_change_source(self):
        options = dict(source="synchronized-video", limit_us=100000)
        samples = [dict(source="synchronized-video", index=i, start_us=i*200000,
                        end_us=i*200000+100000) for i in range(20)]
        samples[-1]["end_us"] += 1
        outcome = win.timings(samples, **options)
        self.assertEqual(outcome.metrics["p99_us"], 100001)
        self.assertEqual(outcome.status, "PASS")
        samples[-2]["end_us"] += 1
        self.assertEqual(win.timings(samples, **options).status, "FAIL")
        samples[0]["source"] = "event-to-submit"
        with self.assertRaises(ValueError):
            win.timings(samples, **options)

    def test_actions_closed_and_independent(self):
        plan = [dict(id="resume", actions=[["pad", False], ["focus", True], ["step", 9], ["down", "south"]],
                     input={"consumed": "resume"}, state={"brake": False}, ui={"focus": "flight"},
                     pixels={"speed": 1})]
        drive = Mock(return_value=(dict(input={"consumed": "resume"}, state={"brake": True},
                                        ui={"focus": "flight"}), fake_frame(0)))
        result, log, frames = win.exercise(plan, drive, lambda image: {"speed": 0})
        self.assertEqual(result.failed, ["resume-state", "resume-pixels"])
        self.assertEqual(log[0]["frame_sha256"], common.digest(frames["resume.ppm"]))
        drive.assert_called_once_with(plan[0]["actions"])
        for op in (["exec", "untrusted"], ["step", True], ["pad-x", 1.1], ["mouse-x", float("nan")],
                   ["trigger-l", -1], ["down", "unknown"], ["focus", "true"]):
            with self.assertRaises(ValueError):
                win.exercise(plan + [dict(plan[0], id="bad", actions=[op])], drive, lambda _: {})
        self.assertEqual(drive.call_count, 1)

    def test_manifest_detects_capture_substitution(self):
        build = self.root / "pinned.inventory"
        build.write_bytes(self.inventory)
        run = self.root / ".bh/runtime"
        subject = dict(run=NONCE, plan="b"*64, candidate="c"*64)
        folder = run / "runs" / NONCE / "NativeHUD"
        folder.mkdir(parents=True)
        for name in ("stdout", "stderr"):
            (folder / name).touch()
        spec = dict(target="native", build=build.name, build_sha256=common.sha(build),
                    files=["report.dat", "measurement.json", "hud.ppm"])
        env = evidence.context(spec, subject, "NativeHUD")
        env.update(BH_RUN=str(folder), BH_RESULT=str(folder / "result"))
        for module in (common, evidence):
            self.enterContext(patch.object(module, "ROOT", self.root))
        self.enterContext(patch.object(evidence, "RUN", run))
        self.enterContext(patch.dict(os.environ, env))
        request = targets.challenge(build, "windows-client", ["readback"])
        frame = fake_frame(1)
        trace = [dict(id="hud", frame_sha256=common.digest(frame), input={"south": False},
                      state={"speed": 1}, ui={"speed": 0}, pixels={"bar": 800})]
        raw = json.dumps(trace).encode()
        receipt = dict(request, cleaned=True, report_sha256=common.digest(raw))
        outcome = targets.measure({"hud-ui": False})
        with self.assertRaisesRegex(ValueError, "frame does not match"):
            win.publish(build, request, receipt, raw, outcome, {"hud.ppm": fake_frame(2)})
        with self.assertRaisesRegex(ValueError, "unconfirmed native report"):
            win.publish(build, request, dict(receipt, cleaned=False), raw, outcome, {"hud.ppm": frame})
        self.assertFalse((folder / "hud.ppm").exists())
        result = win.publish(build, request, receipt, raw, outcome, {"hud.ppm": frame})
        self.assertEqual(result, 1)
        evidence.collect(folder, {"kind": "observations"}, spec, env)
        (folder / "hud.ppm").write_bytes(fake_frame(2))
        with self.assertRaisesRegex(ValueError, "manifest mismatch"):
            evidence.collect(folder, {"kind": "observations"}, spec, env)

    def test_advice_for_host_not_headless(self):
        package = lab.read(lab.LAB / "package.json")
        package["targets"] = ["native", "web"]
        unit, other = package["units"]
        unit["paths"] = ["Client/Native/"]
        other["paths"] = ["Server/Native/"]
        self.assertTrue(rules.cpp_scope([unit]))
        self.assertTrue(rules.interface_scope([unit])[1])
        self.assertFalse(rules.windows_scope([other]))
        self.assertTrue(rules.windows_scope([dict(paths=["Assets/Ship.hlsl"])]))
        focus = str(testplan.build(package)["focus"])
        self.assertIn("WINDOWS.md", focus)
        self.assertIn("PARITY.md", focus)
        prompts = []

        def collect(item, args, folder, seconds, prompt):
            prompts.append(prompt)
            lab.write(folder / "response.json", dict(outcome="IMPLEMENTED", summary="Fixture", limitations=[]))
            return 0

        with patch.object(runners, "bindings", return_value={"codex": dict(args=[])}), \
                patch.object(runners, "safe", side_effect=lambda p: p), patch.object(runners, "launch", side_effect=collect):
            for index, scope in enumerate((unit, other)):
                runners.agent("worker", package, scope, {}, 10, folder=self.root / str(index))
        for skill in ("bh-windows-client", "bh-native-playtest", "bh-native-rendering", "bh-client-parity"):
            self.assertIn(skill, prompts[0])
            self.assertNotIn(skill, prompts[1])
