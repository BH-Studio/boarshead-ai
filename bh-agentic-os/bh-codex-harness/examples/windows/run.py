"""Stage, inventory or measure the independent Windows lab. Run from a trusted x64 MSVC shell."""
import argparse
import json
import math
import os
from pathlib import Path
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import native_client as win
from common import digest, parse, require
from targets import measure
sys.path.pop(0)

ENTRY = "WindowsLab.exe"
REQUIRED = ["SDL3.dll", "scene.vs.dxil", "scene.ps.dxil"]
IMAGES = [f"frame{i}.ppm" for i in range(3)]
FILES = ["report.json", *IMAGES]


def evaluate(files, nonce):
    """Check fixed world coordinates and HUD pixels independently of the player's state claims."""
    require(set(files) == set(FILES), "incomplete or unexpected report")
    data = parse(files["report.json"].decode())
    flags = {"blocked8", "resume9", "fresh", "virtualPad"}
    require(set(data) == flags | {"version", "nonce", "driver", "frames", "cleaned"}
            and type(data["version"]) is int and data["version"] == 1
            and data["nonce"] == nonce and data["cleaned"] is True
            and all(type(data[k]) is bool for k in flags)
            and type(data["frames"]) is list and len(data["frames"]) == 3,
            "wrong session, format or shutdown")
    checks = {k: data[k] for k in sorted(flags)}
    checks["d3d12"] = data["driver"] == "direct3d12"
    metrics = {}
    for i, key in enumerate(IMAGES):
        row = data["frames"][i]
        require(set(row) == {"tick", "x", "speed"} and type(row["tick"]) is int
                and all(type(row[k]) in (int, float) and math.isfinite(row[k]) for k in ("x", "speed")),
                "bad state")
        checks[f"state-{i}"] = row["tick"] == i * 60 and abs(row["x"]-i) < 1e-5 and row["speed"] == min(i, 1)
        image = files[key]
        n, x, y = win.marker(image, 640, 360, bytes([255, 215, 0]))
        metrics[key] = dict(marker_pixels=n, x=x, y=y, sha256=digest(image))
        checks[f"landmark-{i}"] = (180 <= n <= 210 and abs(x - (400 - 20*i)) <= 1.5 and abs(y-120) <= 1.5)
        hull = win.marker(image, 640, 360, bytes([0, 210, 255]), (315, 215, 325, 225))
        checks[f"hull-{i}"] = hull[0] >= 80
        bar = win.marker(image, 640, 360, bytes([0, 255, 128]))
        checks[f"bar-{i}"] = bar == ((800, 90, 324) if i else (0, None, None))
    return measure(checks, metrics)


def fresh(path):
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    require(not path.resolve().is_relative_to(repo), "choose a private output path outside the source tree")
    path.mkdir(parents=True, mode=0o700, exist_ok=False)


def save(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def build(out, sdl, dxc, cmake):
    require(sdl.is_dir() and dxc.is_file() and cmake.is_file()
            and all(p.is_absolute() for p in (sdl, dxc, cmake)), "use absolute, reviewed tool paths")
    fresh(out)
    env = dict(os.environ, BH_WINDOWS_LAB=str(out.resolve()))
    ctest = cmake.with_name("ctest.exe")
    require(ctest.is_file(), "CTest missing beside CMake")
    for command in (["--preset", "windows-release", "-DSDL3_DIR=" + str(sdl),
                     "-DDXC_EXECUTABLE=" + str(dxc)],
                    ["--build", "--preset", "windows-release"],
                    ["--test-dir", str(out.resolve() / "build"), "-C", "Release",
                     "--no-tests=error", "--output-on-failure"],
                    ["--install", str(out.resolve() / "build"), "--config", "Release"]):
        subprocess.run([str(ctest if command[0] == "--test-dir" else cmake), *command], cwd=HERE, env=env, timeout=300, check=True)
    record(out / "package", out / "inventory.json")


def record(package, destination):
    require(not destination.resolve().is_relative_to(package.resolve()), "inventory must be outside package")
    data = win.inventory(package, ENTRY, REQUIRED)
    require(set(data["files"]) == {ENTRY, *REQUIRED}, "unexpected lab package members")
    save(destination, data)
    print("Review package and inventory before launching. Inventory SHA-256", digest(destination.read_bytes()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd, options in {"build": ["out", "sdl", "dxc", "cmake"], "inventory": ["package", "inventory"],
                         "run": ["package", "inventory", "out"]}.items():
        sub = commands.add_parser(cmd, allow_abbrev=False)
        for opt in options:
            sub.add_argument("--"+opt, required=True, type=Path)
        if cmd == "run":
            sub.add_argument("--sha256", required=True, help="separately approved inventory digest")
    args = parser.parse_args(argv)
    try:
        if args.command == "inventory":
            record(args.package, args.inventory)
            return 0
        if os.name != "nt":
            print("BLOCKED. An x64 Windows development host is required.")
            return 2
        if args.command == "build":
            build(args.out, args.sdl, args.dxc, args.cmake)
            return 0
        raw = args.inventory.read_bytes()
        require(digest(raw) == args.sha256, "inventory changed")
        require(set(parse(raw.decode())["files"]) == {ENTRY, *REQUIRED}, "unexpected package")
        fresh(args.out)
        nonce = secrets.token_hex(16)
        win.launch_probe(args.package, raw, ENTRY, REQUIRED, nonce, args.out)
        files = win.capture(args.out, FILES)
        result = evaluate(files, nonce)
        require(files == win.capture(args.out, FILES), "capture drift")
        summary = dict(status=result.status, passed=result.passed, failed=result.failed,
                       build=args.sha256, report_sha256=digest(files["report.json"]),
                       session=nonce, frames=result.metrics, source="test-player-gpu-readback")
        save(args.out / "summary.json", summary)
        print(result.status, result.failed)
        return int(bool(result.failed))
    except (ValueError, OSError, KeyError, TypeError, OverflowError, subprocess.SubprocessError) as e:
        print("ERROR", str(e)[:350], file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
