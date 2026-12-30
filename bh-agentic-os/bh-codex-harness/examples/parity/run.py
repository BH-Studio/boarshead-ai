"""Build and exercise the parity fixture. No models, services or engine required."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from parity import HERE, checks, observe, require, save, scenario, sha


def build_all(work, native_cxx, wasm_cxx):
    source = HERE / "sim.cpp"
    flags = ["-std=c++17", "-O2", str(source)]
    wasm = ["--target=wasm32-unknown-unknown", "-nostdlib", "-Wl,--no-entry"]
    commands = {"native": [native_cxx, *flags], "wasm": [wasm_cxx, *wasm, *flags],
                "wasm-late": [wasm_cxx, *wasm, "-DBH_LATE", *flags]}
    builds = {}
    for name, command in commands.items():
        suffix = ".wasm" if name.startswith("wasm") else (".exe" if os.name == "nt" else "")
        path = work / (name + suffix)
        subprocess.run([*command, "-o", path], cwd=work, check=True, timeout=60,
                       stdin=subprocess.DEVNULL)
        builds[name] = path, sha(path)
    require(builds["wasm"][1] != builds["wasm-late"][1], "mutation did not change the build")
    return builds


def compare(traces, case):
    names = {"native", "native-repeat", "wasm", "wasm-repeat", "wasm-late"}
    require(set(traces) == names, "missing or unknown session")
    require(len({t["session"] for t in traces.values()}) == len(names), "reused session")
    for name, trace in traces.items():
        require(trace["target"] == name.split("-")[0] and trace["cleanup"]
                and trace["scenario_sha256"] == case["scenario_sha256"]
                and trace["seed"] == case["seed"], "wrong replay identity")
        if name.endswith("-repeat"):
            require(trace["build_sha256"] == traces[trace["target"]]["build_sha256"],
                    "repeat used a different build")
    ref = traces["native"]
    result = {name: checks(t, case) for name, t in traces.items()}
    clean = [k for k in traces if k != "wasm-late"]
    same = all(ref["states"] == traces[k]["states"] and ref["consumed"] == traces[k]["consumed"]
               for k in clean)
    mutant = traces["wasm-late"]
    failed = [k for k, passed in result["wasm-late"].items() if not passed]
    detected = (failed == ["final"] and mutant["states"][-1] == [11, 4, 2, 10]
                and mutant["build_sha256"] != traces["wasm"]["build_sha256"])
    passed = same and detected and all(all(result[k].values()) for k in clean)
    return dict(status="PASS" if passed else "FAIL", checks=result, clean_match=same,
                mutant_detected=detected, final=ref["states"][-1])


def tool(name):
    path = shutil.which(name)
    if not path:
        raise FileNotFoundError(name)
    return str(Path(path).absolute())


def exercise(args, out):
    native, wasm, node = map(tool, [args.native_cxx, args.wasm_cxx, args.node])
    versions = {k: subprocess.check_output([exe, "--version"], text=True, timeout=10).splitlines()[0]
                for k, exe in [("native", native), ("wasm", wasm), ("node", node)]}
    case = scenario()
    sources = {name: sha(HERE / name) for name in
               ("sim.cpp", "host.cjs", "parity.py", "run.py", "scenario.json")}
    traces = {}
    with tempfile.TemporaryDirectory(prefix="bh-replay-") as tmp:
        builds = build_all(Path(tmp), native, wasm)
        for name in ("native", "wasm", "wasm-late", "native-repeat", "wasm-repeat"):
            build, digest = builds[name.removesuffix("-repeat")]
            trace = observe(name.split("-")[0], build, digest, case, node)
            save(out / (name + ".json"), trace)
            traces[name] = trace
    require(all(sha(HERE / name) == digest for name, digest in sources.items()), "source changed")
    return dict(compare(traces, case), case=case, tools=versions, sources=sources,
                traces={k: sha(out / (k + ".json")) for k in traces})


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--native-cxx", default="clang++")
    parser.add_argument("--wasm-cxx", default="clang++")
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    out = args.out.resolve()
    root = HERE.parents[1]
    if root.parent.name == "bh-agentic-os":
        root = root.parents[1]
    if out.exists() or out.is_relative_to(root):
        parser.error("Choose a new private output directory outside the repository")
    out.mkdir(parents=True, mode=0o700)
    try:
        report = exercise(args, out)
    except (FileNotFoundError, NotImplementedError) as error:
        report = dict(status="BLOCKED", reason=str(error))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        report = dict(status="ERROR", reason=str(error))
    save(out / "summary.json", report)
    print("Parity", report["status"], report.get("reason", report.get("final")))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "ERROR": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
