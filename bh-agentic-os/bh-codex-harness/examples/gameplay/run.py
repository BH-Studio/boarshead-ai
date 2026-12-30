"""Run the fixed cooldown suite against disposable clean and late C++ builds."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
sys.path[:0] = [str(DIST / "project-template/Tools/BH"), str(HERE.parent / "parity")]
import gameplay
import parity
del sys.path[:2]

FIELDS = ("tick", "position", "ammo", "ready")
LABELS = {value: name for name, value in parity.ACTIONS.items()} | {0: None}
CASES = ["before", "boundary", "after"]


def adapter(binary, node):
    def play(req):
        cases = dict(masks=[0 if a is None else parity.ACTIONS[a] for a in req["inputs"]],
                     seed=req["seed"], scenario_sha256=req["scenario_sha256"])
        parity.require(len(cases["masks"]) <= 128 and cases["seed"] <= 65535, "fixture limits")
        row = parity.observe(req["target"], binary, req["build"], cases, node, session=req["session"])
        # The lower-level host has negotiated its own exact mask and integer state protocol.
        reply = dict(case=req["case"], version=row["version"], session=row["session"],
                     target=row["target"], build=row["build_sha256"], seed=row["seed"],
                     scenario_sha256=row["scenario_sha256"], features=list(gameplay.FEATURES),
                     cleanup=row["cleanup"], states=row["states"], consumed=[LABELS[x] for x in row["consumed"]])
        return json.dumps(reply).encode()
    return play


def control(clean, late, result):
    """Require exactly the intentional state error, with no collateral failure."""
    if result.failed != ["boundary"] or result.passed != ["before", "after"]:
        return False
    for right, wrong in zip(clean, late, strict=True):
        if right["consumed"] != wrong["consumed"] or right["case"] != wrong["case"]:
            return False
        expected = right["states"]
        if right["case"] == "boundary":
            if expected[-1] != [11, -3, 1, 20]:
                return False
            expected = expected[:-1] + [[11, -3, 2, 10]]
        if expected != wrong["states"]:
            return False
    return True


def exercise(out, native_cxx, wasm_cxx, node, native_only):
    tools = {"native": native_cxx}
    if not native_only:
        tools.update(wasm=wasm_cxx, node=node)
    paths, versions = {}, {}
    for name, command in tools.items():
        path = shutil.which(command)
        if not path:
            raise FileNotFoundError(f"{name} tool unavailable")
        paths[name] = str(Path(path).absolute())
        versions[name] = subprocess.check_output([paths[name], "--version"], text=True,
                                                 timeout=10).splitlines()[0]
    files = [HERE / "run.py", HERE / "cooldown.json", parity.HERE / "sim.cpp",
             parity.HERE / "host.cjs", parity.HERE / "parity.py", Path(gameplay.__file__)]
    sources = {p.name: parity.sha(p) for p in files}
    scenario = (HERE / "cooldown.json").read_bytes()
    reports, clean, sessions = {}, {}, set()
    success = True
    with tempfile.TemporaryDirectory(prefix="bh-gameplay-") as tmp:
        for target in (["native"] if native_only else ["native", "wasm"]):
            for late in (False, True):
                binary, build = parity.compile_fixture(Path(tmp), target, paths[target], late=late)
                result, traces = gameplay.replay(scenario, actions=parity.ACTIONS, fields=FIELDS,
                                                 target=target, build=build,
                                                 play=adapter(binary, paths.get("node")))
                parity.require([t["case"] for t in traces] == CASES, "wrong fixture cases")
                for trace in traces:
                    parity.require(trace["session"] not in sessions, "reused session")
                    sessions.add(trace["session"])
                key = target + ("-late" if late else "")
                output = out / (key + ".json")
                parity.save(output, traces)
                reports[key] = dict(status=result.status, failed=result.failed, metrics=result.metrics,
                                    build=build, trace_sha256=parity.sha(output))
                if late:
                    parity.require(build != reports[target]["build"], "mutation not compiled")
                    detected = control(clean[target], traces, result)
                    reports[key]["mutation_detected"] = detected
                    success &= detected
                else:
                    clean[target] = traces
                    success &= result.passed == CASES
    agreement = "NOT_RUN"
    if not native_only:
        same = all(a[key] == b[key] for a, b in zip(clean["native"], clean["wasm"], strict=True)
                   for key in ("seed", "scenario_sha256", "case", "states", "consumed"))
        success &= same
        agreement = "PASS" if same else "FAIL"
    parity.require(all(parity.sha(p) == sources[p.name] for p in files), "sources changed")
    return dict(status="PASS" if success else "FAIL", cross_target=agreement, builds=reports,
                sessions=len(sessions), sources=sources, tools=versions)


def main():
    parser = ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--native-only", action="store_true", help="diagnostic, no Wasm or parity claim")
    parser.add_argument("--native-cxx", default="clang++")
    parser.add_argument("--wasm-cxx", default="clang++")
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    out = args.out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    if out.exists() or out.is_relative_to(repo):
        parser.error("Choose a new private output directory outside the repository")
    out.mkdir(mode=0o700, parents=True)
    try:
        report = exercise(out, args.native_cxx, args.wasm_cxx, args.node, args.native_only)
    except (FileNotFoundError, NotImplementedError) as error:
        report = dict(status="BLOCKED", reason=str(error))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        report = dict(status="ERROR", reason=str(error))
    parity.save(out / "summary.json", report)
    print("Gameplay", report["status"], report.get("reason", "cross-target " + report.get("cross_target", "")))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "ERROR": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
