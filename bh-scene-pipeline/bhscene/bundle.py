"""Inventory generation and offline revalidation of the actual packaged bytes."""

import time
from pathlib import Path

from . import __version__
from .glb import read_parts
from .io import GLB_LIMIT, check, decode, encode, exact_names, publish, read, sha
from .pilot import expectations, geometry_probe
from .schema import GROUPS, META, keys, metadata, scene_schema


def _evaluate(root, scene, meta, public, pilot, *, output=None, digests=None):
    by_id = scene_schema(scene)
    warnings = metadata(meta, by_id["assets"], public)
    if pilot:
        check(scene["id"] == "bay", "pilot expects bay")
        expectations(by_id, pilot)
    exact_names(root / "assets", [uid + ".glb" for uid in by_id["assets"]])
    counts = {k: len(scene[k]) for k in GROUPS}
    counts.update(triangles=0, visualBytes=0)
    files = {"scene.json": sha(encode(scene))}
    for asset in scene["assets"]:
        path = asset["path"]
        data = read(root, path, GLB_LIMIT)
        files[path] = sha(data)
        if asset["id"] == "module" and "digest" in meta["settings"]:
            check(meta["settings"]["digest"] == files[path], "linked module digest mismatch")
        if digests is not None:
            check(digests.get(path) == files[path], f"{path} digest mismatch")
        parts = read_parts(data)
        counts["triangles"] += sum(len(t) for _, _, t in parts)
        counts["visualBytes"] += len(data)
        if pilot:
            geometry_probe(asset["id"], parts)
        if output:
            (output / path).write_bytes(data)
    return warnings, counts, files


def _report(meta, warnings, counts, inventory, started, stage, pilot, public):
    return dict(format="bh.report/1", adapter=meta["adapter"], toolVersion=meta["toolVersion"],
                pipeline=__version__, revision=inventory["revision"], pin=sha(encode(inventory)),
                counts=counts, warnings=warnings, errors=[], pilot=pilot, publicCheck=public,
                stages={"structure": "pass", "geometry": "pass", "inventory": "pass",
                        "pilot": "pass" if pilot else "not requested", stage: "pass"},
                elapsedMs=round(1000 * (time.perf_counter()-started), 3))


def pack(source, out, *, pilot=None, public=False):
    started = time.perf_counter()
    source, out = Path(source), Path(out)
    check(not out.resolve().is_relative_to(source.resolve()), "keep output outside the source")
    exact_names(source, ["source.json", "assets"])
    meta = decode(read(source, "source.json"))
    scene = meta.pop("scene")
    with publish(out) as tmp:
        (tmp / "assets").mkdir()
        warnings, counts, files = _evaluate(source, scene, meta, public, pilot, output=tmp)
        inv = dict(format="bh.inventory/1", pipeline=__version__, revision=sha(encode(files)),
                   files=files, **meta)
        (tmp / "scene.json").write_bytes(encode(scene))
        (tmp / "inventory.json").write_bytes(encode(inv))
        report = _report(meta, warnings, counts, inv, started, "pack", pilot, public)
        (tmp / "report.json").write_bytes(encode(report))
        validate(tmp, pilot=pilot, public=public, pin=report["pin"])
    return report


def validate(root, *, pilot=None, public=False, pin=None, inspect=False):
    started = time.perf_counter()
    root = Path(root)
    exact_names(root, ["assets", "scene.json", "inventory.json", "report.json"])
    inv_raw = read(root, "inventory.json")
    if pin is not None:
        check(pin == sha(inv_raw), "inventory pin mismatch")
    inv = decode(inv_raw)
    keys(inv, META | {"format", "pipeline", "revision", "files"}, "inventory")
    check(inv["format"] == "bh.inventory/1" and inv["pipeline"] == __version__,
          "unsupported inventory or pipeline version")
    meta = {k: inv[k] for k in META}
    raw = read(root, "scene.json")
    check(inv["files"].get("scene.json") == sha(raw), "scene.json digest mismatch")
    scene = decode(raw)
    warnings, counts, files = _evaluate(root, scene, meta, public, pilot, digests=inv["files"])
    check(raw == encode(scene) and inv_raw == encode(inv), "noncanonical scene or inventory")
    check(files == inv["files"] and inv["revision"] == sha(encode(files)), "inventory mismatch")
    # Diagnostics are deliberately outside the reproducible inventory. Never trust them as evidence.
    previous = decode(read(root, "report.json"))
    check(previous["format"] == "bh.report/1" and previous["pin"] == sha(inv_raw),
          "stale export report")
    report = _report(meta, warnings, counts, inv, started, "validate", pilot, public)
    if inspect:
        return dict(verification=report, inventory=inv, scene=scene)
    return report


def compare(base, repeat, edited, *, public=False):
    """Require exact repeats and a single intentional edit, excluding diagnostics."""
    snapshots = [validate(d, pilot=variant, public=public, inspect=True)
                 for d, variant in [(base, "base"), (repeat, "base"), (edited, "edited")]]
    first, second, last = snapshots
    before, again, after = (x["inventory"] for x in snapshots)
    differences = [k for k, v in before["files"].items() if v != again["files"].get(k)]
    check(not differences, f"nondeterministic bytes: {differences}")
    check(first["verification"]["pin"] == second["verification"]["pin"],
          "nondeterministic inventory.json")
    for k in before:
        if k not in ("revision", "files"):
            check(before[k] == after[k], f"unexpected metadata change: {k}")
    for path, digest in before["files"].items():
        if path != "scene.json":
            check(after["files"].get(path) == digest, f"unexpected geometry edit: {path}")
    spawn = next(m for m in first["scene"]["markers"] if m["id"] == "spawn_a")
    spawn["position"][0] += 1
    check(first["scene"] == last["scene"], "expected only spawn_a +1 m on X")
    check(before["files"]["scene.json"] != after["files"]["scene.json"], "stale inventory accepted")
    return dict(adapter=before["adapter"], repeat="identical", changed=["spawn_a.position.x"],
                basePin=first["verification"]["pin"], editedPin=last["verification"]["pin"])
