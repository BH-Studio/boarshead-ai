"""Preview, apply or roll back the last BH distribution overlay in a game Git root."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
import codex_install

HERE = Path(__file__).resolve().parent
PAYLOAD = HERE / "project-template"
SEEDS = {".bh/modules.json", ".bh/project.json"}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def checksum(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def checked(root, name):
    p = root
    for part in name.split("/"):
        check(part and part.strip() == part and not part.endswith(".") and
              re.fullmatch(r"[\w. -]+", part) and part.casefold() != ".git", "invalid path " + name)
        p = p / part
        check(not p.is_symlink() and not p.is_junction(), "linked destination " + name)
        if p.parent.is_dir():
            check(not any(q.name != part and q.name.casefold() == part.casefold() for q in p.parent.iterdir()),
                  "case collision " + name)
    check(p.resolve().is_relative_to(root), "outside destination")
    return p


def store(p, raw):
    p.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(f.name, p)
    finally:
        Path(f.name).unlink(missing_ok=True)


def load(p):
    return json.loads(p.read_bytes()) if p.is_file() else {}


def current(p):
    if not p.exists():
        return None
    check(p.is_file(), "expected regular file " + str(p))
    return checksum(p.read_bytes())


def payload(project, targets, synthetic, review):
    release = load(HERE / "release.json")
    check(release.get("version") == "1.6.1.1" and release.get("contract_version") == "1.0.0",
          "missing or incompatible release")
    manifest = release["payload"]
    check({p.relative_to(PAYLOAD).as_posix() for p in PAYLOAD.rglob("*") if p.is_file()} == set(manifest),
          "payload inventory drift. Use a clean distribution.")
    files = {}
    for k, expected in manifest.items():
        data = checked(PAYLOAD, k).read_bytes().replace(b"\r\n", b"\n")
        check(checksum(data) == expected, "modified distribution " + k)
        if k == ".bh/project.json":
            config = json.loads(data)
            config.update(project=project, targets=targets, synthetic=synthetic, review=review)
            data = encoded(config)
        files[k] = data
    return files


def rollback(root, db, journal, confirm):
    check(journal and journal["token"] == confirm, "supply the last install token")
    changes = journal["changes"]
    backups = {}
    for name, row in changes.items():
        before, after = row
        p = checked(root, name)
        check(current(p) in (before, after), "preserving edited file " + name)
        if before:
            b = checked(db, "backup/" + before)
            check(current(b) == before, "damaged backup")
            backups[name] = b.read_bytes()
    for name, (before, after) in changes.items():
        p = checked(root, name)
        if current(p) == after:
            if before:
                store(p, backups[name])
            else:
                p.unlink()
    store(db / "managed.json", encoded(journal["previous"]))
    (db / "last.json").unlink()
    print("Rolled back managed changes. Local runtime, backups and empty directories retained.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preview", "apply", "rollback"))
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--project")
    parser.add_argument("--platform", action="append")
    parser.add_argument("--review", choices=("advisory", "independent"), default="advisory")
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--confirm")
    engine = parser.add_mutually_exclusive_group()
    engine.add_argument("--codex", type=Path, help="absolute path to a reviewed native Codex binary")
    engine.add_argument("--auto-codex", action="store_true", help="opt in to discovery even in a synthetic lab")
    engine.add_argument("--manual", action="store_true", help="manual installation without Codex")
    parser.add_argument("--probe", action="store_true",
                        help="authorize one live model call on confirmed apply only")
    a = parser.parse_args()
    root = a.target.resolve(strict=True)
    check(not root.is_relative_to(HERE) and not HERE.is_relative_to(root), "use a separate game checkout")
    repo = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--show-toplevel"], text=True).strip()
    check(Path(repo).resolve() == root, "target must be a Git root")
    db = checked(root, ".bh/install")
    for name in (".bh/runtime/active.json", ".bh/runtime/lock"):
        check(not checked(root, name).exists(), "finish or archive active work first")
    journal = load(checked(db, "last.json"))
    if a.mode == "rollback":
        return rollback(root, db, journal, a.confirm)
    check(not journal or journal.get("done"), "interrupted install, roll back " + journal.get("token", ""))
    check(a.project and re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,63}", a.project) and
          a.project != "Unconfigured", "supply --project with an identifier")
    files = payload(a.project, a.platform or ["native"], a.synthetic, a.review)
    previous = load(checked(db, "managed.json"))
    check(not previous or previous["project"] == a.project, "project mismatch")
    managed = previous.get("files", {})
    check(not set(managed).difference(files), "retired files require explicit migration")
    changes, inventory, result = {}, {}, {}
    for name, raw in files.items():
        path = checked(root, name)
        old, new = current(path), checksum(raw)
        inventory[name] = old
        if old and name in SEEDS and name in managed:
            if name == ".bh/project.json":
                config = load(path)
                check(config["project"] == a.project and config["synthetic"] == a.synthetic, "seed mismatch")
            result[name] = old
            continue
        if old != new:
            check(not old or managed.get(name) == old, "collision or local edits " + name)
            changes[name] = [old, new]
        result[name] = new
    manual = a.manual or (a.synthetic and a.codex is None and not a.auto_codex)
    check(not (manual and a.probe), "--probe needs a Codex install. For labs supply --codex or --auto-codex")
    receipt = dict(mode="manual") if manual else codex_install.inspect(a.codex)
    token = checksum(encoded([str(root), previous, inventory, changes, result, receipt, a.probe]))
    print(json.dumps(dict(project=a.project, token=token, changes=list(changes),
                          preserved=len(files)-len(changes), preflight=receipt, probe_requested=a.probe)))
    if a.mode == "preview":
        return
    check(token == a.confirm, "stale or missing preview token")
    if a.probe:
        receipt["probe"] = codex_install.probe(receipt)
        receipt["probe"]["at"] = datetime.now(timezone.utc).isoformat()
        print("Compatibility probe passed. Raw tokens", receipt["probe"]["total_tokens"])
    if not changes:
        old = previous.get("preflight", {})
        if a.probe or any(old.get(k) != v for k, v in receipt.items() if k != "probe"):
            store(db / "managed.json", encoded(dict(previous, preflight=receipt)))
        print("No overlay changes")
        return
    for name, (before, _) in changes.items():
        if before:
            raw = checked(root, name).read_bytes()
            check(checksum(raw) == before, "changed during install")
            store(checked(db, "backup/" + before), raw)
    journal = dict(token=token, previous=previous, changes=changes, done=False)
    store(db / "last.json", encoded(journal))
    for name, (before, after) in changes.items():
        path = checked(root, name)
        check(current(path) == before, "changed during install, roll back")
        store(path, files[name])
        check(current(path) == after, "post-write mismatch")
    store(db / "managed.json", encoded(dict(project=a.project, files=result, preflight=receipt)))
    journal["done"] = True
    store(db / "last.json", encoded(journal))
    print("Installed", len(changes), "managed files")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print("STOP", exc, file=sys.stderr)
        sys.exit(2)
