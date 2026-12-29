"""Check a selected lab trace and its images against a trusted local BH receipt.

This diagnostic verifies file consistency only. It cannot authenticate a receipt,
qualify a production build, advance the coordinator or issue an acceptance.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path


def check(ok, label):
    if not ok:
        raise ValueError(label)


def unique(pairs):
    values = dict(pairs)
    check(len(values) == len(pairs), "duplicate JSON field")
    return values


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_file(path):
    check(path.is_file() and not path.is_symlink() and not path.is_junction()
          and path.stat().st_nlink == 1 and path.stat().st_size <= 2_097_152,
          "missing, linked or oversized " + path.name)
    return path.read_bytes()


def audit(root, name):
    """Audit one completed fixture check. Use only fixed paths, never paths supplied by the report."""
    root = Path(root)
    check(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", name), "invalid check ID")
    check(re.fullmatch(r"[0-9a-f]{32}", root.name), "expected a run ID directory")
    folder = root / name
    for path in (root, folder):
        check(path.is_dir() and not path.is_symlink() and not path.is_junction(), "invalid directory")
    receipt = parse(read_file(root / "receipt.json"))
    check(receipt["run"] == root.name, "receipt run ID mismatch")
    rows = [r for r in receipt["results"] if r["id"] == name]
    check(len(rows) == 1 and rows[0]["status"] in ("PASS", "FAIL"), "missing or incomplete check")
    direct = ("stdout", "stderr", "result")
    files = set(direct) | {"trace.json", "t0.png", "t9.png", "t10.png"}
    if (folder / "evidence.json").exists():
        files.add("evidence.json")
        direct = files
    check({p.name for p in folder.iterdir()} == files, "unexpected or missing fixture file")
    data = {f: read_file(folder / f) for f in files}
    prefix = "runs/" + root.name + "/" + name + "/"
    entries = [a for a in receipt["artifacts"] if a["path"].startswith(prefix)]
    check(len(entries) == len(direct) and {a["path"]: a["sha256"] for a in entries}
          == {prefix + f: digest(data[f]) for f in direct}, "receipt artifact mismatch")
    lines = data["stdout"].decode("utf8").splitlines()
    check(len(lines) == 2 and lines[1] == "trace-sha256 " + digest(data["trace.json"]),
          "trace digest mismatch")
    trace = parse(data["trace.json"])
    if "evidence.json" in files:
        manifest = dict(version=1, run=root.name, check=name, plan=receipt["plan"],
                        candidate=receipt["candidate"], target="web", build_sha256=trace["scene_sha256"],
                        files=[dict(name=f, sha256=digest(data[f]))
                               for f in sorted(("trace.json", "t0.png", "t9.png", "t10.png"))])
        check(parse(data["evidence.json"]) == manifest, "manifest mismatch")
    samples = trace["samples"]
    check([s["frame"] for s in samples] == ["t0", "t9", "t10"], "unexpected frame list")
    for label, sample in zip(("t0", "t9", "t10"), samples):
        check(digest(data[label + ".png"]) == sample["sha256"], "frame digest mismatch " + label)
    return trace


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("run", type=Path, help="Directory containing the trusted receipt.json")
    parser.add_argument("check_id", help="One completed playtest check to inspect")
    args = parser.parse_args()
    try:
        audit(args.run, args.check_id)
    except (OSError, ValueError, AttributeError, KeyError, TypeError, RecursionError) as exc:
        parser.exit(2, "Audit stopped. " + str(exc) + "\n")
    print("Receipt files, trace and three frame digests match for", args.check_id)


if __name__ == "__main__":
    main()
