"""Install two synthetic projects. Test a revision and consume exactly that commit offline."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1]
PY = [sys.executable, "-B"]
WHO = ("--by", "FixtureProducer", "--source", "synthetic-only")
KEY = "FMR-001"
API = "Orbit/README.md"
PIN = "Dependencies/Orbit.json"
PROOF = "Tests/results.json"
NEW = "def sample(tick, period=8):\n    return (tick % period) / period\n"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(obj if isinstance(obj, str) else json.dumps(obj, indent=2) + "\n", encoding="utf8")


def run(root, *args):
    cmd = subprocess.run([str(x) for x in args], cwd=root, timeout=60, capture_output=True, text=True)
    check(cmd.returncode == 0, cmd.stderr or cmd.stdout)
    return cmd.stdout.strip()


def bh(root, *args):
    return json.loads(run(root, *PY, "Tools/BH/bh.py", *args))


def fmr(root, *args):
    return bh(root, "fmr", *args)


def commit(root, description="synthetic change"):
    run(root, "git", "add", "-A")
    run(root, "git", "commit", "-qm", description)
    return run(root, "git", "rev-parse", "HEAD")


def install(root):
    root.mkdir()
    run(root, "git", "init", "-q", "-b", "lab")
    for name, value in (("user.name", "Fixture"), ("user.email", "lab@example.invalid"),
                        ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        run(root, "git", "config", name, value)
    args = ["--target", root, "--project", root.name, "--synthetic"]
    preview = json.loads(run(root, *PY, DIST / "install.py", "preview", *args))
    run(root, *PY, DIST / "install.py", "apply", *args, "--confirm", preview["token"])


def setup(work):
    game, provider, snapshot = work / "Pilot", work / "BHF-Orbit", work / "snapshot.json"
    install(provider)
    install(game)
    write(provider / API, "sample(tick) repeats every eight ticks.\n")
    write(provider / "Orbit/orbit.py", "def sample(tick):\n    return (tick % 8) / 8\n")
    original = commit(provider, "Original Orbit")
    source = json.loads((HERE / "registry.json").read_bytes())
    for row in (source["modules"][0], source["pins"][0]):
        row["commit"] = original
    write(snapshot, source)
    write(game / PIN, dict(module="Orbit", version="1.0.0", commit=original))
    commit(game, "Original pin")
    return game, provider, snapshot


def transfer(sender, receiver, snapshot, record):
    # Simulate a producer carrying one reviewed copy and confirming its digest separately.
    inbox = snapshot.parent / "received.json"
    shutil.copyfile(sender / record["packet"], inbox)
    return fmr(receiver, "receive", snapshot, inbox, "--expect", record["sha256"])


def verify(root, source):
    # Only this lab's fixed fixture can execute. The coordinator never executes packet data.
    check(source.read_text(encoding="utf8") == NEW, "unexpected fixture")
    test = ("import json,runpy,sys\n"
            "sample=runpy.run_path(sys.argv[1])['sample']\n"
            "print(json.dumps([sample(3,4),sample(4,4),sample(3)]))")
    values = json.loads(run(root, *PY, "-I", "-c", test, source))
    check(values == [0.75, 0, 0.375], "unexpected phase or changed default")
    report = fmr(root, "evidence", KEY)
    for row, value in zip(report["checks"], values, strict=True):
        row.update(status="PASS", observed=f"phase = {value}")
    write(root / PROOF, report)


def exercise(work):
    game, provider, snapshot = setup(work)
    lookup = bh(game, "registry", "search", snapshot, "orbit sampling")
    check(lookup["candidates"][0]["owner"] == provider.name, "missing owner")
    request = fmr(game, "request", snapshot, HERE / "request.json")
    transfer(game, provider, snapshot, request)
    write(provider / API, "sample(tick, period=8) returns a phase in [0, 1).\n")
    write(provider / "Orbit/orbit.py", NEW)
    verify(provider, provider / "Orbit/orbit.py")
    delivered = commit(provider, "Support explicit period")
    reply = fmr(provider, "deliver", KEY, "--version", "1.1.0", "--api", API, "--evidence", PROOF, *WHO)
    transfer(provider, game, snapshot, reply)
    candidate = work / "proposed.json"
    write(candidate, fmr(game, "propose", snapshot, KEY))
    check(len(bh(game, "registry", "check", candidate)["drift"]) == 1, "expected old pin")
    response = fmr(game, "show", KEY)["data"]["response"]
    check(response["commit"] == delivered, "transfer mismatch")
    write(game / PIN, dict(module="Orbit", version=response["version"], commit=response["commit"]))
    # Simulate a later provider change. Loading HEAD would give the wrong result.
    write(provider / "Orbit/orbit.py", "def sample(tick, period=8):\n    return 0\n")
    commit(provider, "Deliberately faulty later revision")
    pinned = json.loads((game / PIN).read_bytes())["commit"]
    source = work / "pinned.py"
    write(source, run(provider, "git", "show", pinned + ":Orbit/orbit.py") + "\n")
    verify(game, source)
    commit(game, "Verify pinned Orbit in Pilot")
    result = fmr(game, "integrate", KEY, "--pin", PIN, "--evidence", PROOF, *WHO)
    receipt = transfer(game, provider, snapshot, result)
    check(receipt["status"] == "integrated", "missing receipt")
    write(candidate, fmr(game, "propose", snapshot, KEY))
    check(not bh(game, "registry", "check", candidate)["drift"], "wrong final pin")
    for root in (game, provider):
        check(not run(root, "git", "status", "--porcelain"), "unexpected Git changes")
        check(fmr(root, "list") == [receipt], "different histories")
    return dict(status="PASS", synthetic=True, request=KEY, provider=delivered, consumer_pin=pinned,
                ignored_later_revision=True, receipt=receipt["sha256"], model_calls=0)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(exercise(Path(folder)), indent=2))
