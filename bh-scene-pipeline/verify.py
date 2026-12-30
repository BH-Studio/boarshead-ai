"""Run the pilot against generated, Blender-backed or Unreal-captured inputs."""

import argparse
import json
import math
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

from bhscene import bundle, fixture, __version__
from bhscene.io import check, decode, read, sha

ROOT = Path(__file__).resolve().parent


def args():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--module", type=Path, help="Blender module folder for synthetic placement")
    inputs.add_argument("--sources", type=Path, help="Unreal smoke folder with base, repeat, edited")
    parser.add_argument("--out", type=Path, required=True, help="new private run directory")
    parser.add_argument("--reader", type=Path, help="compiled C++ reader")
    parser.add_argument("--browser", action="store_true", help="also require the installed browser test")
    return parser.parse_args()


def execute(command, data=None):
    proc = subprocess.run(command, input=data, capture_output=True, timeout=120)
    if proc.returncode:
        error = proc.stderr.decode(errors="replace")
        if "Executable doesn't exist" in error or "ERR_MODULE_NOT_FOUND" in error:
            raise FileNotFoundError(error)
        raise ValueError(error or f"consumer exit {proc.returncode}")
    return decode(proc.stdout)


def match(actual, expected, key):
    check(math.dist(actual, expected) <= 0.001, f"{key} mismatch: {actual} vs {expected}")


def cross_check(client, server):
    for uid, field in [("spawn_a", "spawn"), ("dock_a", "dock")]:
        match(client[field], server["markers"][uid]["position"], uid)
    for p in client["placements"]:
        other = server["placements"][p["id"]]
        match(p["center"], other["position"], p["id"])
        match(p["front"], other["front"], p["id"] + " front")
    match(client["hit"]["point"], server["hit"]["point"], "collision")
    check(client["miss"] is None and server["miss"] is None, "unexpected collision")


def reference_check(scene, reference):
    """Compare adapters with the fixture independently of triangle order and padding."""
    for group in ("assets", "placements", "markers", "collisions"):
        for row, expected in zip(scene[group], reference[group], strict=True):
            for field, value in expected.items():
                if field == "rotation":
                    q = row[field]
                    match(q if q[3] >= 0 else [-n for n in q], value, row["id"]+" rotation")
                elif isinstance(value, list):
                    match(row[field], value, row["id"]+" "+field)
                else:
                    check(row[field] == value, row["id"]+" "+field)


def check_capture(folder):
    """Cross-check recorded editor metadata. Cannot authenticate a host or operator."""
    editor = decode(read(folder, "editor.json"))
    check(editor["adapter"] == "unreal" and editor["exporter"] == __version__, "wrong editor adapter")
    check(editor["restored"] is True, "marker restoration not confirmed")
    check(editor["repeatByteDifferences"] == [],
          f"non-repeatable editor capture: {editor['repeatByteDifferences']}")
    check(editor["route"] in ("unreal", "blender"), "unknown editor route")
    check(set(editor["elapsedMs"]) == {"base", "repeat", "edited"}, "missing editor timing")
    for name, elapsed in editor["elapsedMs"].items():
        check(type(elapsed) in (float, int) and elapsed >= 0, "invalid editor timing")
        source = decode(read(folder / name, "source.json"))
        settings = source["settings"]
        check(source["adapter"] == "unreal" and source["toolVersion"] == editor["toolVersion"]
              and settings["exporter"] == editor["exporter"] and settings["route"] == editor["route"],
              f"editor metadata disagrees with {name}")
        if editor["route"] == "blender":
            check(all(settings.get(k) for k in ("digest", "blender", "module_source")),
                  "missing linked Blender provenance")
    return editor


def run(options, report):
    out = options.out.resolve()
    sources = options.sources or out / "inputs"
    origin = "unreal" if options.sources else ("fixture_blender" if options.module else "fixture")
    report["expectedOrigin"] = origin
    if options.sources:
        report["stage"] = "editor capture metadata"
        report["capture"] = check_capture(sources)
    packaged = out / "bundles"
    for name in ("base", "repeat", "edited"):
        variant = "edited" if name == "edited" else "base"
        if not options.sources:
            fixture.generate(sources / name, edited=name == "edited", module=options.module)
        report["stage"] = "pack " + name
        export = bundle.pack(sources / name, packaged / name, public=True, pilot=variant)
        check(export["adapter"] == origin, "unexpected adapter")
        report["exports"][name] = export

    report["stage"] = "repeat and single edit"
    base, repeat, edited = (packaged / k for k in ("base", "repeat", "edited"))
    check_result = bundle.compare(base, repeat, edited, public=True)
    report["comparison"] = check_result
    # Pair the old inventory with revised bytes in a disposable copy.
    stale = out / "stale"
    shutil.copytree(edited, stale)
    shutil.copyfile(base / "inventory.json", stale / "inventory.json")
    try:
        bundle.validate(stale)
    except ValueError as error:
        check("scene.json digest mismatch" in str(error), f"unexpected stale check: {error}")
        report["staleInventory"] = "rejected"
    else:
        raise ValueError("accepted stale inventory")
    finally:
        shutil.rmtree(stale)

    for name in ("base", "edited"):
        report["stage"] = "reference " + name
        info = bundle.validate(packaged / name, pin=check_result[name+"Pin"], inspect=True, pilot=name)
        inv = info["inventory"]
        report["source"] = {k: inv[k] for k in ("adapter", "toolVersion", "source", "settings")}
        if origin != "fixture":
            ref = out / "reference"
            fixture.generate(ref / ("src-" + name), edited=name == "edited")
            bundle.pack(ref / ("src-" + name), ref / name, pilot=name)
            reference_check(info["scene"], decode(read(ref / name, "scene.json")))
            report["fixtureComparison"] = "poses, IDs, owners, boxes and visual bounds passed"
        if options.reader:
            report["stage"] = "C++ " + name
            raw = read(packaged / name, "scene.json")
            check(sha(raw) == inv["files"]["scene.json"], "scene changed before reader")
            observed = execute([options.reader.resolve(), "-", name], raw)
            report.setdefault("headless", {})[name] = observed
    if options.reader:
        report["checks"]["headless"] = "pass"

    if options.browser:
        report["stage"] = "browser"
        browser = execute(["node", ROOT / "preview/verify.mjs", base, edited,
                           check_result["basePin"], check_result["editedPin"]])
        report["browser"] = browser
        report["checks"]["browser"] = "pass"
        if options.reader:
            report["stage"] = "consumer agreement"
            for name in ("base", "edited"):
                cross_check(browser[name], report["headless"][name])
            report["checks"]["agreement"] = "pass"
    report["stage"] = "finished"
    report["status"] = "pass"


def main():
    options = args()
    started = time.perf_counter()
    result = dict(pipeline=__version__, python=platform.python_version(), stage="inputs", exports={},
                  checks={"headless": "not run", "browser": "not run", "agreement": "not run"})
    for source in [options.module, options.sources]:
        if source and options.out.resolve().is_relative_to(source.resolve()):
            sys.exit("Keep the verification output outside the input folder")
    options.out.mkdir(parents=True, exist_ok=False)
    try:
        run(options, result)
    except Exception as error:
        result["status"] = "blocked" if isinstance(error, FileNotFoundError) and (
            result["stage"].startswith("C++") or result["stage"] == "browser") else "fail"
        result["firstDiscrepancy"] = str(error)
    result["elapsedMs"] = round((time.perf_counter()-started)*1000, 2)
    (options.out / "results.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("browser", "headless", "exports")},
                     indent=2))
    return {"pass": 0, "fail": 1, "blocked": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
