"""Install-time compatibility check for the frozen 1.2.0 kit. Only --probe and --live use inference."""
import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = "92233a9acdc37e8e7f14b73e265eaa61d7ecb79a"
TREE_121 = "cef5d5f621bb1b968de392aa4ca1e4063bdf2080"
MODEL = "gpt-6.2-sol"
MANAGED = Path("installation/.bh/install/managed.json")
ARCHIVE = HERE / "BH-Harness-v1.2-Benchmark.zip"
ZIP_SHA256 = "79cf38645a6fd145bf4ff9220f10e691acc679884d6ebdb69b2dde9d2431bdbe"
PY = (sys.executable, "-B")
TASKS = ("timer", "price", "match")
ORDER = TASKS + TASKS[1:] + TASKS[:1] + TASKS[2:] + TASKS[:2]
FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def run(cwd, *args, timeout=120, installer=False):
    result = subprocess.run(args, cwd=cwd, capture_output=True, timeout=timeout)
    if installer and result.returncode:
        errors = result.stderr.decode("utf-8", "replace").splitlines()
        hint = next((s for s in reversed(errors) if s.startswith("STOP ")), "Check the installer and CLI path")
        raise ValueError(f"Installation {args[3]} failed. {hint[:1000]}")
    require(result.returncode == 0, f"{Path(args[0]).name} failed on {args[1:2]} (exit {result.returncode})")
    return result.stdout.decode("utf-8", "replace").strip()


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def snapshot(out, tree, version):
    dist = out / ("v" + version.replace(".", ""))
    release = dist.with_suffix(".zip")
    # Both snapshots are exact Git trees. Working copies and later commits cannot change the study.
    try:
        run(HERE.parents[3], "git", "-c", "core.autocrlf=false", "archive", "--format=zip", "--output", release, tree)
    except ValueError as exc:
        raise ValueError(f"Cannot extract {version} Git tree {tree}. Check the clone and its history.") from exc
    with zipfile.ZipFile(release) as z:
        if version == "1.2.0":
            require(len([x for x in z.infolist() if not x.is_dir()]) == 104, "Incomplete harness snapshot")
        z.extractall(dist)
    run(dist, *PY, "verify_release.py")
    require(read(dist / "release.json")["version"] == version, "Wrong harness version")
    return dist


def frozen_kit(out):
    require(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == ZIP_SHA256, "Unexpected benchmark ZIP")
    with zipfile.ZipFile(ARCHIVE) as z:
        z.extractall(out)
    kit = out / ARCHIVE.stem
    run(kit, *PY, "verify_kit.py")
    return kit, snapshot(out, TREE, "1.2.0")


def install_check(out, cli, probe):
    installer = snapshot(out, TREE_121, "1.2.1") / "install.py"
    game = out / "installation"
    game.mkdir()
    run(game, "git", "init", "-q", "-b", "lab")
    options = ["--target", game, "--project", "Lab", "--synthetic"]
    options += ["--codex", cli] if cli else ["--auto-codex"]
    if probe:
        options.append("--probe")
    plan = json.loads(run(game, *PY, installer, "preview", *options, installer=True))
    run(game, *PY, installer, "apply", *options, "--confirm", plan["token"], installer=True, timeout=300)
    record = read(out / MANAGED)["preflight"]
    require(record["mode"] == "codex" and record["model"] == MODEL and record["auth"] == "chatgpt"
            and record["catalog"] == "bundled" and {"low", "medium", "high"} <= set(record["efforts"]),
            "Incomplete automation preflight")
    require((record["probe"] is None and not probe) or
            (probe and record["probe"] and record["probe"]["complete"] is True),
            "Probe status differs from the authorized installation")
    return record


def preflight(out, cli, compiler, probe):
    kit, dist = frozen_kit(out)
    run(kit, *PY, "test_gap_controls.py", dist)
    selected = shutil.which(compiler) if compiler else (shutil.which("g++") or shutil.which("clang++"))
    require(selected, "Supply a working C++17 compiler with --cxx")
    cxx = Path(selected).absolute()  # Preserve the clang++ driver name.
    require(os.name != "nt" or cxx.suffix.lower() == ".exe", "Choose a native compiler executable")
    src = out / "smoke.cpp"
    src.write_text("#include <map>\nint main(){ std::map<int,int> x; return x[1]; }\n", encoding="ascii")
    exe = out / "smoke.exe"
    run(out, cxx, "-std=c++17", src, "-o", exe)
    run(out, exe)
    env = dict(tree=TREE, installer_tree=TREE_121, system=platform.system(), arch=platform.machine(),
               python=platform.python_version(), git=run(out, "git", "--version"),
               compiler=run(out, cxx, "--version").splitlines()[0],
               compiler_executable=str(cxx), compiler_sha256=digest(cxx))
    record = install_check(out, cli, probe)
    env.update(codex_executable=record["executable"], codex=record["version"], codex_sha256=record["sha256"],
               model=record["model"], efforts=record["efforts"], probe=record["probe"],
               receipt_sha256=digest(out / MANAGED))
    (out / "environment.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    print("Installation passed.", env["codex_executable"], env["codex"], env["compiler"], flush=True)
    if probe:
        print("Probe tokens outside the benchmark:", env["probe"]["total_tokens"])
    else:
        print("Service access untested. No inference requested.")


def checked_environment(folder):
    path = folder / "environment.json"
    receipt = folder / MANAGED
    require(path.is_file() and receipt.is_file(), "Missing installation receipt. Supply the successful --check directory.")
    env = read(path)
    require(env.get("installer_tree") == TREE_121 and env.get("tree") == TREE and
            env.get("receipt_sha256") == digest(receipt), "Installation receipt changed. Run --check in a new folder.")
    prior = read(receipt)["preflight"]
    require((env["codex_executable"], env["codex"], env["codex_sha256"], env["model"], env["probe"]) ==
            (prior["executable"], prior["version"], prior["sha256"], MODEL, prior["probe"]),
            "CLI path, version or settings differ from installation. Run --check again.")
    for key in ("codex", "compiler"):
        exe = Path(env[key + "_executable"])
        require(exe.is_absolute() and exe.is_file() and digest(exe) == env[key + "_sha256"],
                f"{key} executable changed or missing. Run --check in a new folder.")
    return env


def inspect(folder, task, remaining, env):
    plans = read(folder / "live-usage.json")["plans"]
    require(len(plans) == 1 and plans[0]["synthetic"] and plans[0]["metered"], "Expected one metered lab plan")
    p = plans[0]
    s, calls, policy = p["summary"], p["invocations"], p["policy"]
    game = folder / "work/limited/pilot"
    bindings = read(game / ".bh/local.json")["bindings"]
    binding = next((b for b in bindings if b["name"] == "codex"), {})
    require(binding.get("sha256") == env["codex_sha256"] and
            Path(binding["exe"]) == Path(env["codex_executable"]).resolve(), "Trial CLI differs from installation")
    data = read(game / ".bh/runtime/active.json")["data"]
    phase = data["state"]["phase"]
    require(data["state"]["plan"] == p["plan"] and phase == p["phase"] and calls == data["calls"],
            "Plan or usage record changed")
    n = 2 if task == "price" else 1
    require(policy["budget_tokens"] == remaining and policy["max_calls"] == n + 1 and p["units"] == n,
            "Unexpected plan or limits")
    require(policy["mode"] == ("enhanced" if task == "match" else "standard"), "Unexpected mode")
    require(policy["worker"]["model"] == policy["verdict"]["model"] == env["model"], "Unexpected model")
    known = bool(calls) and not s["pending"] and not s["incomplete"] and all(
        (c.get("usage") or {}).get("complete") is True for c in calls)
    seq = [(c["role"], c["unit"]) for c in calls]
    expected = [("worker", f"U{i+1}") for i in range(n)] + [("verdict", "@review")]
    details = []
    for c in calls:
        u = c.get("usage") or {}
        details.append(dict(run=folder.name, role=c["role"], unit=c["unit"], model=c["model"],
                            reported_model=u.get("model"), effort=c["effort"], repair=c["repair"],
                            status=c["status"], duration_ms=c["duration_ms"], complete=u.get("complete"),
                            **{k: u.get(k) if u.get("complete") else None for k in FIELDS}))
    if known:
        for k in ("input_tokens", "output_tokens"):
            require(sum(c["usage"][k] for c in calls) == s[k], "Counter mismatch")
        require(s["input_tokens"] + s["output_tokens"] == s["total_tokens"] > 0, "Invalid total")
    notes = data.get("notes", [])
    verdict = notes[-1]["verdict"] if notes else ""
    evidence = data["evidence"][-1] if data["evidence"] else {}
    checks = evidence.get("results", [])
    closed = (evidence.get("candidate") == data["state"]["candidate"] and
              {r["id"] for r in checks} == {r["id"] for r in data["plan"]["package"]["checks"]}
              and all(r["status"] == "PASS" for r in checks))
    # A negative decision still measures a completed review. Never infer acceptance.
    if task == "match":
        reviewed = phase == "REVIEW" and not data["reviews"]
    else:
        reviewed = (phase in ("READY_FOR_HUMAN_REVIEW", "FAILED") and len(data["reviews"]) == 1
                    and data["reviews"][0]["verdict"] == notes[-1]) if notes else False
    valid = (known and closed and reviewed and len(notes) == 1 and verdict in ("PASS", "ISSUES")
             and seq == expected and s["calls"] == len(calls) and not s["repairs"]
             and all(c["status"] == "completed" and c["usage"].get("model") in (None, c["model"])
                     for c in calls))
    if valid:
        run(game, *PY, "Tools/BH/bh.py", "check")
    row = dict(run=folder.name, task=task, plan=p["plan"], phase=phase, advisory=verdict,
               codex_executable=env["codex_executable"], codex_version=env["codex"],
               codex_sha256=env["codex_sha256"], model=env["model"],
               findings=len(notes[-1]["findings"]) if notes else None, comparable=valid, mode=policy["mode"],
               calls=s["calls"], repairs=s["repairs"], agent_ms=s["duration_ms"], telemetry_complete=known,
               **{k: s[k] if known else None for k in FIELDS},
               total=s["total_tokens"] if known else None, worker=s["by_role"].get("worker", {}).get("total_tokens") if known else None,
               review=s["by_role"].get("verdict", {}).get("total_tokens") if known else None,
               stop_reason=p["stop_reason"])
    return row, details


def save(out, rows, calls, budget, status):
    for path, records in (("runs.csv", rows), ("invocations.csv", calls)):
        if records:
            with (out / path).open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(records)
    total = sum(r["total"] or 0 for r in rows)
    if any(r["total"] is None for r in rows) or "interrupted" in status:
        usage = (f"Overall usage unknown. Threshold {budget:,}. "
                 + (f"Complete readings so far account for {total:,} raw tokens."
                    if total else "No complete readings yet."))
    else:
        usage = f"Recorded raw tokens {total:,} against a threshold of {budget:,}."
    lines = ["# BH v1.2.0 live usage", "", status, "", usage,
             "These counts cover harness-launched sessions only. Cached input and reasoning are already included.",
             "No human acceptance or independent signoff is implied.", "",
             "| Task | Complete | Median tokens | Min | Max | Median worker | Median review | Median agent ms |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for task in TASKS:
        group = [r for r in rows if r["task"] == task and r["comparable"]]
        if group:
            totals = [r["total"] for r in group]
            stats = [len(group), statistics.median(totals), min(totals), max(totals)]
            stats += [statistics.median(r[k] for r in group) for k in ("worker", "review", "agent_ms")]
            lines.append(f"| {task} | " + " | ".join(f"{x:,}" for x in stats) + " |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return total


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", type=Path, required=True, help="New private folder outside the repo")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Install a disposable 1.2.1 preflight and record the tools")
    mode.add_argument("--live", action="store_true", help="Run up to nine plans, using real Codex sessions")
    parser.add_argument("--budget", type=int, help="Total raw token threshold for this entire live run")
    parser.add_argument("--checked", type=Path, help="Successful --check directory, required for --live")
    parser.add_argument("--codex", help="Full path to the native Codex executable for --check")
    parser.add_argument("--cxx", help="g++ or clang++ for --check")
    parser.add_argument("--probe", action="store_true", help="Authorize one real installation probe outside the live budget")
    a = parser.parse_args(argv)
    if a.check:
        require(a.checked is None and a.budget is None, "Use --checked and --budget with --live only")
        require(a.codex is None or Path(a.codex).is_absolute(), "--codex requires an absolute executable path")
    else:
        require(a.checked and a.budget and a.budget > 0, "--live requires --checked DIR and a positive --budget")
        require(a.codex is None and a.cxx is None and not a.probe, "Use --codex, --cxx and --probe only with --check")
    return a


def main():
    a = arguments()
    require(sys.version_info >= (3, 12) and __debug__, "Use Python 3.12+ without -O")
    require(shutil.which("git"), "Git is required")
    out = a.out.resolve()
    require(not out.is_relative_to(HERE.parents[3]) and not out.exists(), "Choose a new directory outside the repo")
    os.environ["PYTHONUTF8"] = "1"
    os.environ["GIT_TERMINAL_PROMPT"] = "0"
    if a.check:
        out.mkdir(parents=True)
        preflight(out, a.codex, a.cxx, a.probe)
        return
    env = checked_environment(a.checked.resolve())
    out.mkdir(parents=True)
    (out / "environment.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    kit, dist = frozen_kit(out)
    rows, calls, total = [], [], 0
    for i, task in enumerate(ORDER, 1):
        if total >= a.budget:
            save(out, rows, calls, a.budget, "Partial. Budget reached before " + task + ".")
            raise ValueError("Budget reached. No next plan.")
        folder = out / f"{i:02}-{task}"
        left = a.budget - total
        save(out, rows, calls, a.budget, f"Partial. Pending or interrupted at {folder.name}.")
        print(f"{folder.name} starting with {left:,} tokens remaining", flush=True)
        run(kit, *PY, "run.py", dist, folder, "--live", task, "--budget", str(left),
            "--codex", env["codex_executable"], "--cxx", env["compiler_executable"], timeout=1500)
        row, events = inspect(folder, task, left, env)
        require(all(r["plan"] != row["plan"] for r in rows), "Duplicate plan")
        rows.append(row)
        calls.extend(events)
        status = "Partial. Stopped on incomplete or noncomparable evidence."
        if row["comparable"]:
            status = "Complete. Three measured trials per task." if i == len(ORDER) else "Partial. Additional trials remain."
        total = save(out, rows, calls, a.budget, status)
        print(folder.name, row["phase"], row["advisory"], row["total"], flush=True)
        require(row["comparable"], "Inspect local usage, final evidence and advisory before further runs")
    print("Measurement complete.", out / "summary.md")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, subprocess.SubprocessError, zipfile.BadZipFile) as err:
        sys.exit("Stopped. " + str(err))
