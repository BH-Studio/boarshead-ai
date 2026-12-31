"""Exercise a local flight HUD, modal navigation and saved settings in Chromium."""
import argparse
import importlib.metadata
import io
import json
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import ui_check as driver
from common import digest, require, sha
del sys.path[0]

PACKAGES = {"playwright": "1.62.0", "Pillow": "13.0.0"}
AXE_SHA256 = "29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c"
ORIGIN = "https://pilot.invalid/"
FILES = {"index.html": "text/html", "flight.js": "application/javascript", "flight.css": "text/css"}
VIEWS = {"portrait": (390, 844), "wide": (1260, 540)}
EXPECTED = {
    "clean": [], "repeat": [], "portrait": [], "wide": [],
    "stale": ["impact.text"],
    "overlap": ["menu.spacing"],
    "name": ["menu.restart", "menu.spacing"],
    "focus": ["resume.focus"],
    "leak": ["preferences.shots"],
    "persistence": ["reload.contrast", "reload.scale"],
}


def fixture_hash():
    return digest({name: sha(HERE / name) for name in FILES})


def checkpoints(axe=False):
    """The scenario and every expected value stay in the trusted runner."""
    steps = []
    def add(name, actions, **checks):
        if axe and name in ("start", "menu", "preferences"):
            checks["axe"] = ["axe", 0]
        steps.append(dict(id=name, actions=actions, checks=checks))
    add("start", [],
        text=["text", "status", "Hull", "100%"], value=["state", "hull", 100],
        label=["inside", "status", "Hull", True], fire=["inside", "button", "Fire", True],
        separation=["separate", "button", "Fire", "button", "Take hit", True])
    add("impact", [["hover", "button", "Fire"], ["click", "button", "Fire"], ["press", "h"]],
        text=["text", "status", "Hull", "90%"], value=["state", "hull", 90],
        pulses=["text", "status", "Pulses", "11"], shots=["state", "shots", 1])
    add("menu", [["press", "Escape"]],
        dialog=["visible", "dialog", "Flight menu", True],
        focus=["focus", "button", "Resume flight", True],
        restart=["visible", "button", "Restart exercise", True],
        spacing=["separate", "button", "Settings", "button", "Restart exercise", True])
    add("navigate", [["pad", "down"]], focus=["focus", "button", "Settings", True])
    add("settings", [["pad", "confirm"]],
        dialog=["visible", "dialog", "Settings", True],
        focus=["focus", "checkbox", "High contrast", True],
        contrast=["checked", "checkbox", "High contrast", False])
    add("preferences", [["press", "Space"], ["press", "Tab"], ["pad", "right"]],
        focus=["focus", "slider", "HUD scale", True],
        contrast=["checked", "checkbox", "High contrast", True],
        scale=["value", "slider", "HUD scale", "110"], shots=["state", "shots", 1],
        panel=["inside", "dialog", "Settings", True])
    add("back", [["pad", "back"]], focus=["focus", "button", "Settings", True])
    add("resume", [["press", "Escape"]], dialog=["visible", "dialog", "Flight menu", False],
        focus=["focus", "button", "Fire", True], value=["state", "hull", 90])
    add("reload", [["reload"], ["click", "button", "Menu"], ["press", "Tab"], ["press", "Enter"]],
        contrast=["checked", "checkbox", "High contrast", True],
        scale=["value", "slider", "HUD scale", "110"])
    return steps


def viewport(case):
    width, height = VIEWS.get(case, (960, 540))
    return dict(width=width, height=height)


def play(browser, request, steps, assets, axe):
    """Serve the three known assets entirely in memory. Reject unexpected requests."""
    errors = []
    context = browser.new_context(viewport=request["viewport"], offline=True, service_workers="block",
                                  device_scale_factor=1, reduced_motion="reduce")
    def respond(route):
        url = route.request.url
        name = url.removeprefix(ORIGIN)
        if route.request.method != "GET" or url != ORIGIN + name or name not in assets:
            errors.append("external or unlisted request")
            route.abort()
        else:
            route.fulfill(body=assets[name], content_type=FILES[name] + "; charset=utf-8")
    try:
        context.route("**/*", respond)
        context.add_init_script("window.name=" + json.dumps(request["mode"]))
        page = context.new_page()
        page.on("pageerror", lambda exc: errors.append("page error"))
        page.set_default_timeout(5000)
        page.goto(ORIGIN + "index.html")
        raw, images = driver.drive(page, steps, request,
                                   read=lambda: page.evaluate("pilot.read()"),
                                   pad=lambda action: page.evaluate("action => pilot.command(action)", action),
                                   axe=axe, axe_sha256=AXE_SHA256 if axe else None)
        require(len(context.pages) == 1 and page.url == ORIGIN + "index.html", "unexpected page change")
    finally:
        context.close()
    require(not errors, "flight page failed or attempted an unexpected request")
    return raw, images


def save(file, data):
    with file.open("xb") as stream:
        stream.write(data)


def recheck(directory, request, trace_sha):
    """Reopen the exact bundle after shutdown. Require the recorded size for every PNG."""
    steps = checkpoints(request["axe_sha256"] is not None)
    names = {"frame-" + s["id"] + ".png" for s in steps}
    members = names | {"trace.json"}
    require(not directory.is_symlink() and {p.name for p in directory.iterdir()} == members, "wrong UI membership")
    for p in directory.iterdir():
        require(not p.is_symlink() and p.is_file() and p.stat().st_nlink == 1 and p.stat().st_size <= 8*1024**2,
                "invalid UI evidence file")
    raw = (directory / "trace.json").read_bytes()
    require(digest(raw) == trace_sha, "changed UI trace")
    images = {name: (directory / name).read_bytes() for name in names}
    outcome = driver.evaluate(steps, request, raw, images)
    size = request["viewport"]
    require(size == outcome.metrics["viewport"] and request["axe_sha256"] == outcome.metrics["axe_sha256"],
            "wrong UI viewport or scanner")
    from PIL import Image
    for frame in images.values():
        with Image.open(io.BytesIO(frame), formats=["PNG"]) as image:
            require(image.size == (size["width"], size["height"]), "wrong UI frame dimensions")
            image.verify()
    return outcome


def run(out, binary, axe_file):
    versions = {name: importlib.metadata.version(name) for name in PACKAGES}
    if versions != PACKAGES:
        raise ImportError("install the pinned browser dependencies")
    from playwright.sync_api import sync_playwright
    assets = {name: (HERE / name).read_bytes() for name in FILES}
    build = digest({name: digest(data) for name, data in assets.items()})
    axe = None
    if axe_file is not None:
        require(axe_file.is_absolute() and axe_file.is_file() and 0 < axe_file.stat().st_size <= 2**20,
                "use an absolute reviewed axe.min.js file")
        axe = axe_file.read_bytes()
        require(digest(axe) == AXE_SHA256, "axe-core pin mismatch")
    report = dict(version=1, session=uuid.uuid4().hex, packages=versions, model_calls=0,
                  browser_sha256=sha(binary), driver_sha256=sha(Path(driver.__file__)),
                  client_sha256=build, axe_sha256=AXE_SHA256 if axe else None, cases={}, traces={}, audits={})
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=str(binary))
        try:
            report["browser"] = browser.version
            for case in EXPECTED:
                mode = "clean" if case in ("repeat", "portrait", "wide") else case
                scan = axe if mode == "clean" else None
                request = dict(session=report["session"], case=case, mode=mode, build=build,
                               viewport=viewport(case), axe_sha256=AXE_SHA256 if scan else None)
                raw, images = play(browser, request, checkpoints(bool(scan)), assets, scan)
                folder = out / case
                folder.mkdir()
                save(folder / "trace.json", raw)
                for name, image in images.items():
                    save(folder / name, image)
                report["traces"][case] = dict(request=request, sha256=digest(raw))
        finally:
            browser.close()
    for case, trace in report["traces"].items():
        outcome = recheck(out / case, trace["request"], trace["sha256"])
        report["cases"][case] = outcome.failed
        report["audits"][case] = outcome.metrics["audits"]
        print(case, len(outcome.passed), "passed", outcome.failed, flush=True)
    require(sha(binary) == report["browser_sha256"] and sha(Path(driver.__file__)) == report["driver_sha256"]
            and fixture_hash() == build and (not axe or sha(axe_file) == AXE_SHA256), "pilot inputs changed")
    report.update(status="PASS" if report["cases"] == EXPECTED else "FAIL",
                  captures_rechecked=True, captures=len(checkpoints())*len(EXPECTED), axe_checked=bool(axe))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--browser", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--axe", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    if args.out.is_symlink() or out.exists() or out.is_relative_to(repo):
        parser.error("use a fresh output folder outside the repository")
    if not args.browser.is_absolute() or not args.browser.is_file():
        parser.error("supply an absolute Chromium path")
    out.mkdir(mode=0o700, parents=True)
    try:
        report = run(out, args.browser, args.axe)
    except ImportError as exc:
        report = dict(status="BLOCKED", reason=str(exc)[:300])
    except Exception as exc:
        report = dict(status="ERROR", reason=str(exc)[:300])
    save(out / "summary.json", json.dumps(report, indent=2).encode())
    print("UI", report["status"], report.get("reason", report.get("captures")),
          "axe-core" if report.get("axe_checked") else "axe-core not checked")
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "ERROR": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
