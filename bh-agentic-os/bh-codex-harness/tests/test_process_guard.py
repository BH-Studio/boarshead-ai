"""Disposable runner fixtures. No server, user profile, real key or model needed."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project-template/Tools/BH"))
import common
import process_guard as guard
sys.path.pop(0)

PREAMBLE = """
import os, sys, time, json
from pathlib import Path
env = os.environ
def mark(key):
    Path(env[key]).write_text(env["BH_LEASE"], encoding="ascii")
"""


class RunnerGuard(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        override = patch.object(common, "ROOT", self.root)
        override.start()
        self.addCleanup(override.stop)
        self.item = dict(name="Local", inputs=[], timeout=8)
        self.folder = self.root / "run"
        self.folder.mkdir()

    def policy(self, **changes):
        data = dict(version=1, startup_seconds=3, run_seconds=1, cleanup_seconds=1, endpoints=[])
        data.update(changes)
        path = self.root / "Tools/Tests/fixture/lifecycle.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        self.item["inputs"] = [dict(path=path.relative_to(self.root).as_posix(), sha256=common.sha(path))]
        return path

    def invoke(self, code, seconds=8):
        context = {"BH_RUN": str(self.folder), "BH_RESULT": str(self.folder / "result"),
                   "BH_RUN_ID": "test", "BH_NAKAMA_TEST_KEY": "forged", "AWS_SECRET_ACCESS_KEY": "fake"}
        return guard.run(self.item, [sys.executable, "-B", "-c", PREAMBLE + code], self.folder, seconds, context)

    def test_private_home_and_minimal_environment(self):
        with patch.dict(os.environ, BH_NAKAMA_TEST_KEY="fake", OPENAI_API_KEY="fake", CUSTOM_SECRET="fake",
                        BH_ENDPOINTS="fake", HTTP_PROXY="fake", PYTHONPATH="fake", SSH_AUTH_SOCK="fake"):
            self.assertEqual(self.invoke("""
assert env["BH_RUN_ID"] == "test"
assert sys.stdin.read() == ""
assert all(k not in env for k in ["BH_NAKAMA_TEST_KEY", "OPENAI_API_KEY", "CUSTOM_SECRET",
    "BH_ENDPOINTS", "HTTP_PROXY", "PYTHONPATH", "SSH_AUTH_SOCK", "AWS_SECRET_ACCESS_KEY"])
assert env["HOME"] == env["TMPDIR"] == env["LOCALAPPDATA"]
print(env["HOME"])
"""), 0)
        home = Path((self.folder / "stdout").read_text().strip())
        self.assertFalse(home.exists())
        self.assertEqual({p.name for p in self.folder.iterdir()}, {"stdout", "stderr"})

    def test_exact_relay_only(self):
        args = ["-NoProfile", "-NonInteractive", "-File", guard.RELAY, "-ConfirmDisposable", "-Port", "7350"]
        item = dict(name="NakamaRelayProbe", exe="pwsh", args=args, inputs=[dict(path=guard.RELAY)])
        def allowed(binding, *extra):
            cmd = [binding["exe"], *binding["args"], *extra]
            return "BH_NAKAMA_TEST_KEY" in guard._environment(binding, cmd, self.root, {}, None)
        with patch.dict(os.environ, BH_NAKAMA_TEST_KEY="synthetic"):
            self.assertTrue(allowed(item))
            self.assertFalse(allowed(item, "-Command"))
            for change in [dict(exe="python"), dict(name="Other"), dict(inputs=[]),
                           dict(args=args + ["-Port", "6000"]), dict(args=args[:-1] + ["65536"]),
                           dict(args=args + ["-Host", "example.invalid"])]:
                self.assertFalse(allowed({**item, **change}))

    def test_lifecycle_preflight(self):
        for changes in [dict(version=True), dict(cleanup_seconds=11), dict(run_seconds=0),
                        dict(startup_seconds=1.0), dict(extra=True),
                        dict(endpoints=["http://localhost:80"]), dict(endpoints=["ws://127.0.0.1:65536"]),
                        dict(endpoints=["http://127.0.0.1:80@invalid"]), dict(endpoints=["http://[::1]:20"]),
                        dict(endpoints=["ws://127.0.0.1:1"] * 2)]:
            with self.subTest(changes=changes), self.assertRaises(OSError):
                self.policy(**changes)
                guard.validate(self.item)
        path = self.policy()
        self.item["inputs"] *= 2
        with self.assertRaises(OSError):
            guard.validate(self.item)
        self.item["inputs"].pop()
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaises(OSError):
            guard.validate(self.item)

    def test_start_and_cleanup_acknowledged(self):
        self.policy(endpoints=["ws://127.0.0.1:7200"])
        self.assertEqual(self.invoke("""
assert json.loads(env["BH_ENDPOINTS"]) == ["ws://127.0.0.1:7200"]
mark("BH_READY")
mark("BH_CLEAN")
"""), 0)

    def test_invalid_cleanup_refused_even_on_zero_exit(self):
        self.policy()
        with self.assertRaisesRegex(OSError, "acknowledgement"):
            self.invoke('mark("BH_READY")\nPath(env["BH_CLEAN"]).write_text("prior run")')

    def test_cancel_during_held_input(self):
        self.policy()
        (self.root / "settings").write_text("original")
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            self.invoke("""
settings = Path("settings")
held = Path("held")
original = settings.read_text()
try:
    settings.write_text("temporary")
    held.write_text("right")
    mark("BH_READY")
    while not Path(env["BH_CANCEL"]).exists():
        time.sleep(0.01)
    Path("observed").write_text(held.read_text() + ":" + settings.read_text())
finally:
    held.unlink()
    settings.write_text(original)
    mark("BH_CLEAN")
""")
        self.assertEqual(caught.exception.cmd, "runner")
        self.assertEqual((self.root / "observed").read_text(), "right:temporary")
        self.assertFalse((self.root / "held").exists())
        self.assertEqual((self.root / "settings").read_text(), "original")

    def test_interrupt_requests_cleanup_then_propagates(self):
        self.policy()
        def interrupt(proc, policy, env, start, seconds):
            while not guard._marked(env, "BH_READY"):
                if proc.poll() is not None or time.monotonic() - start > 4:
                    self.fail("runner did not start")
                time.sleep(0.01)
            raise KeyboardInterrupt

        with patch.object(guard, "_watch", interrupt), self.assertRaises(KeyboardInterrupt):
            self.invoke("""
mark("BH_READY")
while not Path(env["BH_CANCEL"]).exists():
    time.sleep(0.01)
Path("cancelled").write_text("done")
mark("BH_CLEAN")
""")
        self.assertEqual((self.root / "cancelled").read_text(), "done")

    def test_startup_timeout_and_forced_cleanup(self):
        self.policy(startup_seconds=1)
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            self.invoke("import signal\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\ntime.sleep(12)")
        self.assertEqual(caught.exception.cmd, "runner startup")
        self.assertLess(time.monotonic() - start, 7)

    def test_remaining_wall_time_caps_runner(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.invoke("time.sleep(10)", 0.25)

    def test_descendant_left_by_successful_adapter(self):
        with self.assertRaisesRegex(OSError, "active descendants"):
            self.invoke("""
import subprocess
p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(15)"])
Path("child").write_text(str(p.pid))
""")
        pid = (self.root / "child").read_text()
        if sys.platform == "linux":
            path = Path("/proc", pid, "stat")
            try:
                self.assertEqual(path.read_bytes().rsplit(b")", 1)[1].split()[0], b"Z")
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    unittest.main()
