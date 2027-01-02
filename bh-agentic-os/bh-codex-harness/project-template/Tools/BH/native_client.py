"""Opt-in Windows client checks for a reviewed adapter. No game, rendering API or input hooks."""
from copy import deepcopy
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

from common import digest, parse, relative, require, safe, sha
from evidence import FILE_LIMIT
import process_guard
import targets


def _plain(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size > 0
            and not path.is_junction(), "expected nonempty regular file " + path.name)
    return info.st_size


def _root(path):
    path = Path(path).absolute()
    require(path.is_dir() and ".." not in path.parts
            and not any(p.is_symlink() or p.is_junction() for p in [path, *path.parents]),
            "invalid or linked directory")
    return path


def inventory(root, entry, required):
    """Generate a candidate for independent review. Keep the manifest outside the package."""
    root = _root(root)
    names = [relative(entry), *(relative(n) for n in required)]
    require(entry.lower().endswith(".exe") and len(names) == len(set(names)), "bad entry or repeated asset")
    found, seen = {}, set()
    for base, dirs, files in root.walk(on_error=_raise_io):
        for name in sorted(dirs + files):
            path = base / name
            key = relative(path.relative_to(root).as_posix())
            require(key.casefold() not in seen and not path.is_symlink() and not path.is_junction(),
                    "ambiguous package name or link")
            seen.add(key.casefold())
            require(len(seen) <= 65536, "package too large")
            if name in files:
                _plain(path)
                found[key] = sha(path)
    require(set(names) <= set(found), "missing required executable, runtime or content")
    return dict(version=1, entry=entry, files=found)


def _raise_io(error):
    raise error


def verify_package(root, raw, entry, required):
    require(type(raw) is bytes and len(raw) <= FILE_LIMIT, "invalid package inventory")
    expected = parse(raw.decode("utf-8-sig"))
    actual = inventory(root, entry, required)
    require(digest(expected) == digest(actual), "package drift or unexpected file")
    return _root(root) / entry


def launch_probe(root, raw, entry, required, nonce, output, seconds=45):
    """Start a trusted packaged test player in a job. Recheck every file after the process exits."""
    require(os.name == "nt", "Windows player unavailable")
    require(re.fullmatch("[a-f0-9]{32}", nonce) and type(seconds) is int and 1 <= seconds <= 600,
            "invalid session or timeout")
    binary = verify_package(root, raw, entry, required)
    output = _root(output)
    require(not any(output.iterdir()) and not output.is_relative_to(_root(root)), "need fresh private output")
    with tempfile.TemporaryDirectory(prefix="bh-native-") as tmp:
        # No developer PATH, global desktop input, CLI options from a trace, or inherited credentials.
        home = Path(tmp)
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "SystemDrive") if k in os.environ}
        env["PATH"] = str(Path(env["SystemRoot"]) / "System32")
        env.update({k: str(home) for k in ("TMP", "TEMP", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA")})
        job = process_guard._Job()
        try:
            job.start([str(binary), "--probe", nonce], cwd=output, env=env,
                      stdout=subprocess.DEVNULL, stderr=None)
            exit_code = job.proc.wait(timeout=seconds)
            require(process_guard._drained(job, 1), "player left descendants")
            require(exit_code == 0, f"player failed with exit {exit_code}")
        finally:
            job.close()  # kill on close, including timeout and exceptions
            if hasattr(job, "proc"):
                job.proc.wait(timeout=3)
    verify_package(root, raw, entry, required)


def capture(folder, names):
    root = _root(folder)
    require(len(names) == len(set(names)) and 1 <= len(names) <= 64
            and set(names) == {p.name for p in root.iterdir()}, "wrong capture membership")
    result, total = {}, 0
    for name in names:
        path = root / relative(name)
        size = _plain(path)
        total += size
        require(size <= FILE_LIMIT and total <= 60 * 1024**2, "capture budget exceeded")
        result[name] = path.read_bytes()
        require(len(result[name]) == size, "capture changed")
    return result


def marker(raw, width, height, rgb, bounds=None):
    """Measure a solid reference color in P6 RGB bytes, using pixel centers, [left,top,right,bottom)."""
    require(type(width) is type(height) is int and width > 0 and height > 0
            and type(rgb) is bytes and len(rgb) == 3, "invalid marker")
    header = f"P6\n{width} {height}\n255\n".encode()
    require(type(raw) is bytes and len(raw) == len(header) + width * height * 3 <= FILE_LIMIT
            and raw.startswith(header), "unexpected frame")
    left, top, right, bottom = bounds if bounds is not None else (0, 0, width, height)
    require(0 <= left < right <= width and 0 <= top < bottom <= height, "bad region")
    n = sx = sy = 0
    for y in range(top, bottom):
        start = len(header) + y * width * 3
        end = start + 3 * right
        i = raw.find(rgb, start + 3 * left, end)
        while i >= 0:
            if (i - start) % 3 == 0:
                n += 1
                sx += (i - start) // 3
                sy += y
            i = raw.find(rgb, i + 1, end)
    return (n, sx / n + .5, sy / n + .5) if n else (0, None, None)


def exercise(steps, drive, read_frame):
    """Drive only a private test host. Measure the exact action, simulation, UI, and captured pixels."""
    require(type(steps) is list and 1 <= len(steps) <= 32, "checkpoint count")
    checks, frames, log = {}, {}, []
    # Validate the entire program before sending any action. Expectations never enter the player.
    seen = set()
    for step in steps:
        require(set(step) == {"id", "actions", "input", "state", "ui", "pixels"}
                and re.fullmatch("[a-z][a-z0-9-]{0,31}", step["id"]) and step["id"] not in seen,
                "invalid or duplicate checkpoint")
        seen.add(step["id"])
        require(type(step["actions"]) is list and 1 <= len(step["actions"]) <= 128, "action count")
        for action in step["actions"]:
            require(type(action) is list and len(action) == 2, "invalid action")
            kind, value = action
            if kind in ("mouse-x", "mouse-y", "pad-x", "pad-y", "trigger-l", "trigger-r"):
                lower = 0 if kind.startswith("trigger") else -1
                require(type(value) in (int, float) and lower <= value <= 1, "bad relative/analog sample")
            elif kind in ("down", "up"):
                require(value in ("forward", "back", "left", "right", "brake", "south", "menu",
                                  "resume", "confirm", "cancel", "tab"), "unknown action")
            elif kind == "step":
                require(type(value) is int and 1 <= value <= 256, "bad step count")
            else:
                require(kind in ("focus", "pad", "capture", "minimize", "gpu-available")
                        and type(value) is bool, "unsupported event")
        for group in ("input", "state", "ui", "pixels"):
            require(type(step[group]) is dict and step[group] and len(step[group]) <= 64, "empty expectation")
        require(len(step["pixels"]) <= 32, "pixel count")
        digest(step)
    for step in steps:
        name = step["id"]
        measured, image = drive(deepcopy(step["actions"]))
        require(set(measured) == {"input", "state", "ui"} and type(image) is bytes
                and 0 < len(image) <= FILE_LIMIT, "missing observation")
        frames[name + ".ppm"] = image
        require(sum(map(len, frames.values())) <= 60 * 1024**2, "too many frames")
        row = dict(measured, pixels=read_frame(image), frame_sha256=digest(image), id=name)
        for group in ("input", "state", "ui", "pixels"):
            checks[f"{name}-{group}"] = digest(row[group]) == digest(step[group])
        log.append(deepcopy(row))
    return targets.measure(checks), log, frames


def offline(monitor, session):
    """A separate per-process monitor must cover launch through exit, including failed attempts."""
    require(re.fullmatch(r"[0-9a-f]{32}", session) and monitor["session"] == session
            and monitor["blocked"] is True and monitor["credentials_removed"] is True
            and monitor["covered"] == ["start", "restart", "exit"]
            and monitor["complete"] is True, "unverified offline coverage")
    return targets.measure({"zero-network-attempts": targets.integer(monitor["attempts"]) == 0})


def timings(events, *, source, limit_us):
    """Use one calibrated time base. Physical and software series never substitute for one another."""
    require(source in ("synchronized-video", "event-to-submit") and 1 <= len(events) <= 100000,
            "invalid timing series")
    delays = []
    for i, event in enumerate(events):
        require(event["source"] == source and targets.integer(event["index"]) == i, "mixed or missing samples")
        start, end = targets.integer(event["start_us"]), targets.integer(event["end_us"])
        require(start < end and (not i or start > events[i-1]["start_us"]), "invalid clock")
        delays.append(end-start)
    delays.sort()
    numbers = {f"p{p}_us": delays[math.ceil(p * len(delays) / 100) - 1] for p in (50, 95, 99)}
    return targets.measure({source + "-p95": numbers["p95_us"] <= targets.integer(limit_us, 1)},
                           dict(numbers, samples=len(delays), source=source))


def publish(build, request, receipt, raw, outcome, frames):
    """Keep the original host receipt. Reuse K13 observations and the centrally checked manifest."""
    require(request["target"] == "native" and request["mode"] == "windows-client", "wrong client")
    folder = safe(Path(os.environ["BH_RUN"]))
    require(type(raw) is bytes and 0 < len(raw) <= FILE_LIMIT and
            digest(receipt) == digest(dict(request, cleaned=True, report_sha256=digest(raw))),
            "unconfirmed native report")
    require(type(frames) is dict and 1 <= len(frames) <= 32
            and sum(len(v) for v in frames.values()) <= 60 * 1024**2, "frame budget")
    trace = parse(raw.decode("utf-8-sig"))
    require(type(trace) is list and len(trace) == len(frames), "incomplete frame trace")
    seen = set()
    for row in trace:
        require(type(row) is dict and set(row) == {"id", "frame_sha256", "input", "state", "ui", "pixels"}
                and type(row["id"]) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}", row["id"]),
                "invalid checkpoint report")
        name = row["id"] + ".ppm"
        data = frames.get(name)
        require(name not in seen and type(data) is bytes and 0 < len(data) <= FILE_LIMIT
                and row["frame_sha256"] == digest(data), "frame does not match native report")
        seen.add(name)
    for name, data in frames.items():
        with (folder / name).open("xb") as f:
            f.write(data)
    return targets.publish(request, receipt, build, raw, outcome)
