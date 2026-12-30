"""Protocol v1 for the parity fixture. The command line is a single-build BH runner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ACTIONS = {"left": 1, "right": 2, "fire": 4, "left-fire": 5, "right-fire": 6}
FEATURES = ("seeded-reset", "exact-step", "consumed-mask", "integer-state")
REQUIRED = (1 << len(FEATURES)) - 1


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, obj):
    with path.open("x", encoding="utf8", newline="\n") as output:
        json.dump(obj, output, indent=2, sort_keys=True)
        output.write("\n")


def unique(items):
    require(len(dict(items)) == len(items), "duplicate field")
    return dict(items)


def scenario(path=HERE / "scenario.json"):
    require(path.stat().st_size <= 16384, "oversized scenario")
    obj = json.loads(path.read_bytes(), object_pairs_hook=unique)
    require(type(obj) is dict and set(obj) == {"version", "seed", "ticks", "inputs"}
            and all(type(obj[k]) is int for k in ("version", "seed", "ticks"))
            and obj["version"] == 1 and 0 <= obj["seed"] <= 65535
            and 1 <= obj["ticks"] <= 128 and type(obj["inputs"]) is list, "invalid scenario")
    masks = [0] * obj["ticks"]
    last = -1
    for pair in obj["inputs"]:
        require(type(pair) is list and len(pair) == 2 and type(pair[0]) is int
                and last < pair[0] < len(masks) and type(pair[1]) is str
                and pair[1] in ACTIONS, "invalid tick or action")
        last = pair[0]
        masks[last] = ACTIONS[pair[1]]
    return dict(seed=obj["seed"], masks=masks, scenario_sha256=sha(path))


def expected(case):
    """Independent specification. Derive availability from prior successful shots."""
    origin = case["seed"] % 17 - 8
    states = [[0, origin, 3, 0]]
    shots = []
    position = origin
    for tick, mask in enumerate(case["masks"]):
        position += (0, -1, 1)[mask % 4]
        if mask >= 4 and len(shots) < 3 and (not shots or tick - shots[-1] >= 10):
            shots.append(tick)
        states.append([tick + 1, position, 3 - len(shots), shots[-1] + 10 if shots else 0])
    return states


def decode(raw, target, session, digest, case):
    lines = raw.decode("ascii").splitlines()
    require(len(lines) == len(case["masks"]) + 3, "incomplete or surplus records")
    require(lines[0] == f"HELLO 1 {target} {session} {digest} {REQUIRED}",
            "unexpected version, target, session, build or capabilities")
    require(lines[-1] == "END 1", "cleanup unconfirmed")
    consumed, states = [], []
    for index, line in enumerate(lines[1:-1]):
        row = line.split()
        require(len(row) == 6 and row[0] == ("STEP" if index else "BEGIN"), "invalid record")
        reported, *state = map(int, row[1:])
        if index:
            require(reported in {0, *ACTIONS.values()}, "step refused or invalid consumed input")
            consumed.append(reported)
        else:
            require(reported == case["seed"], "unexpected seed")
        states.append(state)
    return dict(version=1, target=target, session=session, build_sha256=digest,
                scenario_sha256=case["scenario_sha256"], seed=case["seed"],
                features=list(FEATURES), captures=[], consumed=consumed, states=states, cleanup=True)


def checks(trace, case):
    states = expected(case)
    actual = trace["states"]
    return {"initial": actual[0] == states[0], "consumed": trace["consumed"] == case["masks"],
            "ticks": [s[0] for s in actual] == list(range(len(states))),
            "intermediate": actual[1:-1] == states[1:-1], "final": actual[-1] == states[-1]}


def compile_fixture(work, target, compiler, *, late=False):
    """Build one fixed fixture variant in a private temporary directory."""
    require(target in {"native", "wasm"}, "unknown build target")
    flags = ["-std=c++17", "-O2"]
    suffix = ".exe" if os.name == "nt" else ""
    if target == "wasm":
        flags.extend(["--target=wasm32-unknown-unknown", "-nostdlib", "-Wl,--no-entry"])
        suffix = ".wasm"
    if late:
        flags.append("-DBH_LATE")
    path = work / (target + ("-late" if late else "") + suffix)
    subprocess.run([compiler, *flags, HERE / "sim.cpp", "-o", path], cwd=work, check=True,
                   timeout=60, stdin=subprocess.DEVNULL)
    return path, sha(path)


def observe(target, build, digest, case, node="node", *, session=None):
    require(target in {"native", "wasm"}, "unknown target")
    require(sha(build) == digest, "build changed before replay")
    if session is None:
        session = secrets.token_hex(16)
    require(type(session) is str and len(session) == 32 and
            all(c in "0123456789abcdef" for c in session), "invalid session")
    args = [build.resolve()]
    if target == "wasm":
        runtime = shutil.which(node)
        if not runtime:
            raise FileNotFoundError("Node unavailable")
        args = [runtime, HERE / "host.cjs", *args]
    args.extend([session, digest, "1", str(REQUIRED), str(case["seed"]), *map(str, case["masks"])])
    run = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
                         env={k: v for k, v in os.environ.items() if k.upper() in
                              {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "PATH"}})
    require(sha(build) == digest, "build changed during replay")
    if run.returncode == 2:
        raise NotImplementedError("required exact replay unavailable")
    require(run.returncode == 0 and not run.stderr, "test host failed")
    return decode(run.stdout, target, session, digest, case)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    env = os.environ
    out = Path(env["BH_RUN"])
    require(Path(env["BH_RESULT"]) == out / "result", "wrong evidence folder")
    case = scenario()
    try:
        trace = observe(env["BH_TARGET"], args.build, env["BH_BUILD_SHA256"], case, args.node)
    except (FileNotFoundError, NotImplementedError):
        return 2
    results = checks(trace, case)
    save(out / "trace.json", trace)
    save(out / "result", {"observations": [key for key, passed in results.items() if passed]})
    sys.path.insert(0, str(Path("Tools/BH").resolve()))
    from evidence import write_manifest
    write_manifest(args.build)
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        print("Invalid parity evidence", type(error).__name__, file=sys.stderr)
        sys.exit(3)
