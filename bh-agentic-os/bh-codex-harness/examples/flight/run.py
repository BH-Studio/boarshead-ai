"""Offline flight controls lab. Drive a synthetic Three.js client through native browser events."""
import argparse
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "playtest"))
from run_pilot import THREE, VENDOR, require, save, sha, verified_three
sys.path.pop(0)

EXPECTED = {"clean": [], "stuck": ["blur-release"], "reversed": ["roll-state", "roll-frame"],
            "frozen": ["roll-frame"], "repeat": []}
CAPABILITIES = ["trusted-keyboard", "frame-focus", "pointer-lock", "state", "png"]


def near(actual, expected):
    return len(actual) == len(expected) and all(type(a) in (int, float) and abs(a-b) < 1e-6
                                               for a, b in zip(actual, expected))


def orientation(row, turned):
    q = [0, 0, 0.5 ** 0.5, 0.5 ** 0.5] if turned else [0, 0, 0, 1]
    return ((near(row["q"], q) or near(row["q"], [-n for n in q]))
            and near(row["forward"], [0, 0, -1])
            and near(row["up"], [-1, 0, 0] if turned else [0, 1, 0])
            and near(row["right"], [0, 1, 0] if turned else [1, 0, 0]))


def assertions(trace):
    held, away = trace["held"], trace["away"]
    start, roll, end = frames = trace["frames"]
    events = trace["released"]["events"]
    locks = [e["name"] for e in events if e["name"] in ("lock", "unlock", "lock-error")]
    keys = [e["name"] for e in events if e["name"].startswith(("down-", "up-"))]
    return {
        "trusted-input": (all(e["trusted"] for e in events) and not trace["errors"]
                          and keys == ["down-KeyW", "down-KeyQ", "up-KeyQ", "down-KeyE", "up-KeyE",
                                       "down-KeyX", "up-KeyX", "down-KeyX", "up-KeyX"]),
        "frame-focus": (held["focused"] and held["thrust"] and not away["focused"]
                        and away["events"][-1]["name"] == "blur" and start["focused"]),
        "blur-release": not away["thrust"],
        "pointer-cycle": (locks == ["lock", "unlock", "lock", "unlock"]
                          and all(f["locked"] for f in frames) and not trace["released"]["locked"]),
        "roll-state": orientation(start, False) and orientation(roll, True) and orientation(end, False),
        "roll-frame": ([f["marker"] for f in frames] ==
                       [[127.5, 63.5, 96], [63.5, 127.5, 96], [127.5, 63.5, 96]]),
    }


def marker(png):
    from PIL import Image
    image = Image.open(io.BytesIO(png)).convert("RGB")
    require(image.size == (256, 256), "Unexpected flight viewport")
    points = [(x, y) for y in range(256) for x in range(256)
              if image.getpixel((x, y)) == (255, 64, 124)]
    return [sum(axis)/len(points) for axis in zip(*points)] + [len(points)] if points else []


def recheck(directory, expected, session):
    """Recheck the retained trace and its three captures after browser cleanup."""
    raw = (directory / "trace.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, "Flight trace changed")
    trace = json.loads(raw)
    require(trace["case"] == directory.name and trace["session"] == session, "Wrong flight session")
    labels = ("start", "roll", "end")
    require([f["label"] for f in trace["frames"]] == list(labels), "Wrong flight captures")
    for label, frame in zip(labels, trace["frames"]):
        require(sha(directory / (label + ".png")) == frame["sha256"], "Flight capture changed")


def exercise(browser, out, mode, three, client):
    context = browser.new_context(viewport={"width": 400, "height": 256}, offline=True,
                                  device_scale_factor=1, service_workers="block")
    errors = []
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda exc: errors.append(str(exc)[:160]))
        page.set_content(f'<body style="margin:0;overflow:hidden"><iframe name="{mode}" srcdoc="<!doctype html><body>" '
                         'style="border:none;width:256px;height:256px"></iframe>'
                         '<button style="position:absolute;left:270px;top:100px">Outside</button></body>')
        frame = page.frame(name=mode)
        frame.add_script_tag(content=three)
        frame.add_script_tag(content=client)
        canvas = frame.locator("canvas")

        def read():
            return frame.evaluate("readFlight()")

        def capture(label):
            sample = read()
            raw = page.screenshot(clip=dict(x=0, y=0, width=256, height=256))
            with (out / (label + ".png")).open("xb") as stream:
                stream.write(raw)
            return dict(sample, marker=marker(raw), sha256=hashlib.sha256(raw).hexdigest(), label=label)

        def lock(want):
            previous = len(read()["events"])
            if want:
                canvas.click()
            else:
                page.keyboard.press("x")
            frame.wait_for_function("""([want, previous]) => readFlight().events.slice(previous).some(
                e => e.name === 'lock-error' || e.name === (want ? 'lock' : 'unlock'))""",
                                    arg=[want, previous], timeout=2500)
            require(read()["locked"] == want, "Pointer lock unavailable")

        canvas.focus()
        page.keyboard.down("w")
        try:
            held = read()
            page.locator("button").click()
        finally:
            page.keyboard.up("w")
        away = read()
        lock(True)
        start = capture("start")
        page.keyboard.press("q")
        roll = capture("roll")
        page.keyboard.press("e")
        end = capture("end")
        lock(False)
        lock(True)
        lock(False)
        return dict(mode=mode, held=held, away=away, frames=[start, roll, end], released=read(), errors=errors)
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--browser", type=Path, required=True)
    parser.add_argument("--three", type=Path, default=VENDOR / "three.min.js")
    args = parser.parse_args()
    require(args.browser.is_absolute() and args.browser.is_file(), "Supply a trusted absolute browser path")
    out = args.out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    require(not out.is_relative_to(repo) and not out.exists(), "Use a new private directory outside the repo")
    three = verified_three(args.three)
    client = (HERE / "client.js").read_bytes()
    versions = {k: importlib.metadata.version(k) for k in ("playwright", "Pillow")}
    require(versions == {"playwright": "1.62.0", "Pillow": "13.0.0"}, "Install the pinned browser dependencies")
    from playwright.sync_api import sync_playwright
    out.mkdir(mode=0o700, parents=True)
    summary = dict(session=uuid.uuid4().hex, browser_sha256=sha(args.browser), packages=versions,
                   client_sha256=hashlib.sha256(client).hexdigest(), three_sha256=THREE,
                   capabilities=CAPABILITIES, cases={}, traces={}, model_calls=0)
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=str(args.browser), args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        summary["browser"] = browser.version
        try:
            for case in EXPECTED:
                directory = out / case
                directory.mkdir()
                trace = exercise(browser, directory, "clean" if case == "repeat" else case,
                                 three.decode("utf8"), client.decode("utf8"))
                trace.update(session=summary["session"], case=case)
                gpu = trace["held"]["gpu"]
                require(summary.setdefault("gpu", gpu) == gpu, "Renderer changed during pilot")
                save(directory / "trace.json", trace)
                summary["traces"][case] = sha(directory / "trace.json")
                failures = [name for name, ok in assertions(trace).items() if not ok]
                summary["cases"][case] = failures
                print(case, failures, flush=True)
                if failures != EXPECTED[case]:
                    print("Flight diagnostics", trace["released"]["events"], trace["errors"],
                          [f["marker"] for f in trace["frames"]], flush=True)
        finally:
            browser.close()
    for case, expected in summary["traces"].items():
        recheck(out / case, expected, summary["session"])
    require(sha(args.browser) == summary["browser_sha256"], "Browser changed during pilot")
    summary["captures_rechecked"] = True
    summary["status"] = "PASS" if summary["cases"] == EXPECTED else "FAIL"
    save(out / "summary.json", summary)
    return int(summary["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
