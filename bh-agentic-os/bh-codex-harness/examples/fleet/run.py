"""Qualify a fixed C++ fleet example using an independent set of expected observations."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "project-template/Tools/BH"))
import cpp_quality as cpp
sys.path.pop(0)

SOURCE = HERE / "fleet.cpp"
FAULTS = ("unknown_type", "unstable_tie", "wrong_policy", "shared_damage",
          "cull_shot", "hud_authority", "stale_hud", "repeated_hit")
VIEWS = ("headless", "visible", "culled", "late")


def expected(fault):
    """Predict every row independently. No target, policy or damage logic comes from the build."""
    rows = ["spawn 1 3 100" if fault == "unknown_type" else "spawn 0 0 0"]
    for policy, target, hull in (("nearest", 1, (90, 80)), ("weakest", 2, (100, 70))):
        rows.append(f"{policy} select {2 if fault == 'unstable_tie' else 1} 1 2 0")
        if fault == "wrong_policy":
            target, hull = 1, (90, 80)
        for view in VIEWS:
            before = (100, 80, 0, target)
            tracer = (int(view in ("visible", "culled")), int(view == "visible"))
            after = idle = (*hull, 1, 0)
            if fault == "shared_damage":
                after = idle = (hull[1], hull[1], 1, 0)
            elif fault == "cull_shot" and view == "culled":
                after = idle = (100, 80, 0, 0)
            elif fault == "hud_authority" and view in ("headless", "late"):
                after = before  # The delayed update lands on the idle tick.
            elif fault == "repeated_hit":
                idle = (*hull, 2, 0)
            hud = (-1, -1) if view == "headless" or (view == "late" and fault == "stale_hud") else after[:2]
            row = (policy, view, *before, *tracer, *after, *hud, *idle, 100)
            rows.append(" ".join(map(str, row)))
    return rows


def compare(fault, code, output):
    if code:
        raise ValueError(f"{fault} executable exited {code}")
    rows = output.splitlines()
    wanted = expected(fault)
    if len(rows) != len(wanted):
        raise ValueError(f"{fault} incomplete or extra observations")
    for measured, reference in zip(rows, wanted):
        if measured != reference:
            raise AssertionError(f"{fault} expected {reference!r}, got {measured[:180]!r}")


def exercise(compiler, work):
    driver, pin = compiler
    # On Windows, the default MSVC link can leave a helper running past the build.
    # Keep the normal job cleanup checks and use LLVM's synchronous linker.
    linker = ["-fuse-ld=lld"] if sys.platform == "win32" and Path(driver).name.lower() == "clang++.exe" else []
    digest = cpp.common.sha(SOURCE)
    print("Fleet source", digest)
    for fault in ("clean", *FAULTS):
        binary = work / (fault + ".exe")
        code, log = cpp.invoke([driver, *cpp.FLAGS, *linker, "-O0", "-DBH_FLEET_FAULT=" + fault,
                                str(SOURCE), "-o", str(binary)])
        if code or not binary.is_file():
            raise ValueError(f"{fault} build failed: {log[:500]}")
        compare(fault, *cpp.invoke([str(binary)]))
        print("PASS", fault)
    if cpp.common.sha(SOURCE) != digest or cpp.common.sha(Path(driver)) != pin:
        raise ValueError("Source or compiler changed during the lab")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--compiler", choices=cpp.COMPILERS, default="clang++")
    args = parser.parse_args(argv)
    try:
        compiler = cpp.tool(args.compiler)
        print(args.compiler, compiler[1])
        with tempfile.TemporaryDirectory(prefix="bh-fleet-") as tmp:
            exercise(compiler, Path(tmp).resolve())
        print("PASS fleet 2 policies x 4 views, spawn and selection checks, 8 detected faults")
        return 0
    except AssertionError as exc:
        print("FAIL", exc, file=sys.stderr)
        return 1
    except cpp.Unavailable as exc:
        print("BLOCKED", exc, file=sys.stderr)
        return 2
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print("ERROR", exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
