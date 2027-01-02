"""Rehearse an offline upgrade from the frozen 1.6.1.1 and 1.6.1.5 distributions in local Git history."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

DIST = Path(__file__).resolve().parents[1]
HISTORY = {
    "1.6.1.1": ("812306f28ee3ec24bc79526ef9a60e3d289b9236", "de2d5efb1b18b5549e0f141f305b340ca66580d2"),
    "1.6.1.5": ("c86464333c3c7330d9fc07087c02c1f334a977dc", "226b13d93299ab1798b06341b80699b698dc242c"),
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def restore_distribution(target, version):
    commit, tree = HISTORY[version]
    previous = commit + ":bh-agentic-os/bh-codex-harness"
    # A tree selected with commit:path is already rooted at the distribution.
    # Run archive from the Git root to avoid applying the checkout prefix twice.
    root = subprocess.check_output(["git", "-C", str(DIST), "rev-parse", "--show-toplevel"],
                                   text=True, timeout=30, stderr=subprocess.DEVNULL).strip()

    def git(*args):
        return subprocess.check_output(["git", "-C", root, *args], timeout=45, stderr=subprocess.DEVNULL)
    require(git("rev-parse", "--verify", previous).decode().strip() == tree, "Unexpected old distribution")
    raw = git("archive", "--format=tar", previous, "install.py", "codex_install.py", "release.json",
              "project-template", "examples/lab/package.json")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        archive.extractall(target, filter="data")


def rehearse(old, game, source_version):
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
    install(old, source_version)
    config = game / ".bh/project.json"
    data = json.loads(config.read_bytes())
    data["protected"].append("PrivateAssets")
    data["limits"]["repairs"] = 1
    config.write_text(json.dumps(data, indent=3), encoding="utf8")
    catalog = game / ".bh/modules.json"
    catalog.write_text(json.dumps(json.loads(catalog.read_bytes()), indent=4), encoding="utf8")
    (game / "user.dat").write_bytes(b"\xaf\x00\x01custom data\n")
    before = snapshot()
    preview = install(DIST, "1.6.1.6")
    after = snapshot()
    require({"Tools/BH/dispatch.py", "Tools/BH/allowance.py", "Tools/BH/independent.py",
             "Docs/Harness/AUTONOMY.md", ".agents/skills/bh-game-programming-patterns/SKILL.md",
             "Tools/BH/client_parity.py", "Tools/BH/native_client.py",
             "Tools/BH/gameplay.py", "Tools/BH/cpp_quality.py",
             "Tools/BH/browser_check.py", "Docs/Harness/BROWSER.md",
             "Tools/BH/ui_check.py", "Docs/Harness/UI.md",
             ".agents/skills/bh-game-ui/SKILL.md", ".agents/skills/bh-ui-verify/SKILL.md",
             ".agents/skills/bh-input-systems/SKILL.md", ".agents/skills/bh-coordination/SKILL.md",
             "Tools/BH/registry.py", "Tools/BH/coordination.py",
             "Docs/Harness/REGISTRY.md", "Docs/Harness/COORDINATION.md"} <= after.keys(),
            "Missing installed 1.6.1.6 components")
    require(all(before[f] == after[f] for f in (".bh/project.json", ".bh/modules.json", "user.dat")),
            "User changes lost")
    run(cli, "validate", old / "examples/lab/package.json")
    report = json.loads(run(cli, "registry", "check", DIST / "examples/coordination/registry.json"))
    require(report["modules"] >= 1 and not json.loads(run(cli, "fmr", "list")),
            "Expected a working registry reader and empty private queue")
    installer = DIST / "install.py"
    require(not install(DIST, "1.6.1.6")["changes"] and snapshot() == after, "Non-idempotent update")
    run(installer, "rollback", "--target", game, "--confirm", preview["token"])
    require(run(cli, "--version") == source_version and snapshot() == before, "Incomplete rollback")
    return dict(status="PASS", changed=len(preview["changes"]), restored=len(before))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="bh-upgrade-") as tmp:
        results = {}
        for version in HISTORY:
            previous = Path(tmp) / version
            try:
                restore_distribution(previous, version)
            except (FileNotFoundError, subprocess.CalledProcessError):
                print(json.dumps(dict(status="BLOCKED", reason=f"Local {version} history or Git unavailable")))
                sys.exit(2)
            results[version] = rehearse(previous, Path(tmp) / ("Game-" + version), version)
        print(json.dumps(dict(status="PASS", upgrades=results)))
