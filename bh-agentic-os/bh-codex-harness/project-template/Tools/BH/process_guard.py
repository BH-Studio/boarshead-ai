"""Supervise trusted, pinned local test adapters. This is not an OS sandbox."""
import json
import os
import re
import secrets
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import common

CONTEXT = {"BH_RUN", "BH_RESULT", "BH_RUN_ID", "BH_CHECK_ID", "BH_CANDIDATE",
           "BH_PLAN", "BH_BUILD_SHA256", "BH_TARGET"}
RELAY = "Tools/BH/Test-NakamaRelay.ps1"


def _relay(item, command):
    prefix = ["-NoProfile", "-NonInteractive", "-File", RELAY, "-ConfirmDisposable"]
    if (item.get("name") != "NakamaRelayProbe" or Path(command[0]).name.lower() not in ("pwsh", "pwsh.exe")
            or command[1:6] != prefix or command != [item["exe"], *item["args"]]
            or [dep["path"] for dep in item["inputs"]] != [RELAY]):
        return False
    options = {"-Port": (1, 65535), "-Seconds": (2, 60)}
    args = command[6:]
    if len(args) % 2:
        return False
    for key, value in zip(args[::2], args[1::2]):
        if key not in options or not re.fullmatch("[1-9][0-9]{0,4}", value):
            return False
        low, high = options.pop(key)
        if not low <= int(value) <= high:
            return False
    return True


def validate(item):
    """Return the validated optional lifecycle for a pinned binding."""
    files = [dep for dep in item["inputs"] if Path(dep["path"]).name.lower() == "lifecycle.json"]
    if not files:
        return None
    if len(files) != 1 or not files[0]["path"].startswith("Tools/Tests/"):
        raise OSError("expected one pinned lifecycle under Tools/Tests")
    try:
        path = common.safe(common.ROOT / common.relative(files[0]["path"]))
        if not path.is_file() or path.stat().st_size > 4096:
            raise ValueError
        raw = path.read_bytes()
        if common.digest(raw) != files[0]["sha256"]:
            raise ValueError
        data = common.parse(raw.decode("utf-8-sig"))
        limits = {"version": 1, "startup_seconds": 86400, "run_seconds": 86400, "cleanup_seconds": 10}
        if (not isinstance(data, dict) or set(data) != {*limits, "endpoints"}
                or any(type(data[k]) is not int or not 1 <= data[k] <= hi for k, hi in limits.items())):
            raise ValueError
        urls = data["endpoints"]
        if not isinstance(urls, list) or len(urls) > 16:
            raise ValueError
        for url in urls:
            match = isinstance(url, str) and re.fullmatch(r"(?:http|ws)://127\.0\.0\.1:([1-9][0-9]{0,4})", url)
            if not match or int(match[1]) > 65535:
                raise ValueError
        if len(set(urls)) != len(urls):
            raise ValueError
        return data
    except (ValueError, RecursionError) as exc:
        raise OSError("invalid runner lifecycle") from exc


def _environment(item, command, home, context, policy):
    env = {key: os.environ[key] for key in ("SystemRoot", "SystemDrive", "WINDIR", "COMSPEC",
           "PATHEXT", "LANG", "LC_ALL", "LC_CTYPE") if key in os.environ}
    paths = [p for p in os.get_exec_path() if os.path.isabs(p) and not p.startswith(("//", "\\\\"))]
    if not paths:
        raise OSError("no absolute local executable search path")
    env["PATH"] = os.pathsep.join(paths)
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TMPDIR", "TMP", "TEMP",
                "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME"):
        env[key] = str(home)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", PYTHONUTF8="1",
               GIT_TERMINAL_PROMPT="0", POWERSHELL_TELEMETRY_OPTOUT="1")
    env.update({k: v for k, v in context.items() if k in CONTEXT})
    if _relay(item, command) and "BH_NAKAMA_TEST_KEY" in os.environ:
        env["BH_NAKAMA_TEST_KEY"] = os.environ["BH_NAKAMA_TEST_KEY"]
    if policy:
        env.update(BH_LEASE=secrets.token_hex(16), BH_READY=str(home / "ready"),
                   BH_CLEAN=str(home / "clean"), BH_CANCEL=str(home / "cancel"),
                   BH_ENDPOINTS=json.dumps(policy["endpoints"]))
    return env


class _Group:
    """New POSIX session. Never target a process by image name or port."""

    def start(self, command, **options):
        self.proc = subprocess.Popen(command, start_new_session=True, stdin=subprocess.DEVNULL, **options)

    def alive(self):
        if self.proc.poll() is None:
            return True
        try:
            os.killpg(self.proc.pid, 0)
        except ProcessLookupError:
            return False
        # Orphan zombies can remain visible until PID 1 reaps them in a container.
        if sys.platform == "linux" and Path("/proc/self/stat").exists():
            for path in Path("/proc").glob("[0-9]*/stat"):
                try:
                    fields = path.read_bytes().rsplit(b")", 1)[1].split()
                except (FileNotFoundError, ProcessLookupError):
                    continue
                if int(fields[2]) == self.proc.pid and fields[0] != b"Z":
                    return True
            return False
        return True

    def stop(self):
        try:
            os.killpg(self.proc.pid, signal.SIGTERM)
            if not _drained(self, 0.25):
                os.killpg(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def close(self):
        pass


class _Job:
    """Kill-on-close Windows job. Hold a Python bootstrap at stdin until assigned."""

    def __init__(self):
        import ctypes as c
        self.c = c
        self.api = c.WinDLL("kernel32", use_last_error=True)
        self.api.CreateJobObjectW.restype = c.c_void_p
        self.handle = c.c_void_p(self.api.CreateJobObjectW(None, None))
        if not self.handle:
            raise c.WinError(c.get_last_error())
        # JOBOBJECT_EXTENDED_LIMIT_INFORMATION, LimitFlags follows two LARGE_INTEGERs.
        limits = c.create_string_buffer(144 if c.sizeof(c.c_void_p) == 8 else 112)
        c.c_uint32.from_buffer(limits, 16).value = 0x2000
        if not self.api.SetInformationJobObject(self.handle, 9, limits, len(limits)):
            error = c.WinError(c.get_last_error())
            self.close()
            raise error

    def start(self, command, **options):
        bootstrap = ("import subprocess,sys\n"
                     "if sys.stdin.buffer.read(1)!=b'1': sys.exit(125)\n"
                     "sys.exit(subprocess.call(sys.argv[1:], stdin=subprocess.DEVNULL))")
        self.proc = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", bootstrap, *command],
                                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                                     stdin=subprocess.PIPE, **options)
        try:
            with self.proc.stdin as pipe:
                if not self.api.AssignProcessToJobObject(self.handle, self.c.c_void_p(self.proc._handle)):
                    raise self.c.WinError(self.c.get_last_error())
                pipe.write(b"1")
        except BaseException:
            self.proc.kill()
            self.proc.wait(timeout=2)
            raise

    def alive(self):
        stats = self.c.create_string_buffer(48)  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
        if not self.api.QueryInformationJobObject(self.handle, 1, stats, len(stats), None):
            raise self.c.WinError(self.c.get_last_error())
        return bool(self.c.c_uint32.from_buffer(stats, 40).value)

    def stop(self):
        if not self.api.TerminateJobObject(self.handle, 1):
            raise self.c.WinError(self.c.get_last_error())

    def close(self):
        self.api.CloseHandle(self.handle)


def _drained(group, seconds):
    end = time.monotonic() + seconds
    while group.alive():
        if time.monotonic() >= end:
            return False
        time.sleep(0.02)
    return True


def _marked(env, key):
    path = Path(env[key])
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 32:
        raise OSError("invalid runner marker")
    return path.read_bytes() == env["BH_LEASE"].encode()


def _watch(proc, policy, env, start, seconds):
    end = start + seconds
    ready = policy is None
    deadline = end if ready else min(end, start + policy["startup_seconds"])
    while True:
        code = proc.poll()
        now = time.monotonic()
        if now >= deadline:
            raise subprocess.TimeoutExpired("runner startup" if not ready else "runner", deadline - start)
        if not ready and _marked(env, "BH_READY"):
            ready = True
            deadline = min(end, now + policy["run_seconds"])
        if code is not None:
            if policy and (not ready or not _marked(env, "BH_CLEAN")):
                raise OSError("missing startup or cleanup acknowledgement")
            return code
        time.sleep(min(0.02, deadline - now))


def run(item, command, folder, seconds, context):
    """Run a pre-pinned local adapter, returning its exit code or raising OSError/TimeoutExpired."""
    start = time.monotonic()
    seconds = min(seconds, item["timeout"])
    policy = validate(item)
    if seconds <= 0:
        raise subprocess.TimeoutExpired("runner", seconds)
    with (tempfile.TemporaryDirectory(prefix="bh-runner-") as tmp,
          (folder / "stdout").open("xb") as out, (folder / "stderr").open("xb") as err):
        env = _environment(item, command, Path(tmp), context, policy)
        group = _Job() if os.name == "nt" else _Group()
        try:
            group.start(command, env=env, cwd=common.ROOT, stdout=out, stderr=err)
            try:
                code = _watch(group.proc, policy, env, start, seconds)
                if not _drained(group, 0.1):
                    raise OSError("runner left active descendants")
                return code
            except BaseException:
                try:
                    if policy:
                        Path(env["BH_CANCEL"]).touch(exist_ok=False)
                        _drained(group, policy["cleanup_seconds"])
                finally:
                    if group.alive():
                        group.stop()
                    group.proc.wait(timeout=2)
                    if not _drained(group, 1):
                        raise OSError("runner cleanup incomplete")
                raise
        finally:
            group.close()
