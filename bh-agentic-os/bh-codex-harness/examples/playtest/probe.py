"""Local synthetic Three.js/WASM diagnostic. Requires Playwright, Pillow and trusted Chromium."""
import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path

THREE_SHA256 = "170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa"
SCENE = Path(__file__).with_name("scene.js")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--case", required=True, choices=("clean", "late", "frozen", "stuck"))
    parser.add_argument("--three", required=True, type=Path)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--browser-sha256", help="Expected hash of the reviewed executable")
    return parser.parse_args()


def capture(page, out, label):
    from PIL import Image

    sample = page.evaluate("lab.read()")
    png = page.screenshot(type="png")
    with (out / (label + ".png")).open("xb") as stream:
        stream.write(png)
    image = Image.open(io.BytesIO(png)).convert("RGB")
    if image.size != (400, 200):
        raise ValueError("unexpected viewport")
    columns = [i for i in range(400) if image.getpixel((i, 100)) == (72, 232, 204)]
    sample.update(frame=label, center=sum(columns) / len(columns) if columns else None,
                  pixels=len(columns), sha256=hashlib.sha256(png).hexdigest())
    return sample


def exercise(args, out, browser_hash, three, scene):
    from playwright.sync_api import sync_playwright

    errors = []
    with sync_playwright() as p:
        # Software rendering is confined to this offline fixture. It cannot measure hardware FPS.
        browser = p.chromium.launch(executable_path=str(args.browser),
                                    args=["--use-gl=angle", "--use-angle=swiftshader",
                                          "--enable-unsafe-swiftshader"])
        def fresh_page():
            page = browser.new_page(viewport={"width": 400, "height": 200}, offline=True,
                                    device_scale_factor=1, service_workers="block")
            page.set_default_timeout(5000)
            page.on("pageerror", lambda e: errors.append("page error"))
            page.on("console", lambda msg: errors.append("console error") if msg.type == "error" else None)
            page.evaluate("(mode) => {window.labMode = mode}", args.case)
            page.add_script_tag(content=three.decode("utf8"))
            page.add_script_tag(content=scene.decode("utf8"))
            return page

        try:
            # Use an independent reset. Firing at tick 10 changes the next cooldown.
            coarse = fresh_page()
            adjacent = []
            for steps in (0, 9, 2):
                coarse.evaluate("(n) => lab.step(n)", steps)
                coarse.keyboard.press("Space")
                adjacent.append(coarse.evaluate("lab.read()"))
            coarse.close()
            page = fresh_page()
            page.keyboard.press("Space")
            a = capture(page, out, "t0")
            page.keyboard.down("d")
            try:
                page.evaluate("lab.step(9)")
            finally:
                page.keyboard.up("d")
            page.keyboard.press("Space")
            b = capture(page, out, "t9")
            page.evaluate("lab.step(1)")
            page.keyboard.press("Space")
            c = capture(page, out, "t10")
            return dict(browser=browser.version, browser_sha256=browser_hash,
                        gpu=page.evaluate("lab.gpu"), three=page.evaluate("THREE.REVISION"),
                        three_sha256=THREE_SHA256, scene_sha256=hashlib.sha256(scene).hexdigest(),
                        mode=args.case, samples=[a, b, c], adjacent=adjacent, errors=errors)
        finally:
            browser.close()


def assertions(trace):
    a, b, c = rows = trace["samples"]
    return {
        "clock-input": [(s["tick"], s["presses"]) for s in rows] == [(0, 1), (9, 2), (10, 3)]
                       and not trace["errors"],
        "motion-release": [s["x"] for s in rows] == [-4, 0.5, 0.5] and not b["right"] and not c["right"],
        "frame-motion": all(s["pixels"] == 30 and s["center"] == x
                            for s, x in zip(rows, (119.5, 209.5, 209.5))),
        "reject-t9": [(s["ammo"], s["shots"]) for s in (a, b)] == [(2, 1), (2, 1)],
        "accept-t10": (c["ammo"], c["shots"]) == (1, 2),
    }


def main():
    args = arguments()
    out = Path(os.environ["BH_RUN"])
    result = Path(os.environ["BH_RESULT"])
    if not out.is_dir() or out.is_symlink() or result != out / "result":
        raise ValueError("expected a new BH_RUN folder and BH_RESULT under it")
    if not args.browser.is_absolute() or not args.browser.is_file():
        raise ValueError("supply a trusted, absolute browser path")
    three = args.three.read_bytes()
    if hashlib.sha256(three).hexdigest() != THREE_SHA256:
        raise ValueError("Three.js r160 hash mismatch")
    with args.browser.open("rb") as stream:
        browser_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    if args.browser_sha256 and browser_hash != args.browser_sha256:
        raise ValueError("browser hash mismatch")
    trace = exercise(args, out, browser_hash, three, SCENE.read_bytes())
    checks = assertions(trace)
    raw = json.dumps(trace, indent=2).encode("utf8")
    with (out / "trace.json").open("xb") as stream:
        stream.write(raw)
    with result.open("x", encoding="utf8") as stream:
        json.dump({"observations": [k for k, v in checks.items() if v]}, stream)
    sys.path.insert(0, str(Path("Tools/BH").resolve()))
    from evidence import write_manifest
    write_manifest(SCENE)
    print(json.dumps(checks))
    print("trace-sha256", hashlib.sha256(raw).hexdigest())
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
