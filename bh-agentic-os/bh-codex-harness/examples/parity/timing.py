"""Native parity workload. Measures process-inclusive wall time on the current host."""
import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

from parity import HERE, checks, observe, require, save, scenario, sha

WARMUP, SAMPLES = 3, 20
P95_LIMIT_NS = 1_000_000_000
NEGATIVE_LIMIT_NS = 1_000  # A deliberate one-microsecond budget for a complete process.


def cpu_model():
    if sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    if sys.platform == "darwin":
        return subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"],
                                       text=True, timeout=5).strip()
    with Path("/proc/cpuinfo").open(encoding="utf-8") as source:
        for line in source:
            key, _, value = line.partition(":")
            if key.strip() == "model name":
                return value.strip()
    return ""


def measure(compiler):
    model = cpu_model()
    if not model or not compiler:
        raise FileNotFoundError("CPU model or compiler unavailable")
    compiler = str(Path(compiler).absolute())
    version = subprocess.check_output([compiler, "--version"], text=True, timeout=10).splitlines()[0]
    case = scenario()
    require(case["seed"] == 21 and case["masks"] == [4] + [2] * 8 + [4, 4], "unexpected workload")
    source = HERE / "sim.cpp"
    source_digest = sha(source)
    elapsed, sessions = [], set()
    with tempfile.TemporaryDirectory(prefix="bh-timing-") as tmp:
        exe = Path(tmp) / ("native.exe" if os.name == "nt" else "native")
        subprocess.run([compiler, "-std=c++17", "-O2", source, "-o", exe],
                       cwd=tmp, check=True, timeout=60, stdin=subprocess.DEVNULL)
        digest = sha(exe)
        for _ in range(WARMUP + SAMPLES):
            start = time.perf_counter_ns()
            trace = observe("native", exe, digest, case)
            elapsed.append(time.perf_counter_ns() - start)
            require(trace["session"] not in sessions and all(checks(trace, case).values()),
                    "invalid or repeated replay")
            sessions.add(trace["session"])
    require(sha(source) == source_digest and scenario() == case, "fixture drift")
    ranked = sorted(elapsed[WARMUP:])
    stats = {f"p{p}": ranked[(p * SAMPLES + 99) // 100 - 1] for p in (50, 95, 99)}
    limits = {"normal": P95_LIMIT_NS, "deliberate_violation": NEGATIVE_LIMIT_NS}
    verdicts = {name: "PASS" if stats["p95"] <= limit else "FAIL" for name, limit in limits.items()}
    passed = verdicts == {"normal": "PASS", "deliberate_violation": "FAIL"}
    return dict(status="PASS" if passed else "FAIL", workload="native-11-tick-process-wall-time",
                clock="perf_counter_ns", cpu=model, os=platform.system(), architecture=platform.machine(),
                compiler=version, build_sha256=digest, source_sha256=source_digest,
                case=case, warmup_ns=elapsed[:WARMUP], samples_ns=elapsed[WARMUP:],
                percentiles_ns=stats, p95_limits_ns=limits, checks=verdicts)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--native-cxx", default="clang++")
    args = parser.parse_args()
    out = args.out.resolve()
    dist = HERE.parents[1]
    repo = dist.parents[1] if dist.parent.name == "bh-agentic-os" else dist
    if out.exists() or out.is_relative_to(repo):
        parser.error("Choose a new private output directory outside the repository")
    out.mkdir(parents=True, mode=0o700)
    try:
        report = measure(shutil.which(args.native_cxx))
    except (FileNotFoundError, NotImplementedError):
        report = dict(status="BLOCKED", reason="CPU model, compiler or exact replay unavailable")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        report = dict(status="ERROR", reason=type(error).__name__)
    save(out / "summary.json", report)
    print("Native timing", report["status"], report.get("percentiles_ns", report.get("reason")))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "ERROR": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
