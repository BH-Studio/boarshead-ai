"""Play a short Three.js combat sequence with the same driver a game can bind."""
import argparse
import importlib.metadata
import io
import json
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
sys.path[:0] = [str(DIST / "project-template/Tools/BH"), str(HERE.parent / "playtest")]
import browser_check as driver
from common import digest, require, sha
from run_pilot import THREE, VENDOR, verified_three
del sys.path[:2]

PACKAGES = {"playwright": "1.62.0", "Pillow": "13.0.0"}
CLIENT = HERE / "client.js"


def checkpoints():
    """Independent expected measurements. Never send them to the browser."""
    rows = []
    events = ""
    def add(label, actions, key, state, camera, ship, target, hull_bar, tracer=False, hit=False):
        nonlocal events
        if key:
            events = (events + f" +{key} -{key}").strip()
        tick, x, ammo, active, hits, hull = state
        rows.append(dict(id=label, actions=actions,
                         input=dict(events=events, focused=True, right=False),
                         state=dict(tick=tick, x=x, ammo=ammo, active=active, hits=hits, hull=hull),
                         camera=dict(x=camera),
                         pixels=dict(ship=ship, target=target, damaged=hit, bar=hull_bar, tracer=tracer)))
    initial = (0, 0, 2, False, 0, 100)
    shot = (3, 32, 1, True, 0, 100)
    damage = (4, 32, 1, False, 1, 90)
    add("start", [], None, initial, 0, 96, 224, 100)
    add("move", [["down", "d"], ["step", 2], ["up", "d"]], "KeyD",
        (2, 32, 2, False, 0, 100), 16, 112, 208, 100)
    add("fire", [["press", "Space"], ["step", 1]], "Space", shot, 16, 112, 208, 100, tracer=True)
    add("hidden", [["press", "v"]], "KeyV", shot, 16, 112, 208, 100)
    add("impact", [["step", 1]], None, damage, 16, 112, 208, 90, hit=True)
    add("detach", [["press", "h"]], "KeyH", damage, 16, 112, 208, 0, hit=True)
    add("attach", [["press", "h"]], "KeyH", damage, 16, 112, 208, 90, hit=True)
    add("idle", [["step", 1]], None, (5, 32, 1, False, 1, 90), 16, 112, 208, 90, hit=True)
    add("restart", [["press", "r"]], "KeyR", initial, 0, 96, 224, 100)
    return rows


MID = ("move", "fire", "hidden", "impact", "detach", "attach", "idle")
EXPECTED = {
    "clean": [],
    "frozen": [s + ".pixels" for s in MID],
    "camera": [s + "." + g for s in MID for g in ("camera", "pixels")],
    "lost": [s + "." + g for s in MID[3:] for g in ("state", "pixels")],
    "stale": ["attach.pixels", "idle.pixels"],
    "restart": ["restart.state"],
    "repeat": []
}


def pixels(raw):
    """Measure projected positions, solid marker areas and the HUD independently of client data."""
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as src:
        require(src.format == "PNG" and src.size == (320, 192), "wrong combat viewport")
        image = src.convert("RGB")
    counts = dict((rgb, n) for n, rgb in image.getcolors(320 * 192))
    line = [image.getpixel((x, 96)) for x in range(320)]

    def center(rgb, width, height):
        if counts.get(rgb) != width * height or rgb not in line:
            return -1
        left = line.index(rgb)
        if line[left:left+width] != [rgb] * width:
            return -1
        return left + width // 2

    pink, blue, orange, yellow, green = ((255, 64, 124), (117, 188, 255), (255, 140, 66),
                                          (255, 218, 69), (92, 255, 136))
    damaged = bool(counts.get(orange))
    target = -1 if damaged and counts.get(blue) else center(orange if damaged else blue, 20, 20)
    bar = counts.get(green, 0) // 8
    if counts.get(green, 0) != 8 * bar or (bar and (bar > 100 or
            any(image.getpixel((x, 24)) != green for x in range(110, 110 + bar)))):
        bar = -1
    return dict(ship=center(pink, 12, 8), target=target, damaged=damaged,
                bar=bar, tracer=bool(counts.get(yellow)))


def play(browser, mode, request, three, client):
    context = browser.new_context(viewport={"width": 320, "height": 192}, offline=True,
                                  device_scale_factor=1, service_workers="block")
    errors = []
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: errors.append(str(e)[:160]))
        page.on("console", lambda msg: errors.append("console error") if msg.type == "error" else None)
        page.set_content('<!doctype html><body></body>')
        page.evaluate("mode => {window.name = mode}", mode)
        page.add_script_tag(content=three)
        page.add_script_tag(content=client)
        page.locator("canvas").focus()
        raw, images = driver.drive(page, checkpoints(), request,
                                   advance=lambda n: page.evaluate("n => rangeTest.advance(n)", n),
                                   read=lambda: page.evaluate("rangeTest.read()"))
        gpu = page.evaluate("rangeTest.gpu")
    finally:
        context.close()
    require(not errors, "browser errors during combat")
    return raw, images, gpu


def save(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def recheck(directory, request, trace_sha):
    """Only load the expected members. Re-measure all retained PNGs after browser shutdown."""
    steps = checkpoints()
    names = {"frame-" + s["id"] + ".png" for s in steps}
    require(not directory.is_symlink() and {p.name for p in directory.iterdir()} == names | {"trace.json"},
            "wrong capture membership")
    for name in names | {"trace.json"}:
        file = directory / name
        require(not file.is_symlink() and file.is_file() and file.stat().st_nlink == 1 and
                file.stat().st_size <= 2**20, "invalid capture")
    raw = (directory / "trace.json").read_bytes()
    require(digest(raw) == trace_sha, "changed combat trace")
    images = {name: (directory / name).read_bytes() for name in names}
    return driver.evaluate(steps, request, raw, images, pixels)


def run(out, binary, library):
    three, client = verified_three(library), CLIENT.read_bytes()
    versions = {name: importlib.metadata.version(name) for name in PACKAGES}
    require(versions == PACKAGES, "install the pinned browser dependencies")
    from playwright.sync_api import sync_playwright
    report = dict(version=1, session=uuid.uuid4().hex, browser_sha256=sha(binary), packages=versions,
                  three_sha256=THREE, client_sha256=digest(client), driver_sha256=sha(Path(driver.__file__)),
                  cases={}, traces={}, model_calls=0)
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=str(binary), args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        report["browser"] = browser.version
        try:
            for case in EXPECTED:
                folder = out / case
                folder.mkdir()
                mode = "clean" if case == "repeat" else case
                request = dict(session=report["session"], case=case, mode=mode, build=report["client_sha256"])
                raw, images, gpu = play(browser, mode, request, three.decode(), client.decode())
                require(report.setdefault("gpu", gpu) == gpu, "renderer changed")
                save(folder / "trace.json", raw)
                for name, data in images.items():
                    save(folder / name, data)
                report["traces"][case] = dict(request=request, sha256=digest(raw))
        finally:
            browser.close()
    for case, row in report["traces"].items():
        outcome = recheck(out / case, row["request"], row["sha256"])
        report["cases"][case] = outcome.failed
        print(case, outcome.failed, flush=True)
        if outcome.failed != EXPECTED[case]:
            print("Measured markers", outcome.metrics, flush=True)
    require(sha(binary) == report["browser_sha256"] and sha(CLIENT) == report["client_sha256"]
            and sha(Path(driver.__file__)) == report["driver_sha256"] and verified_three(library) == three,
            "tool or fixture changed")
    report.update(status="PASS" if report["cases"] == EXPECTED else "FAIL",
                  captures_rechecked=True, captures=len(EXPECTED)*len(checkpoints()))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--browser", type=Path, required=True)
    parser.add_argument("--three", type=Path, default=VENDOR / "three.min.js")
    args = parser.parse_args()
    out = args.out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    if out.exists() or out.is_relative_to(repo):
        parser.error("use a fresh directory outside the repository")
    if not args.browser.is_absolute() or not args.browser.is_file():
        parser.error("supply a trusted absolute Chromium path")
    out.mkdir(mode=0o700, parents=True)
    try:
        report = run(out, args.browser, args.three)
    except (ImportError, importlib.metadata.PackageNotFoundError) as error:
        report = dict(status="BLOCKED", reason=str(error))
    except Exception as error:
        report = dict(status="ERROR", reason=str(error)[:500])
    save(out / "summary.json", json.dumps(report, indent=2).encode())
    print("Combat", report["status"], report.get("reason", report.get("captures")), flush=True)
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "ERROR": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
