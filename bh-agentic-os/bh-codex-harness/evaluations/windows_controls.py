"""Supplemental native Windows checks. Run from the distribution with Python 3.12+."""
import ctypes as c
import gc
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from ctypes import wintypes as w
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project-template/Tools/BH"))
import common
import evidence
import process_guard as guard

PYTHON = [sys.executable, "-I", "-B", "-S", "-X", "utf8"]
ITEM = dict(name="WindowsFixture", inputs=[], timeout=20)
# Each test gets a new directory. A stop file and finite lifetime bound the fixture
# even if the guard fails. No process is signalled by a reported PID.
TREE = """
import os, subprocess, sys, time
from pathlib import Path
depth = int(sys.argv[1])
if depth:
    subprocess.Popen([sys.executable, "-I", "-B", "-S", __file__, str(depth-1)])
pid = Path(str(depth) + ".tmp")
pid.write_text(str(os.getpid()))
pid.replace(str(depth) + ".pid")
deadline = time.monotonic() + 35
while not Path("stop").exists() and time.monotonic() < deadline:
    if depth == 2 and "BH_READY" in os.environ and Path("observed").exists():
        ready = Path(os.environ.pop("BH_READY"))
        ready.write_text(os.environ["BH_LEASE"], encoding="ascii")
    time.sleep(.025)
"""


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def kernel():
    api = c.WinDLL("kernel32", use_last_error=True)
    api.GetCurrentProcess.restype = w.HANDLE
    api.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    api.OpenProcess.restype = w.HANDLE
    api.GetProcessHandleCount.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
    api.IsProcessInJob.argtypes = [w.HANDLE, w.HANDLE, c.POINTER(w.BOOL)]
    api.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    api.WaitForSingleObject.restype = w.DWORD
    api.CloseHandle.argtypes = [w.HANDLE]
    return api


def observe(api, root, stack, job=None):
    # Keep handles opened on the *live* processes. Later PID reuse cannot pass this test.
    deadline = time.monotonic() + 12
    files = [root / f"{level}.pid" for level in range(3)]
    while not all(p.is_file() for p in files):
        check(time.monotonic() < deadline, "fixture startup timed out")
        time.sleep(.02)
    pids = {int(p.read_text()) for p in files}
    check(len(pids) == 3, "incomplete tree")
    handles = []
    for pid in pids:
        handle = api.OpenProcess(0x100000 | 0x1000, False, pid)  # Synchronize and query only.
        if not handle:
            raise c.WinError(c.get_last_error())
        stack.callback(api.CloseHandle, handle)
        handles.append(handle)
        member = w.BOOL()
        if not api.IsProcessInJob(handle, job, c.byref(member)):
            raise c.WinError(c.get_last_error())
        check(member.value and api.WaitForSingleObject(handle, 0) == 258, "expected live job member")
    return handles


def tree(api, root, close):
    (root / "tree.py").write_text(TREE, encoding="utf8")
    cmd = [*PYTHON, "tree.py", "2"]
    env = guard._environment(ITEM, cmd, root, {}, None)
    with ExitStack() as stack:
        control = subprocess.Popen([*PYTHON, "-c", "import time; time.sleep(40)"], cwd=root,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, env=env)
        try:
            if close:
                job = guard._Job()
                try:
                    job.start(cmd, env=env, cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    handles = observe(api, root, stack, job.handle)
                finally:
                    # Intentionally no TerminateJobObject. Exercise kill-on-final-handle-close.
                    job.close()
                job.proc.wait(timeout=5)
            else:
                policy = root / "Tools/Tests/lifecycle.json"
                policy.parent.mkdir(parents=True)
                policy.write_text(json.dumps(dict(version=1, endpoints=[], startup_seconds=15,
                                                  run_seconds=1, cleanup_seconds=1)))
                pin = dict(path="Tools/Tests/lifecycle.json", sha256=common.sha(policy))
                with ThreadPoolExecutor(max_workers=1) as pool:
                    run = pool.submit(guard.run, dict(ITEM, inputs=[pin]), cmd, root, 20, {})
                    try:
                        handles = observe(api, root, stack)
                    except Exception:
                        (root / "stop").touch()
                        run.result(timeout=6)  # Preserve any native launch failure.
                        raise
                    observed = time.monotonic()
                    (root / "observed").touch()
                    try:
                        run.result(timeout=12)
                    except subprocess.TimeoutExpired as exc:
                        # The guard's timeout includes startup. Here we measure only
                        # the one-second simulation, cancellation grace and teardown.
                        check(exc.cmd == "runner" and .95 <= time.monotonic() - observed <= 8,
                              "wrong deadline")
                    else:
                        raise AssertionError("timeout expected")
            check(all(api.WaitForSingleObject(h, 3000) == 0 for h in handles), "owned process survived")
            check(control.poll() is None, "unrelated process terminated")
            return dict(owned=3, survivors=0, unrelated_survived=True)
        finally:
            if control.poll() is None:
                control.terminate()
            control.wait(timeout=3)
            (root / "stop").touch(exist_ok=True)


def cycles(api, root):
    def count():
        gc.collect()
        n = w.DWORD()
        if not api.GetProcessHandleCount(api.GetCurrentProcess(), c.byref(n)):
            raise c.WinError(c.get_last_error())
        return n.value

    samples = []
    for i in range(21):  # One warm-up followed by 20 measured launches.
        folder = root / str(i)
        folder.mkdir()
        cmd = [*PYTHON, "-c", "import os, sys; print(os.environ['TMP']); print('ok', file=sys.stderr)"]
        check(guard.run(ITEM, cmd, folder, 10, {}) == 0, "runner exit")
        home = Path((folder / "stdout").read_text(encoding="utf8").strip())
        check(home.is_absolute() and not home.exists(), "temporary profile retained")
        check((folder / "stderr").read_text().strip() == "ok", "missing stderr")
        samples.append(count())
    check(samples[-1] <= samples[0], "handle growth")
    return dict(cycles=20, handles_before=samples[0], handles_after=samples[-1], peak=max(samples))


def junction(root):
    target = root / "data"
    target.mkdir()
    (target / "frame").write_bytes(b"fixture")
    alias = root / "alias"
    # Only fixed literal names go through cmd. No project paths or user arguments.
    command = Path(os.environ["SystemRoot"]) / "System32/cmd.exe"
    proc = subprocess.run([str(command), "/d", "/c", "mklink", "/J", "alias", "data"],
                          cwd=root, capture_output=True, timeout=5)
    if proc.returncode:
        raise PermissionError("junction unavailable")
    try:
        check(alias.is_junction() and (alias / "frame").is_file(), "invalid junction")
        try:
            evidence.regular(alias / "frame")
        except common.Stop:
            return dict(rejected=True)
        raise AssertionError("junction accepted")
    finally:
        alias.rmdir()


def main():
    if sys.platform != "win32" or sys.version_info < (3, 12):
        return dict(status="BLOCKED", checks={}, reason="Native Windows and Python 3.12+ required")
    checks = {}
    cases = (("job_timeout", lambda root: tree(kernel(), root, False)),
             ("job_close", lambda root: tree(kernel(), root, True)),
             ("handle_stability", lambda root: cycles(kernel(), root)),
             ("junction", junction))
    for name, case in cases:
        started = time.monotonic()
        original = common.ROOT
        try:
            with tempfile.TemporaryDirectory(prefix="bh-win-") as tmp:
                common.ROOT = Path(tmp).resolve()
                details = case(common.ROOT)
            row = dict(status="PASS", **details)
        except Exception as exc:
            denied = isinstance(exc, PermissionError) or getattr(exc, "winerror", None) in (5, 1314)
            reason = str(exc) if isinstance(exc, AssertionError) else type(exc).__name__
            row = dict(status="BLOCKED" if denied else "FAIL", reason=reason,
                       winerror=getattr(exc, "winerror", None))
        finally:
            common.ROOT = original
        checks[name] = dict(row, seconds=round(time.monotonic() - started, 3))
    statuses = {row["status"] for row in checks.values()}
    return dict(status=next(s for s in ("FAIL", "BLOCKED", "PASS") if s in statuses), checks=checks)


if __name__ == "__main__":
    result = main()
    print(json.dumps(result, sort_keys=True))
    sys.exit({"PASS": 0, "FAIL": 1, "BLOCKED": 2}[result["status"]])
