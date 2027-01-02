"""Rehearse an offline upgrade from the frozen 1.6.1.1 distribution in local Git history."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

DIST = Path(__file__).resolve().parents[1]
PREVIOUS = "812306f28ee3ec24bc79526ef9a60e3d289b9236:bh-agentic-os/bh-codex-harness"
TREE = "de2d5efb1b18b5549e0f141f305b340ca66580d2"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def restore_distribution(target):
    # A tree selected with commit:path is already rooted at the distribution.
    # Run archive from the Git root to avoid applying the checkout prefix twice.
    root = subprocess.check_output(["git", "-C", str(DIST), "rev-parse", "--show-toplevel"],
                                   text=True, timeout=30, stderr=subprocess.DEVNULL).strip()

    def git(*args):
        return subprocess.check_output(["git", "-C", root, *args], timeout=45, stderr=subprocess.DEVNULL)
    require(git("rev-parse", "--verify", PREVIOUS).decode().strip() == TREE, "Unexpected old distribution")
    raw = git("archive", "--format=tar", PREVIOUS, "install.py", "codex_install.py", "release.json",
              "project-template", "examples/lab/package.json")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        archive.extractall(target, filter="data")


def rehearse(old, game):
    def run(*args):
        return subprocess.check_output([sys.executable, "-B", *args], cwd=game, text=True,
                                       timeout=60, stderr=subprocess.DEVNULL).strip()

    def snapshot():
        return {p.relative_to(game).as_posix(): p.read_bytes() for p in game.rglob("*")
                if p.is_file() and not p.relative_to(game).as_posix().startswith(
                    (".bh/install/", ".bh/runtime/", ".git/"))}

    def install(source, version):
        installer = source / "install.py"
        preview = json.loads(run(installer, "preview", *options))
        run(installer, "apply", *options, "--confirm", preview["token"])
        require(run(cli, "--version") == version, "Unexpected installed version")
        return preview

    game.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "lab"], cwd=game, check=True, timeout=30)
    options = ("--target", game, "--project", "Lab", "--synthetic")
    cli = game / "Tools/BH/bh.py"
    install(old, "1.6.1.1")
    config = game / ".bh/project.json"
    data = json.loads(config.read_bytes())
    data["protected"].append("PrivateAssets")
    data["limits"]["repairs"] = 1
    config.write_text(json.dumps(data, indent=3), encoding="utf8")
    catalog = game / ".bh/modules.json"
    catalog.write_text(json.dumps(json.loads(catalog.read_bytes()), indent=4), encoding="utf8")
    (game / "user.dat").write_bytes(b"\xaf\x00\x01custom data\n")
    before = snapshot()
    preview = install(DIST, "1.6.1.5")
    after = snapshot()
    require({".agents/skills/bh-game-programming-patterns/SKILL.md",
             "Tools/BH/client_parity.py", "Tools/BH/native_client.py",
             "Tools/BH/gameplay.py", "Tools/BH/cpp_quality.py",
             "Tools/BH/browser_check.py", "Docs/Harness/BROWSER.md",
             "Tools/BH/ui_check.py", "Docs/Harness/UI.md",
             ".agents/skills/bh-game-ui/SKILL.md", ".agents/skills/bh-ui-verify/SKILL.md",
             ".agents/skills/bh-input-systems/SKILL.md", ".agents/skills/bh-coordination/SKILL.md",
             "Tools/BH/registry.py", "Tools/BH/coordination.py",
             "Docs/Harness/REGISTRY.md", "Docs/Harness/COORDINATION.md"} <= after.keys(),
            "Missing installed 1.6.1.5 components")
    require(all(before[f] == after[f] for f in (".bh/project.json", ".bh/modules.json", "user.dat")),
            "User changes lost")
    run(cli, "validate", old / "examples/lab/package.json")
    report = json.loads(run(cli, "registry", "check", DIST / "examples/coordination/registry.json"))
    require(report["modules"] >= 1 and not json.loads(run(cli, "fmr", "list")),
            "Expected a working registry reader and empty private queue")
    installer = DIST / "install.py"
    require(not install(DIST, "1.6.1.5")["changes"] and snapshot() == after, "Non-idempotent update")
    run(installer, "rollback", "--target", game, "--confirm", preview["token"])
    require(run(cli, "--version") == "1.6.1.1" and snapshot() == before, "Incomplete rollback")
    return dict(status="PASS", changed=len(preview["changes"]), restored=len(before))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="bh-upgrade-") as tmp:
        previous = Path(tmp) / "v1611"
        try:
            restore_distribution(previous)
        except (FileNotFoundError, subprocess.CalledProcessError):
            print(json.dumps(dict(status="BLOCKED", reason="Local 1.6.1.1 history or Git unavailable")))
            sys.exit(2)
        print(json.dumps(rehearse(previous, Path(tmp) / "Game")))
