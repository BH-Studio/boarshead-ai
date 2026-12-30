"""Deterministic target validation lab. No game, credentials, engine or network access."""
import argparse
import json
import random
from pathlib import Path
import sys
import uuid

DIST = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
from common import digest, require, sha
import targets
sys.path.pop(0)

CASES = ["Flight.Brake", "Flight.Roll"]
QUALITY = {"shadows": "high", "resolution": 100}
LIMITS = dict(frame_us_p95=16667, tick_us_p95=8000, latency_us_p95=30000,
              memory_peak_kib=65536, peak_divergence=3)


def engine_data(kind, fail=False):
    if kind == "unity":
        state = "Failed" if fail else "Passed"
        detail = "<failure><message>wrong direction</message></failure>" if fail else ""
        return (f'<test-run result="{state}" total="2" passed="{2-int(fail)}" failed="{int(fail)}" '
                f'skipped="0" inconclusive="0"><test-suite result="{state}">'
                f'<test-case fullname="Flight.Brake" result="Passed"/>'
                f'<test-case fullname="Flight.Roll" result="{state}">{detail}</test-case>'
                '</test-suite></test-run>').encode()
    return json.dumps(dict(succeeded=2-int(fail), failed=int(fail), succeededWithWarnings=0,
                           inProcess=0, notRun=0, tests=[
        dict(fullTestPath="Flight.Brake", state="Success", warnings=0, errors=0),
        dict(fullTestPath="Flight.Roll", state="Fail" if fail else "Success", warnings=0,
             errors=int(fail))])).encode()


def flight():
    return dict(samples=[dict(axis=a, sign=s, start_us=0, end_us=500000, epoch_before=1, epoch_after=1,
                              warped=False, delta=s*3) for a in ("forward", "right", "up", "yaw", "pitch",
                                                              "roll") for s in (-1, 1)],
                click_source="pointer", hud_activated=True, active_quality=QUALITY.copy())


def exchange(count, broken=False):
    """In-memory authoritative exchange. The command key survives a client session change."""
    peers = {f"pilot{i}": "simulated" for i in range(count)}
    sessions = {p: "s" + str(i) for i, p in enumerate(peers)}
    match, shot, damage = "training", "fire-1", 10
    data = dict(match=match, command=shot, peers=peers.copy(), sessions=sessions.copy(),
                events=[], snapshots=dict.fromkeys(peers, 100), closed=False)
    hp, seen = 100, set()

    def record(event, peer, source="client"):
        data["events"].append(dict(event=event, peer=peer, session=sessions[peer], command=shot, hp=hp,
                                   source=source))

    def submit():
        nonlocal hp
        key = (match, sessions["pilot0"] if broken else "pilot0", shot)
        if key in seen:
            record("duplicate", "pilot0", "server")
            return
        seen.add(key)
        record("fire", "pilot0")
        hp -= damage
        record("damage", "pilot1", "server")
        for peer in peers:
            data["snapshots"][peer] = hp
        record("observe", "pilot1")

    submit()
    data["reconnected"] = sessions["pilot0"] = "fresh"
    record("reconnect", "pilot0")
    submit()
    sessions.clear()
    data["closed"] = not sessions
    return data, peers, match, shot, damage


def workload(mode):
    """A virtual tick queue. Delay selected snapshots, discard stale arrivals, repeat clean."""
    fanout = 20 if mode == "load" else 2
    profile = dict(build=sha(Path(__file__)), hardware="virtual-queue", renderer="none", quality="fixed",
                   workload=f"snapshot-{fanout}", warmup=5, samples=100, mode=mode, seed=21, source="fixture")
    rng = random.Random(profile["seed"])
    rows, queue, latest = [], {}, [-1] * fanout
    faults = [20, 21, 22, 72] if mode == "impairment" else []
    for index in range(profile["warmup"] + profile["samples"]):
        delay = 3 if index - profile["warmup"] in faults else 0
        for peer in range(fanout):
            queue.setdefault(index + delay, []).append((peer, index))
        for peer, sequence in queue.pop(index, []):
            latest[peer] = max(latest[peer], sequence)
        rows.append(dict(index=index, frame_us=12000+fanout*50+rng.randrange(2000),
                         tick_us=4000+fanout*25+rng.randrange(800),
                         latency_us=10000+delay*16667, memory_kib=32768+fanout*64, divergence=index-min(latest)))
    return dict(profile=profile.copy(), samples=rows, impaired_indices=faults), profile, (
        dict(LIMITS, recovery_ticks=2) if faults else LIMITS.copy())


def exercise(out):
    rows, files = {}, {}

    def record(name, raw, outcome, failures=()):
        require(set(outcome.failed) == set(failures), "unexpected measurement in " + name)
        blob = raw if isinstance(raw, bytes) else json.dumps(raw, sort_keys=True).encode()
        path = out / (name + ".dat")
        with path.open("xb") as f:
            f.write(blob)
        files[path.name] = digest(blob)
        rows[name] = dict(status=outcome.status, failed=outcome.failed, passed=outcome.passed,
                          metrics=outcome.metrics)

    for kind in ("unity", "unreal"):
        for fail in (False, True):
            payload = engine_data(kind, fail)
            record(kind + ("-bad" if fail else ""), payload, targets.engine(kind, payload, CASES),
                   ["Flight.Roll"] if fail else [])
    sample = flight()
    record("pie", sample, targets.pie(sample, QUALITY))
    sample["samples"][-1]["delta"] *= -1
    record("pie-reversed", sample, targets.pie(sample, QUALITY), ["roll.1"])
    for n in (2, 5, 20):
        args = exchange(n)
        record(f"peers-{n}", args[0], targets.authority(*args))
    args = exchange(2, broken=True)
    record("duplicate", args[0], targets.authority(*args), ["one-damage", "reconnect-dedup", "convergence"])
    for mode in ("clean", "load", "impairment", "clean-repeat"):
        data, profile, limits = workload(mode.split("-")[0])
        record(mode, dict(report=data, limits=limits), targets.performance(data, profile, limits))
        if mode == "load":
            bad = dict(limits, frame_us_p95=11000)
            record("tight-limit", dict(report=data, limits=bad), targets.performance(data, profile, bad),
                   ["frame_us_p95"])
    require(files["clean.dat"] == files["clean-repeat.dat"], "clean repeat changed")
    require(all(sha(out / name) == value for name, value in files.items()), "changed evidence")
    return dict(version=1, status="PASS", session=uuid.uuid4().hex, source="fixture", model_calls=0,
                targets={"Unity": "report only", "Unreal": "report only", "Nakama": "no live service",
                         "GPU": "unmeasured"}, cases=rows, files=files)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", required=True, type=Path)
    out = parser.parse_args().out.resolve()
    repo = DIST.parents[1] if DIST.parent.name == "bh-agentic-os" else DIST
    if out.exists() or out.is_relative_to(repo):
        parser.error("Use a new private directory outside the repository")
    out.mkdir(mode=0o700, parents=True)
    result = exercise(out)
    with (out / "summary.json").open("x", encoding="utf8") as f:
        json.dump(result, f, indent=2)
    print("Target fixtures PASS", len(result["cases"]), "controls including",
          sum(r["status"] == "FAIL" for r in result["cases"].values()), "expected failures")


if __name__ == "__main__":
    main()
