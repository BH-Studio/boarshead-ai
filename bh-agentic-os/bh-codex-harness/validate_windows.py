"""Run the distribution's native Windows validation and keep a private evidence bundle."""
import argparse
from collections import Counter
import contextlib
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

import readiness

DIST = Path(__file__).resolve().parent
LAB = DIST / "evaluations"
VERSION = "1.6.1.6"
BASELINE = 113
RELEASE_TESTS = 398


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf8")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def seal(out):
    """Verify each byte after writing. Exclude only the manifest itself."""
    index = out / "evidence-manifest.json"

    def inventory():
        result = {}
        for path in sorted(out.rglob("*")):
            if path.is_symlink() or path.is_junction():
                raise ValueError("Linked evidence")
            if path != index and path.is_file():
                if path.stat().st_nlink != 1:
                    raise ValueError("Unexpected hard link")
                result[path.relative_to(out).as_posix()] = sha(path)
        return result

    save(index, inventory())
    checked = inventory()
    if checked != json.loads(index.read_bytes()):
        raise ValueError("Evidence changed during verification")
    return len(checked)


def command(args, log, *, env=None, timeout=120):
    with log.open("xb") as f:
        return subprocess.run(args, cwd=DIST, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                              timeout=timeout, env=env).returncode


def identity():
    def git(*args):
        return subprocess.check_output(["git", "-C", str(DIST), *args], text=True,
                                       stderr=subprocess.DEVNULL, timeout=30).strip()
    return dict(commit=git("rev-parse", "HEAD"), tree=git("rev-parse", "HEAD:bh-agentic-os/bh-codex-harness"),
                clean=not git("status", "--porcelain", "--untracked-files=all", "--", "."))


def test_ids(suite):
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            yield from test_ids(entry)
        else:
            yield entry.id()


def summarize(names, original, result):
    def parent(test):
        return getattr(test, "test_case", test).id()
    statuses = {name: "PASS" for name in names}
    for test, _ in result.skipped:
        statuses[parent(test)] = "SKIPPED"
    for test, _ in result.failures + result.expectedFailures:
        statuses[parent(test)] = "FAIL"
    for test in result.unexpectedSuccesses:
        statuses[parent(test)] = "FAIL"
    for test, _ in result.errors:
        statuses[parent(test)] = "ERROR"
    rows = [(name, "original" if name in original else "added", statuses.get(name, "MISSING"))
            for name in sorted(set(statuses) | original)]
    counts = {key: dict(Counter(status for _, group, status in rows if group == key))
              for key in ("original", "added")}
    inventory = (len(original) == BASELINE and original <= set(names) and
                 len(rows) == len(names) == result.testsRun)
    if not inventory or not result.wasSuccessful() or result.expectedFailures:
        status = "FAIL"
    elif result.skipped:
        status = "BLOCKED"
    else:
        status = "PASS"
    return rows, dict(status=status, tests=result.testsRun, inventory=inventory, **counts)


def regression(out):
    original = set(json.loads((LAB / "windows_baseline.json").read_bytes()))
    with (out / "suite.log").open("x", encoding="utf8") as log, contextlib.redirect_stdout(log), \
            contextlib.redirect_stderr(log):
        suite = unittest.defaultTestLoader.discover(str(DIST / "tests"))
        names = list(test_ids(suite))
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    rows, summary = summarize(names, original, result)
    # Preserve the actual IDs. A renamed case cannot replace a required release check.
    approved = json.loads((LAB / "release_tests.json").read_bytes())
    if (summary["tests"] != RELEASE_TESTS or len(set(approved)) != RELEASE_TESTS
            or sorted(names) != approved):
        summary.update(inventory=False, status="FAIL")
    with (out / "test-results.csv").open("x", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["test", "group", "status"])
        writer.writerows(rows)
    for name, _, status in rows:
        if status != "PASS" or name.endswith(".test_powershell") or name.startswith("test_nakama_relay."):
            print(status, name, flush=True)
    return summary


def supplemental(name, out):
    log = out / (name + ".json")
    code = command([sys.executable, "-B", LAB / (name + ".py")], log, timeout=180)
    report = json.loads(log.read_bytes())
    if report["status"] != {0: "PASS", 1: "FAIL", 2: "BLOCKED"}.get(code):
        raise ValueError("Inconsistent supplemental result")
    return report


def combat_valid(data, binary_sha):
    moving = ("move", "fire", "hidden", "impact", "detach", "attach", "idle")
    expected = {
        "clean": [], "repeat": [],
        "camera": [name + "." + group for name in moving for group in ("camera", "pixels")],
        "frozen": [name + ".pixels" for name in moving],
        "lost": [name + "." + group for name in moving[3:] for group in ("state", "pixels")],
        "stale": ["attach.pixels", "idle.pixels"], "restart": ["restart.state"]
    }
    return (data.get("status") == "PASS" and data.get("cases") == expected
            and data.get("captures_rechecked") is True and data.get("captures") == 63
            and data.get("model_calls") == 0 and data.get("browser_sha256") == binary_sha
            and data.get("packages") == readiness.PINS
            and data.get("client_sha256") == sha(DIST / "examples/combat/client.js")
            and data.get("driver_sha256") == sha(DIST / "project-template/Tools/BH/browser_check.py")
            and set(data.get("traces", {})) == set(expected))


AXE_SHA256 = "29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c"


def ui_valid(data, binary_sha):
    from examples.ui import run as pilot
    audits = data.get("audits", {})
    for name in ("clean", "repeat", "portrait", "wide"):
        records = audits.get(name, {})
        if set(records) != {"start", "menu", "preferences"} or any(
                item.get("violations") != [] or not isinstance(item.get("incomplete"), list)
                for item in records.values()):
            return False
    return (data.get("status") == "PASS" and data.get("cases") == pilot.EXPECTED
            and data.get("captures_rechecked") is True and data.get("model_calls") == 0
            and data.get("captures") == len(pilot.EXPECTED) * len(pilot.checkpoints(True))
            and data.get("browser_sha256") == binary_sha and data.get("packages") == pilot.PACKAGES
            and data.get("client_sha256") == pilot.fixture_hash()
            and data.get("driver_sha256") == sha(DIST / "project-template/Tools/BH/ui_check.py")
            and data.get("axe_checked") is True and data.get("axe_sha256") == AXE_SHA256
            and set(data.get("traces", {})) == set(pilot.EXPECTED))


def temporary_axe(directory):
    # Only --with-browser opts in to downloads. Read one file from the archive.
    import io
    import tarfile
    import urllib.request
    url = "https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz"
    with urllib.request.urlopen(url, timeout=45) as response:
        content = response.read(2_000_001)
    if hashlib.sha256(content).hexdigest() != "e6b0ce02b84d892e2e33e403485e7f3d6c29e2be6df65daf44d89ba564139745":
        raise ValueError("Unexpected axe-core package")
    with tarfile.open(fileobj=io.BytesIO(content), mode="r:gz") as archive:
        script = archive.extractfile("package/axe.min.js").read(2_000_000)
    target = directory / "axe.min.js"
    target.write_bytes(script)
    return target


def browser(out, provision, binary, axe=None):
    if not provision and not binary:
        return dict(status="BLOCKED", reason="Browser pilot omitted")
    with tempfile.TemporaryDirectory(prefix="bh-web-") as directory:
        temp = Path(directory)
        py = Path(sys.executable)
        env = dict(os.environ)
        if provision:
            env.update(PLAYWRIGHT_BROWSERS_PATH=str(temp / "browsers"))
            if command([py, "-B", "-m", "venv", "--copies", temp / "env"], out / "venv.log"):
                return dict(status="BLOCKED", reason="Temporary environment unavailable")
            py = temp / "env/Scripts/python.exe"
            pins = [f"{key}=={version}" for key, version in readiness.PINS.items()]
            if command([py, "-I", "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
                        "--only-binary=:all:", *pins], out / "packages.log", env=env, timeout=300):
                return dict(status="BLOCKED", reason="Pinned browser packages unavailable")
            if command([py, "-I", "-m", "playwright", "install", "chromium", "--no-shell"],
                       out / "chromium.log", env=env, timeout=360):
                return dict(status="BLOCKED", reason="Chromium installation unavailable")
            script = ("from playwright.sync_api import sync_playwright\n"
                      "with sync_playwright() as driver:\n    driver.request.new_context().dispose()\n    print(driver.chromium.executable_path)")
            binary = Path(subprocess.check_output([py, "-I", "-X", "utf8", "-c", script],
                          stderr=subprocess.DEVNULL, env=env, timeout=30).decode("utf8").strip())
            if axe is None:
                try:
                    axe = temporary_axe(temp)
                except (OSError, ValueError):
                    return dict(status="BLOCKED", reason="Pinned axe-core package unavailable or changed")
        if not axe or not axe.is_file() or sha(axe) != AXE_SHA256:
            return dict(status="BLOCKED", reason="Supply --axe with the pinned axe-core 4.14.1 script")
        check = out / "browser-readiness.json"
        rc = command([py, "-B", DIST / "readiness.py", "--json", "--browser", binary], check, env=env)
        caps = json.loads(check.read_bytes())["checks"]
        if rc not in (0, 2) or any(caps[name]["status"] != "PASS" for name in ("playwright", "pillow", "chromium")):
            return dict(status="BLOCKED", reason="Browser prerequisites unavailable")
        folder = out / "browser"
        if command([py, "-B", DIST / "examples/playtest/run_pilot.py", "--browser", binary, "--out", folder],
                   out / "browser.log", env=env, timeout=900):
            return dict(status="FAIL", reason="Pilot did not complete its controls")
        info = json.loads((folder / "summary.json").read_bytes())
        if (info["version"] != VERSION or info["matrix"]["phase"] != "FAILED"
                or info["closure"]["phase"] != "REVIEW" or not info["coordinator_rechecked"]
                or not info["frame_substitution_rejected"] or not info["frame_deletion_rejected"]
                or any(info[k]["model_calls"] for k in ("matrix", "closure"))):
            return dict(status="FAIL", reason="Incomplete pilot")
        run = info["closure"]["receipts"][-1]
        trace = json.loads((folder / "closure/runs" / run / "WebClean/trace.json").read_bytes())
        flight = out / "flight"
        if command([py, "-B", DIST / "examples/flight/run.py", "--browser", binary, "--out", flight],
                   out / "flight.log", env=env, timeout=240):
            return dict(status="FAIL", reason="Flight controls did not complete")
        result = json.loads((flight / "summary.json").read_bytes())
        expected = {"clean": [], "stuck": ["blur-release"], "reversed": ["roll-state", "roll-frame"],
                    "frozen": ["roll-frame"], "repeat": []}
        if (result["status"] != "PASS" or result["model_calls"] != 0 or result["cases"] != expected
                or result["browser_sha256"] != info["browser_sha256"] or not result["captures_rechecked"]):
            return dict(status="FAIL", reason="Incomplete flight controls")
        combat = out / "combat"
        if command([py, "-B", DIST / "examples/combat/run.py", "--browser", binary, "--out", combat],
                   out / "combat.log", env=env, timeout=300):
            return dict(status="FAIL", reason="Combat controls did not complete")
        battle = json.loads((combat / "summary.json").read_bytes())
        if not combat_valid(battle, info["browser_sha256"]):
            return dict(status="FAIL", reason="Incomplete combat controls")
        ui = out / "ui"
        code = command([py, "-B", DIST / "examples/ui/run.py", "--browser", binary,
                        "--axe", axe.resolve(), "--out", ui], out / "ui.log", env=env, timeout=480)
        if code:
            return dict(status="BLOCKED" if code == 2 else "FAIL", reason="UI controls did not complete")
        interface = json.loads((ui / "summary.json").read_bytes())
        if not ui_valid(interface, info["browser_sha256"]):
            return dict(status="FAIL", reason="Incomplete UI or accessibility controls")
        return dict(status="PASS", ui=interface["cases"], ui_captures=interface["captures"], ui_audits=interface["audits"],
                    axe_sha256=AXE_SHA256, flight=result["cases"], version=trace["browser"], packages=info["packages"],
                    combat=battle["cases"], combat_captures=battle["captures"],
                    digest=info["browser_sha256"], matrix=info["matrix"]["checks"],
                    closure=info["closure"]["phase"], captures_rechecked=True)


def disposition(phases):
    required = {"release", "host", "suite", "windows_controls", "upgrade_check", "browser", "source"}
    if set(phases) != required:
        return "HOLD"
    return "GO" if all(p["status"] == "PASS" for p in phases.values()) else "HOLD"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--with-browser", action="store_true", help="Download pinned packages and Chromium in scratch")
    mode.add_argument("--browser", type=Path, help="Existing trusted local browser with dependencies already installed")
    parser.add_argument("--axe", type=Path, help="Pinned local axe-core 4.14.1 script for the UI suite")
    parser.add_argument("--out", type=Path, help="New private folder outside the repository")
    args = parser.parse_args()
    if sys.platform != "win32" or sys.version_info < (3, 12) or not __debug__:
        parser.error("BLOCKED. Run with native Windows Python 3.12+ and assertions enabled.")
    out = (args.out or Path.home() / "Documents/Codex" / ("BH1612-Win-" + uuid.uuid4().hex[:10])).resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    if out.exists() or out.is_relative_to(repo):
        parser.error("Choose a new private evidence directory outside the checkout.")
    out.mkdir(mode=0o700, parents=True)
    # Work only with local history, scratch repos and a synthetic loopback fixture.
    for key in list(os.environ):
        if key.startswith(("GIT_", "BH_", "OPENAI_", "CODEX_", "GH_", "GITHUB_")):
            del os.environ[key]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file",
                      GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", PYTHONDONTWRITEBYTECODE="1",
                      POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off")
    os.chdir(DIST)
    phases = {}

    def stage(name, action):
        started = time.monotonic()
        try:
            row = action()
        except Exception as exc:
            row = dict(status="ERROR", reason=type(exc).__name__, winerror=getattr(exc, "winerror", None))
        phases[name] = dict(row, seconds=round(time.monotonic() - started, 3))
        print(name, json.dumps(phases[name], sort_keys=True), flush=True)

    def release():
        code = command([sys.executable, "-B", "verify_release.py"], out / "release.log")
        return dict(status="PASS" if not code and json.loads((DIST / "release.json").read_bytes())["version"]
                    == VERSION else "FAIL")

    stage("release", release)
    if phases["release"]["status"] != "PASS":
        print("HOLD. Inspect the distribution before executing any checks.", out)
        return 1
    initial = None
    try:
        initial = identity()
    except (OSError, subprocess.SubprocessError):
        pass
    report = readiness.assess(args.browser)
    save(out / "readiness.json", report)
    save(out / "environment.json", dict(python=platform.python_version(), system=platform.platform(),
         source=initial, pwsh=report["checks"]["pwsh"], git=report["checks"]["git"]))
    required = {k: v for k, v in report["checks"].items() if k not in ("playwright", "pillow", "chromium")}
    stage("host", lambda: dict(status="PASS" if all(v["status"] == "PASS" for v in required.values())
                                else "BLOCKED", checks=required))
    stage("suite", lambda: regression(out))
    for name in ("windows_controls", "upgrade_check"):
        stage(name, lambda: supplemental(name, out))
    stage("browser", lambda: browser(out, args.with_browser, args.browser, args.axe))
    stage("source", lambda: dict(status="PASS" if initial and initial["clean"] and initial == identity()
                                  else "BLOCKED", initial=initial))
    verdict = disposition(phases)
    save(out / "summary.json", dict(version=VERSION, phases=phases, verdict=verdict))
    lines = ["# BH Harness 1.6.1.6 Windows validation", "", "**" + verdict + "**", "",
             "| Phase | Result | Seconds |", "| --- | --- | --- |"]
    lines.extend(f"| {key} | {row['status']} | {row['seconds']} |" for key, row in phases.items())
    lines += ["", "See summary.json for counts, test-results.csv for test IDs and suite.log for details.",
              "Initial browser readiness can change in the temporary environment.",
              "Synthetic validation covers only the tested host and revision. Keep raw evidence private.", ""]
    (out / "validation.md").write_text("\n".join(lines), encoding="utf8")
    print(verdict, "Verified evidence files", seal(out), "in", out)
    return 0 if verdict == "GO" else 1


if __name__ == "__main__":
    sys.exit(main())
