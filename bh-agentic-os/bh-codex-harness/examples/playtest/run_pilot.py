"""Exercise two disposable BH plans. No Codex, production game, server or automatic acceptance."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from audit import audit

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
VENDOR = DIST.parent / "benchmarks/bh-codex-harness/v1.3.0"
THREE = "170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa"
PYTHON = [sys.executable, "-B"]
PACKAGE = "Docs/BH/Milestones/M01/r1/package.json"
TOKENS = ["clock-input", "motion-release", "frame-motion", "reject-t9", "accept-t10"]
CASES = {"WebClean": "clean", "WebLate": "late", "WebFrozen": "frozen",
         "WebStuck": "stuck", "RequiresLate": "clean", "CleanRepeat": "clean"}
EXPECTED = {"WebClean": "PASS", "WebLate": "FAIL", "WebFrozen": "FAIL",
            "WebStuck": "FAIL", "RequiresLate": "BLOCKED", "CleanRepeat": "PASS"}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verified_three(path):
    # A Windows checkout may expand LF bytes. Only the exact pinned distribution runs.
    with path.open("rb") as source:
        raw = source.read(1_048_577)
    require(len(raw) <= 1_048_576, "Oversized Three.js input")
    approved = raw.replace(b"\r\n", b"\n")
    require(hashlib.sha256(approved).hexdigest() == THREE, "Three.js does not match the offline fixture")
    return approved


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def package(matrix):
    """The approved fixtures declare observations, never commands or browser paths."""
    m = read(DIST / "examples/lab/package.json")
    m["targets"].append("web")
    m["protected"].append("Tools/Tests")
    m["objective"] = "Exercise local input, simulation ticks, cooldown and rendered motion on a controlled fixture."
    m["non_goals"] = ["No game acceptance, external traffic, hardware benchmark or live account."]
    m["criteria"].append(dict(id="Web", kind="automated", requirement="Input drives simulation and visible motion",
                              expected="Movement stops on release. Reject firing at tick 9 and allow it at tick 10."))
    for name in CASES if matrix else ["WebClean"]:
        m["checks"].append(dict(id=name, criterion="Web", runner=name, profile="milestone",
                                after=["WebLate" if name == "RequiresLate" else "Second"],
                                kind="observations", expect=TOKENS, minimum=len(TOKENS)))
        m["units"][-1]["checks"].append(name)
    return m


def command(root, *args, expected=0):
    result = subprocess.run(args, cwd=root, capture_output=True, timeout=420, stdin=subprocess.DEVNULL)
    if result.returncode != expected:
        detail = (result.stdout + result.stderr).decode("utf-8", "replace")
        raise ValueError(f"{args[1:4]} returned {result.returncode}. {detail[-1200:]}")
    return result.stdout.decode("utf-8")


def configure(game, work, matrix, browser, browser_sha, three):
    def bh(*args, **kw):
        return command(game, *PYTHON, "Tools/BH/bh.py", *args, **kw)

    def git(*args):
        command(game, "git", *args)

    game.mkdir()
    git("init", "-q", "-b", "lab")
    git("config", "core.autocrlf", "false")
    git("config", "core.longpaths", "true")
    options = ["--target", game, "--project", "Lab", "--synthetic", "--platform", "native", "--platform", "web"]
    setup = [*PYTHON, DIST / "install.py"]
    preview = json.loads(command(game, *setup, "preview", *options))
    require(preview["preflight"]["mode"] == "manual", "expected offline synthetic setup")
    command(game, *setup, "apply", *options, "--confirm", preview["token"])
    m = package(matrix)
    save(work / "package.json", m)
    bh("import", work / "package.json")
    save(work / "test-plan.json", json.loads(bh("test-plan", PACKAGE, "--json")))
    shutil.copyfile(DIST / "examples/lab/probe.py", game / "marker.py")
    for name, key in (("ReadMarker", "first"), ("ReadPolicy", "second")):
        bh("bind", name, sys.executable, "--input", "marker.py", "--", "-B", "marker.py", key)
    folder = game / "Tools/Tests/Play"
    folder.mkdir(parents=True)
    for source in [HERE / "probe.py", HERE / "scene.js"]:
        shutil.copyfile(source, folder / source.name)
    (folder / "three.min.js").write_bytes(three)
    inputs = ["Tools/Tests/Play/" + name for name in ("probe.py", "scene.js", "three.min.js")]
    spec = "Tools/Tests/Play/web.evidence.json"
    save(game / spec, dict(version=1, target="web", build=inputs[1],
                           files=["trace.json", "t0.png", "t9.png", "t10.png"]))
    pins = [arg for name in inputs for arg in ("--input", name)]
    for name in CASES if matrix else ["WebClean"]:
        bh("bind", name, sys.executable, *pins, "--evidence", spec, "--timeout", "60", "--", "-B", inputs[0],
           "--case", CASES[name], "--browser", browser, "--browser-sha256", browser_sha, "--three", folder / "three.min.js")
    git("add", "-f", "Tools/Tests/Play")
    git("add", "-A")
    git("-c", "user.name=Lab", "-c", "user.email=lab@example.invalid", "commit", "-qm", "Synthetic inputs")
    bh("preflight")
    bh("plan", PACKAGE)
    state = read(game / ".bh/runtime/active.json")["data"]["state"]
    bh("approve", "--plan", state["plan"], "--by", "FixtureProducer", "--source", "Synthetic lab only")
    bh("begin")
    return bh


def check_frames(folder, name):
    """Prove that the separate auditor rejects both forms of damage on a copy."""
    audit(folder, name)
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / folder.name
        shutil.copytree(folder, clone)
        image = clone / name / "t10.png"
        for change in ("substitute", "remove"):
            if change == "substitute":
                image.write_bytes((clone / name / "t0.png").read_bytes())
            else:
                image.unlink()
            try:
                audit(clone, name)
            except (ValueError, OSError):
                continue
            raise ValueError("Fixture audit missed frame change: " + change)


def check_results(receipt, folder, matrix, browser_sha):
    expected = EXPECTED if matrix else {"WebClean": "PASS"}
    rows = {row["id"]: row for row in receipt["results"]}
    require({k: v["status"] for k, v in rows.items()} == {"First": "PASS", "Second": "PASS", **expected},
            "Unexpected check outcomes. Inspect the saved run.")
    for name, status in expected.items():
        row = rows[name]
        if status == "BLOCKED":
            require(row["exit"] is None and not (folder / name).exists(), "Dependent browser should not launch")
            continue
        trace = audit(folder, name)
        require(trace["mode"] == CASES[name] and trace["browser_sha256"] == browser_sha
                and trace["scene_sha256"] == sha(HERE / "scene.js") and trace["three_sha256"] == THREE,
                "Fixture or executable mismatch for " + name)
        require([(r["tick"], r["presses"], r["shots"], r["ammo"]) for r in trace["adjacent"]]
                == [(0, 1, 1, 2), (9, 2, 1, 2), (11, 3, 2, 1)], "Wrong adjacent-tick control for " + name)
        require(row["exit"] == (0 if status == "PASS" else 1), "Unexpected probe exit for " + name)
        measured = read(folder / name / "result")["observations"]
        require(measured == [t for t in TOKENS if t not in MISSES.get(name, [])],
                "Unexpected, missing or contradictory observations for " + name)
    if matrix:
        require(sha(folder / "WebClean/trace.json") == sha(folder / "CleanRepeat/trace.json"),
                "Repeated clean trace differs")
    return {k: v["status"] for k, v in rows.items()}


MISSES = {"WebLate": ["accept-t10"], "WebFrozen": ["frame-motion"],
          "WebStuck": ["motion-release", "frame-motion"]}


def exercise(work, matrix, browser, browser_sha, three):
    work.mkdir()
    with tempfile.TemporaryDirectory(prefix="bh14-") as tmp:
        game = Path(tmp) / "Game"
        runs = game / ".bh/runtime/runs"
        try:
            bh = configure(game, work, matrix, browser, browser_sha, three)
            for path, content in (("Modules/Actions/marker.txt", "lifecycle"), ("Game/Policy/marker.txt", "title")):
                dest = game / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
                bh("verify", expected=2 if matrix and content == "title" else 0)
            if not matrix:
                bh("verify")  # Final closure must run the browser again.
                bh("check")
                bh("return")
                final = read(game / ".bh/runtime/active.json")["data"]["evidence"][-1]
                frame = runs / final["run"] / "WebClean/t10.png"
                original = frame.read_bytes()
                try:
                    frame.write_bytes((frame.parent / "t0.png").read_bytes())
                    bh("return", expected=2)
                    frame.unlink()
                    bh("check", expected=2)
                finally:
                    frame.write_bytes(original)
                bh("check")
                bh("return")
        finally:
            if runs.is_dir():
                shutil.copytree(runs, work / "runs")
        data = read(game / ".bh/runtime/active.json")["data"]
        state, history = data["state"], data["evidence"]
        require(state["phase"] == ("FAILED" if matrix else "REVIEW") and not data["calls"]
                and not state["acceptance"] and not data["reviews"], "Unexpected plan disposition or calls")
        require(len(history) == (2 if matrix else 3) and len({r["run"] for r in history}) == len(history),
                "Expected fresh receipts on every verification")
        for receipt in history[1:]:
            folder = work / "runs" / receipt["run"]
            require(read(folder / "receipt.json") == receipt and receipt["candidate"] == state["candidate"]
                    and receipt["plan"] == state["plan"], "Unexpected receipt identity")
            outcomes = check_results(receipt, folder, matrix, browser_sha)
        if not matrix:
            check_frames(folder, "WebClean")
        print(work.name, state["phase"], outcomes, flush=True)
        return dict(phase=state["phase"], candidate=state["candidate"], plan=state["plan"], checks=outcomes,
                    receipts=[r["run"] for r in history], model_calls=len(data["calls"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--out", type=Path, required=True, help="New private directory outside the studio repository")
    ap.add_argument("--browser", type=Path, required=True, help="Absolute path to a trusted Chromium executable")
    ap.add_argument("--three", type=Path, default=VENDOR / "three.min.js")
    args = ap.parse_args()
    require(sys.version_info >= (3, 12), "Python 3.12+ required")
    require(args.browser.is_absolute(), "Use a full browser path")
    browser = args.browser.resolve(strict=True)
    require(browser.is_file() and os.access(browser, os.X_OK) and not any(c in str(browser) for c in "{}"),
            "Choose a trusted native Chromium executable")
    three = verified_three(args.three.resolve(strict=True))
    browser_sha = sha(browser)
    out = args.out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    require(not out.is_relative_to(repo) and not out.exists(), "Choose a new folder outside the repo")
    versions = {k: importlib.metadata.version(k) for k in ("playwright", "Pillow")}
    require(versions == {"playwright": "1.62.0", "Pillow": "13.0.0"}, "See the pilot README for pinned versions")
    for key in list(os.environ):
        if key.startswith(("GIT_", "BH_", "OPENAI_", "CODEX_", "GITHUB_", "GH_")):
            os.environ.pop(key)
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file",
                      GIT_TERMINAL_PROMPT="0", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    # Bindings resolve symlinks. Check that the selected interpreter sees the same packages.
    resolved = Path(sys.executable).resolve()
    try:
        check = command(DIST, resolved, "-B", "-c",
                        "import json, playwright.sync_api, PIL.Image; from importlib.metadata import version; "
                        "print(json.dumps({k:version(k) for k in ('playwright','Pillow')}))")
        require(json.loads(check) == versions, "dependency mismatch")
    except ValueError as exc:
        raise ValueError("Pinned Python lacks the exact dependencies. Use venv --copies. See README.") from exc
    command(DIST, *PYTHON, "verify_release.py")
    out.mkdir(mode=0o700, parents=True)
    start = time.monotonic()
    summary = dict(version=read(DIST / "release.json")["version"], synthetic=True, browser_sha256=browser_sha,
                   python=platform.python_version(), packages=versions, three_sha256=THREE,
                   inputs={k: sha(HERE / k) for k in ("probe.py", "scene.js", "audit.py", "run_pilot.py")})
    save(out / "environment.json", summary)
    for group in ("matrix", "closure"):
        summary[group] = exercise(out / group, group == "matrix", browser, browser_sha, three)
    summary.update(adjacent_missed_delay=True, exact_tick_detected_delay=True,
                   frame_substitution_rejected=True, frame_deletion_rejected=True, coordinator_rechecked=True,
                   elapsed_seconds=round(time.monotonic() - start, 3))
    save(out / "summary.json", summary)
    print("Fixture controls passed. No game acceptance. Local evidence:", out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, importlib.metadata.PackageNotFoundError,
            subprocess.SubprocessError) as exc:
        sys.exit("Stopped. " + str(exc))
