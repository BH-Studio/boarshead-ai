"""Preview, apply or roll back the last BH distribution overlay in a game Git root."""
import argparse
from contextlib import contextmanager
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
VERSION = "1.6.1.6"
CONFIG = ".bh/project.json"
CATALOG = ".bh/modules.json"
SEEDS = {CATALOG, CONFIG}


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


def shared_checks():
    """Check the distribution helpers before importing them. Never import from the target."""
    approved = json.loads((HERE / "release.json").read_bytes())["payload"]
    for helper in ("common", "identity", "registry", "rules", "nakama_contract", "meter", "efficiency", "allowance"):
        key = "Tools/BH/" + helper + ".py"
        raw = checked(PAYLOAD, key).read_bytes().replace(b"\r\n", b"\n")
        check(checksum(raw) == approved[key], "modified distribution " + key)
    sys.path.insert(0, str(PAYLOAD / "Tools/BH"))
    try:
        import common
        import identity
        return common, identity
    finally:
        sys.path.pop(0)


try:
    common, identity = shared_checks()
except (KeyError, ValueError, OSError, ImportError) as exc:
    if __name__ != "__main__":
        raise
    print("STOP restore a clean installer distribution:", exc, file=sys.stderr)
    sys.exit(2)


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
    return common.read(p) if p.is_file() else {}


def current(p):
    if not p.exists():
        return None
    check(p.is_file(), "expected regular file " + str(p))
    return checksum(p.read_bytes())


def payload(project, targets, synthetic, review):
    release = load(HERE / "release.json")
    check(release.get("version") == VERSION == common.DISTRIBUTION and release.get("contract_version") == "1.0.0",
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
    check(set(changes) <= set(load(HERE / "release.json")["payload"]), "unexpected rollback path")
    saved = {}
    for name, key in (("managed.json", "previous_receipt"), ("last.json", "previous_journal")):
        if journal.get(key):
            copy = checked(db, "backup/" + journal[key])
            check(current(copy) == journal[key], "damaged receipt backup")
            saved[name] = copy.read_bytes()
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
    if "previous_receipt" not in journal:
        saved["managed.json"] = encoded(journal["previous"])
    for name in ("managed.json", "last.json"):
        dest = checked(db, name)
        if name in saved:
            store(dest, saved[name])
        else:
            dest.unlink(missing_ok=True)
    print("Rolled back managed changes. Local runtime, backups and empty directories retained.")


class SingleValue(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"select a single {option_string}")
        setattr(namespace, self.dest, values)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("preview", "apply", "rollback"))
    parser.add_argument("--target", type=Path, action=SingleValue, required=True)
    parser.add_argument("--project", action=SingleValue, help="defaults to installed ID or registered GitHub identity")
    parser.add_argument("--registry", type=Path, action=SingleValue, help="approved framework registry JSON")
    parser.add_argument("--remote", action=SingleValue, help="Git remote name, required when ambiguous")
    parser.add_argument("--custom-id", action="store_true", help="confirm unregistered custom ID")
    parser.add_argument("--repair", action="store_true", help="repair identity, targets or private receipt")
    parser.add_argument("--ack-history", help="reviewed digest from the repair preview")
    parser.add_argument("--platform", action="append")
    parser.add_argument("--review", choices=("advisory", "independent"))
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--confirm")
    engine = parser.add_mutually_exclusive_group()
    engine.add_argument("--codex", type=Path, help="absolute path to a reviewed native Codex binary")
    engine.add_argument("--auto-codex", action="store_true", help="opt in to discovery even in a synthetic lab")
    engine.add_argument("--manual", action="store_true", help="manual installation without Codex")
    parser.add_argument("--profile", choices=("economy", "standard", "enhanced", "release"),
                        help="check all model and effort pairs for this autonomous profile")
    parser.add_argument("--no-max", action="store_true",
                        help="exclude conditional Max from Enhanced installation checks")
    parser.add_argument("--probe", action="store_true",
                        help="authorize live route probes on confirmed apply only")
    return parser.parse_args()


def idle(root):
    check(not checked(root, ".bh/runtime/active.json").exists(),
          "finish or archive the active plan before installation")


@contextmanager
def writer(root):
    # Exclude the same writers as bh.py, including during rollback.
    path = checked(root, ".bh/runtime/lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="ascii") as handle:
        handle.write(f"installer {os.getpid()}\n")
    try:
        idle(root)
        yield
    finally:
        path.unlink()


def history(root):
    """Inventory, never rewrite, identity-bearing records. Open exchanges cannot be waived."""
    evidence = {}
    for name in ("Docs/BH/Milestones", ".bh/runtime/archive", ".bh/runtime/coordination",
                 "Dependencies", ".bh/dependencies.json"):
        folder = checked(root, name)
        if not folder.exists():
            continue
        for p in sorted(folder.rglob("*")) if folder.is_dir() else [folder]:
            key = p.relative_to(root).as_posix()
            checked(root, key)
            if p.is_file():
                evidence[key] = current(p)
                if name.endswith("/coordination"):
                    envelope = load(p)
                    data = envelope["data"]
                    state = (data["outcome"] or data["response"] or {}).get("status")
                    check(common.digest(data) == envelope["sha256"] and
                          state in ("declined", "integrated", "rejected"),
                          "resolve open or inconsistent framework request first: " + key)
    return evidence


def choose(root, a, previous):
    path = checked(root, CONFIG)
    cfg = load(path)
    if path.exists():
        check(isinstance(cfg, dict) and cfg, "restore the project configuration from trusted history")
    elif previous:
        raise ValueError("missing .bh/project.json, restore the project seed from Git or backup")
    if cfg:
        check("project" in cfg or (a.repair and a.project), "missing project, use --repair --project ID")
        check("targets" in cfg or (a.repair and a.platform), "missing targets, use --repair --platform")
        check(not a.synthetic or cfg["synthetic"], "cannot convert a real project into a disposable fixture")
        check(not a.review or a.review == cfg["review"], "preserving existing review policy, inspect project.json")
        for key, value in (("project", a.project), ("targets", a.platform), ("remote", a.remote)):
            check(value is None or value == cfg.get(key) or a.repair,
                  f"existing {key} differs, use --repair on preview and apply for an intentional change")
    synthetic = cfg.get("synthetic", a.synthetic)
    project = a.project if a.project is not None else cfg.get("project")
    platforms = a.platform if a.platform is not None else cfg.get("targets")
    remote = a.remote if a.remote is not None else cfg.get("remote")
    custom = a.custom_id or (previous.get("custom") is True and project == previous.get("project"))
    if cfg:
        check(platforms is not None, "missing platform selection, preview --repair --platform")
        check(project is not None, "missing project ID, preview --repair --project")
    try:
        selection = identity.resolve(root, project, platforms, remote=remote, registry_path=a.registry,
                                     synthetic=synthetic, custom=custom)
    except ValueError as exc:
        if cfg:
            raise ValueError(f"{exc}. Inspect --registry and --remote, then preview --repair with correct values") from exc
        raise
    old_repo = previous.get("repository")
    check(not old_repo or old_repo.casefold() == (selection["repository"] or "").casefold(),
          "repository changed since installation, restore the expected remote or migrate in a clean clone")
    project = selection["project"]
    check(not previous or previous["project"] == project or a.repair,
          "private receipt project mismatch, inspect the remote and preview --repair --project ID")
    files = payload(project, selection["targets"], synthetic, cfg.get("review", a.review or "advisory"))
    updated = dict(cfg or json.loads(files[CONFIG]), **{k: selection[k] for k in ("project", "targets", "remote")})
    common.contract("project", updated)
    files[CONFIG] = path.read_bytes() if cfg == updated else encoded(updated)
    catalog = checked(root, CATALOG)
    if cfg or previous:
        check(catalog.is_file(), "missing .bh/modules.json, restore the catalog before upgrading")
    if catalog.is_file():
        files[CATALOG] = catalog.read_bytes()
    if a.repair or (not cfg and catalog.exists()):
        modules = common.contract("catalog", common.parse(files[CATALOG].decode("utf-8-sig")))["modules"]
        data = identity.snapshot(root, a.registry)
        check((common.digest(data) if data else None) == selection["registry_digest"], "registry changed")
        identity.check_modules(data, project, updated["targets"], modules, selection["warnings"], root=root)
    prior = cfg.get("targets")
    removed = [t for t in prior if t not in updated["targets"]] if isinstance(prior, list) else []
    changed_id = cfg and (cfg.get("project") != project or previous.get("project", project) != project)
    records = history(root) if changed_id or removed else {}
    selection.update(synthetic=synthetic, review=updated["review"], custom=custom,
                     checkout=str(root), history_paths=list(records),
                     prior_project=cfg.get("project"), receipt_project=previous.get("project"),
                     prior_targets=prior, removed_targets=removed, history_count=len(records),
                     history_digest=checksum(encoded(records)) if records else None,
                     target_scope="Declared only. No tooling or platform builds verified.")
    if records:
        selection["warnings"].append("Review the historical records before confirming --ack-history.")
    return selection, files


def adoption(root, files):
    """Only adopt complete, known tracked overlays. Never take ownership of arbitrary files."""
    source = checked(HERE, "migration/1.6.1.3.json")
    check(checksum(source.read_bytes().replace(b"\r\n", b"\n")) ==
          "91b4cf9d536432e5d991f85b8e92e98397aba6f7c39f8d9a2a873670878f2c23",
          "restore the approved 1.6.1.3 migration manifest")
    prior = load(source)["payload"]
    previous = checked(HERE, "migration/1.6.1.4.json")
    check(checksum(previous.read_bytes().replace(b"\r\n", b"\n")) ==
          "1f08665dd782b13b1bf36bfb76e913677629700fc978c51dd8e903c44e1bf5d3",
          "restore the approved 1.6.1.4 migration manifest")
    tracked = set(subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"]).decode().split("\0"))
    last = checked(HERE, "migration/1.6.1.5.json")
    check(checksum(last.read_bytes().replace(b"\r\n", b"\n")) ==
          "2bcc9821ef833bf8d84d1648981fa9144a7f48995daeac83ff4b92c7fa15b2ec",
          "restore the approved 1.6.1.5 migration manifest")
    for known in (load(HERE / "release.json")["payload"], load(last)["payload"], load(previous)["payload"], prior):
        if known and set(known) <= tracked and all(
                name in SEEDS or (checked(root, name).is_file() and
                                  checksum((root / name).read_bytes().replace(b"\r\n", b"\n")) == expected)
                for name, expected in known.items()):
            check(not set(known).difference(files), "retired files require explicit migration")
            return known
    raise ValueError("unknown or incomplete overlay, restore the tracked release or original private receipt")


def plan_overlay(root, a, previous, files):
    managed = previous.get("files", {})
    if not previous and checked(root, CONFIG).is_file():
        check(a.repair, "tracked overlay without private receipt, preview --repair to adopt a known installation")
        managed = adoption(root, files)
    check(not set(managed).difference(files), "retired files require explicit migration")
    changes, inventory, result = {}, {}, {}
    for name, raw in files.items():
        path = checked(root, name)
        old, new = current(path), checksum(raw)
        inventory[name] = old
        if old and name not in SEEDS:
            normalized = checksum(path.read_bytes().replace(b"\r\n", b"\n"))
            if normalized == new:
                # Keep exact checked-out bytes, including Git's CRLF rendering.
                new = old
            elif managed.get(name) not in (old, normalized):
                raise ValueError("collision or local edits " + name)
        if old != new:
            check(not old or name not in SEEDS or (a.repair and name == CONFIG),
                  "collision or local edits " + name)
            changes[name] = [old, new]
        result[name] = new
    return changes, inventory, result


def save_previous(db, name):
    p = checked(db, name)
    if p.is_file():
        raw = p.read_bytes()
        value = checksum(raw)
        store(checked(db, "backup/" + value), raw)
        return value
    return None


def main():
    a = parse_args()
    root = a.target.resolve(strict=True)
    check(not root.is_relative_to(HERE) and not HERE.is_relative_to(root), "use a separate project checkout")
    repo = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--show-toplevel"], text=True).strip()
    check(Path(repo).resolve() == root, "target must be a Git root")
    db = checked(root, ".bh/install")
    idle(root)
    check(not checked(root, ".bh/runtime/lock").exists(), "inspect existing .bh/runtime/lock before installation")
    last = checked(db, "last.json")
    state = checked(db, "managed.json")
    journal = load(last)
    if a.mode == "rollback":
        check(journal and journal.get("token") == a.confirm, "supply the last install token")
        with writer(root):
            return rollback(root, db, load(last), a.confirm)
    check(not journal or journal.get("done"), "interrupted install, roll back " + journal.get("token", ""))
    previous = load(state)
    check(not state.exists() or isinstance(previous, dict), "invalid managed receipt")
    check(not previous or (isinstance(previous.get("files"), dict) and SEEDS <= previous["files"].keys()),
          "incomplete private installation receipt, recover the original receipt or use a clean clone")
    selection, files = choose(root, a, previous)
    changes, inventory, result = plan_overlay(root, a, previous, files)
    manual = a.manual or (selection["synthetic"] and a.codex is None and not a.auto_codex)
    check(not (manual and a.probe), "--probe needs a Codex install. For labs supply --codex or --auto-codex")
    check(not (manual and a.profile), "--profile needs a Codex installation")
    check(not a.no_max or a.profile == "enhanced", "--no-max requires --profile enhanced")
    receipt = (dict(mode="manual") if manual else
               codex_install.inspect(a.codex, profile=a.profile, allow_max=not a.no_max))
    desired = dict(previous, version=VERSION, files=result, project=selection["project"],
                   repository=selection["repository"], custom=selection["custom"], preflight=receipt)
    old_preflight = previous.get("preflight", {})
    if not a.probe and all(old_preflight.get(k) == v for k, v in receipt.items() if k != "probe"):
        desired["preflight"] = old_preflight
    lease = [current(last), current(state)]
    token = checksum(encoded([str(root), lease, inventory, changes, desired, selection, a.repair, a.probe]))
    print(json.dumps(dict(selection, version=VERSION, previous_version=previous.get("version"),
                          token=token, repair=a.repair, changes=list(changes), receipt_update=desired != previous,
                          preserved=len(files)-len(changes), preflight=receipt, probe_requested=a.probe)), flush=True)
    if a.mode == "preview":
        return
    check(token == a.confirm, "stale or missing preview token, repeat preview with the same options")
    check(not selection["history_digest"] or selection["history_digest"] == a.ack_history,
          "review historical records and supply --ack-history with the preview history_digest")
    if a.probe:
        receipt["probe"] = codex_install.probe(receipt)
        receipt["probe"]["at"] = datetime.now(timezone.utc).isoformat()
        print("Compatibility probe passed. Raw tokens", receipt["probe"]["total_tokens"])
    with writer(root):
        check(lease == [current(last), current(state)] and
              all(current(checked(root, k)) == v for k, v in inventory.items()), "changed during install")
        check(choose(root, a, previous)[0] == selection, "identity or history changed, repeat preview")
        if not changes and previous and all(previous.get(k) == v for k, v in desired.items() if k != "preflight"):
            if desired != previous:
                store(state, encoded(desired))
            print("No overlay changes")
            return
        for name, (before, _) in changes.items():
            if before:
                raw = checked(root, name).read_bytes()
                check(checksum(raw) == before, "changed during install")
                store(checked(db, "backup/" + before), raw)
        journal = dict(token=token, previous=previous, changes=changes, done=False,
                       previous_receipt=save_previous(db, "managed.json"), previous_journal=save_previous(db, "last.json"))
        store(last, encoded(journal))
        for name, (before, after) in changes.items():
            path = checked(root, name)
            check(current(path) == before, "changed during install, roll back")
            store(path, files[name])
            check(current(path) == after, "post-write mismatch")
        store(state, encoded(desired))
        journal["done"] = True
        store(last, encoded(journal))
        print("Installed", len(changes), "managed files")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print("STOP", exc, file=sys.stderr)
        sys.exit(2)
