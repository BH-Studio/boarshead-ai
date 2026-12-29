"""Local evidence. Derive membership from producer pins, never from a runner's report."""
import os
import re
import stat
from pathlib import Path

from common import ROOT, RUN, digest, intersect, parse, relative, require, safe, save, sha, under

FILE_LIMIT = 16 * 1024**2
SET_LIMIT = 64 * 1024**2
MANIFEST = "evidence.json"
RESERVED = {"stdout", "stderr", "result", MANIFEST, "receipt.json"}


def regular(path, limit=FILE_LIMIT, *, empty=False):
    info = safe(path).lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "expected a single regular file")
    require((empty or info.st_size) and info.st_size <= limit, "empty or oversized evidence")
    return info.st_size


def document(path):
    regular(path, 65536)
    return parse(path.read_text(encoding="utf-8-sig"))


def specification(name):
    require(name.endswith(".evidence.json"), "expected a *.evidence.json file")
    obj = document(ROOT / relative(name))
    require(isinstance(obj, dict) and set(obj) == {"version", "target", "build", "files"}
            and type(obj["version"]) is int and obj["version"] == 1, "invalid evidence contract")
    require(isinstance(obj["target"], str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",
            obj["target"]), "invalid evidence target")
    build = relative(obj["build"])
    require(not build.lower().endswith(".evidence.json") and build != name, "invalid build input")
    files = obj["files"]
    require(isinstance(files, list) and 1 <= len(files) <= 64, "declare 1 to 64 evidence files")
    for entry in files:
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,119}", relative(entry))
                and entry.lower() not in RESERVED, "unsafe or reserved evidence filename")
    require(len(set(f.lower() for f in files)) == len(files), "duplicate evidence filename")
    return obj


def inputs(paths, name=None):
    result = list(paths)
    if name is not None:
        spec = specification(name)
        result.append(name)
        if spec["build"] not in result:
            result.append(spec["build"])
    require(len({p.casefold() for p in result}) == len(result), "duplicate runner input")
    return result


def declaration(item):
    pins = {i["path"]: i["sha256"] for i in item["inputs"]}
    names = [p for p in pins if p.lower().endswith(".evidence.json")]
    if not names:
        return None
    require(len(names) == 1 and len(pins) == len(item["inputs"]), "ambiguous evidence contract")
    spec = specification(names[0])
    require(spec["build"] in pins, "unbound build")
    regular(ROOT / spec["build"], limit=2**63 - 1)
    return dict(spec, build_sha256=pins[spec["build"]])


def approve(item, package, files, protected):
    spec = declaration(item)
    if spec:
        require(spec["target"] in package["targets"], "target outside package")
    for dep in item["inputs"]:
        name = dep["path"]
        if (name.lower().endswith(".evidence.json") or Path(name).name.lower() == "lifecycle.json"
                or spec and name == spec["build"]):
            require(name in files and any(under(name, p) for p in protected)
                    and not any(intersect(name, path) for u in package["units"] for path in u["paths"]),
                    "evidence, lifecycle and build must be tracked, protected and outside unit scope")


def context(spec, subject, check):
    if not spec:
        return {}
    return dict(BH_RUN_ID=subject["run"], BH_CHECK_ID=check, BH_PLAN=subject["plan"],
                BH_CANDIDATE=subject["candidate"], BH_TARGET=spec["target"], BH_BUILD_SHA256=spec["build_sha256"])


def manifest(env, files):
    return dict(version=1, run=env["BH_RUN_ID"], check=env["BH_CHECK_ID"], plan=env["BH_PLAN"],
                candidate=env["BH_CANDIDATE"], target=env["BH_TARGET"], build_sha256=env["BH_BUILD_SHA256"],
                files=[dict(name=name, sha256=files[name]) for name in sorted(files)])


def write_manifest(build_path):
    """Call from a trusted runner after writing its sidecars, using the build it actually loaded."""
    env = os.environ
    folder = safe(Path(env["BH_RUN"]))
    require(folder == RUN / "runs" / env["BH_RUN_ID"] / env["BH_CHECK_ID"], "wrong check directory")
    require(sha(safe(Path(build_path).absolute())) == env["BH_BUILD_SHA256"], "wrong build")
    rows = {}
    for p in folder.iterdir():
        if p.name not in RESERVED:
            regular(p)
            rows[p.name] = sha(p)
    save(folder / MANIFEST, manifest(env, rows), new=True)


def exact_folder(folder, expected):
    require(safe(folder).is_dir(), "missing evidence folder")
    remaining = set(expected)
    for p in folder.iterdir():
        require(p.name in remaining, "unapproved evidence entry")
        remaining.remove(p.name)
    require(not remaining, "missing required evidence")


def collect(folder, check, spec, env):
    names = ["stdout", "stderr"]
    if check["kind"] != "output":
        names.append("result")
    if spec:
        names.extend([MANIFEST, *spec["files"]])
    exact_folder(folder, names)
    total = sum(regular(folder / name, empty=name in ("stderr", "stdout")) for name in names)
    require(total <= SET_LIMIT, "oversized evidence set")
    hashes = {name: sha(folder / name) for name in names}
    if spec:
        expected = manifest(env, {name: hashes[name] for name in spec["files"]})
        require(digest(document(folder / MANIFEST)) == digest(expected), "evidence manifest mismatch")
    return [dict(path=p.relative_to(RUN).as_posix(), sha256=hashes[p.name])
            for p in (folder / n for n in names)]


def verify(receipt, checks, bindings, *, saved=True):
    """Resolve from approved IDs and bindings. Never follow receipt paths."""
    run = receipt["run"]
    require(re.fullmatch("[a-f0-9]{32}", run), "bad run ID")
    folder = RUN / "runs" / run
    by_id = {c["id"]: c for c in checks}
    expected, rows = set(), []
    for result in receipt["results"]:
        key = result["id"]
        require(key in by_id and key not in expected, "unknown or duplicate result")
        if result["detail"] == "prerequisite did not pass":
            continue
        expected.add(key)
        if result["status"] in ("PASS", "FAIL"):
            c = by_id[key]
            spec = declaration(bindings[c["runner"]])
            rows.extend(collect(folder / key, c, spec, context(spec, receipt, key)))
    if saved:
        expected.add("receipt.json")
        path = folder / "receipt.json"
        regular(path)
        require(digest(parse(path.read_text(encoding="utf8"))) == digest(receipt), "receipt mismatch")
    exact_folder(folder, expected)
    require(rows == receipt["artifacts"], "altered raw evidence")


def portable(receipt):
    """Opaque per-run references retain hashes. Only the local receipt contains filenames."""
    return dict(receipt, artifacts=[dict(path=f"runs/{receipt['run']}/artifact-{n}", sha256=a["sha256"])
                                    for n, a in enumerate(receipt["artifacts"], 1)])
