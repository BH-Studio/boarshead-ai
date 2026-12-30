"""Executable schema for the first version. Fail closed on unknown fields."""

import math
import re

from .io import check

GROUPS = ("assets", "placements", "markers", "collisions")
META = {"adapter", "source", "toolVersion", "settings", "features", "provenance"}


def keys(obj, names, label):
    check(isinstance(obj, dict), f"{label} must be an object")
    delta = set(obj) ^ set(names)
    check(not delta, f"{label} missing or unexpected fields: {sorted(delta)}")


def identifier(value):
    check(isinstance(value, str) and re.fullmatch("[a-z][a-z0-9_]{0,62}", value)
          and not re.fullmatch("con|prn|aux|nul|com[0-9]|lpt[0-9]", value), f"invalid ID {value!r}")
    return value


def vector(obj, field, length=3, positive=False):
    v = obj[field]
    name = f"{obj['id']}.{field}"
    check(isinstance(v, list) and len(v) == length and
          all(type(x) in (int, float) and abs(x) <= 1_000_000 and math.isfinite(x)
              and (not positive or x >= 1e-6) for x in v), f"invalid {name}: {v!r}")
    if length == 4:
        check(abs(math.hypot(*v) - 1) <= 1e-5, f"{name} needs a unit quaternion")


def scene_schema(scene):
    keys(scene, ("format", "id", *GROUPS), "scene")
    check(scene["format"] == "bh.scene/1", "unsupported scene format")
    seen = {identifier(scene["id"])}
    by_id = {}
    for group in GROUPS:
        rows = scene[group]
        check(isinstance(rows, list), f"bad {group}")
        by_id[group] = {}
        for obj in rows:
            uid = identifier(obj["id"])
            check(uid not in seen, f"duplicate ID {uid}")
            seen.add(uid)
            by_id[group][uid] = obj
        rows.sort(key=lambda item: item["id"])
    check(0 < len(scene["assets"]) <= 64, "expected 1..64 assets")
    if scene["id"] == "bay":
        required = {"assets": {"module", "beacon"}, "markers": {"spawn_a", "dock_a"},
                    "placements": {"module_a", "module_b", "module_c", "module_d", "beacon_a"},
                    "collisions": {"box_a", "box_b", "box_c", "box_d"}}
        for group, ids in required.items():
            missing = ids - by_id[group].keys()
            check(not missing, f"{group} count {len(scene[group])}, missing {sorted(missing)}")
    for obj in scene["assets"]:
        keys(obj, ("id", "path"), obj["id"])
        check(obj["path"] == f"assets/{obj['id']}.glb", f"unsafe asset path for {obj['id']}")
    for obj in scene["placements"] + scene["markers"]:
        vector(obj, "position")
        vector(obj, "rotation", 4)
    for obj in scene["placements"]:
        keys(obj, ("id", "asset", "position", "rotation", "scale"), obj["id"])
        vector(obj, "scale", positive=True)
        check(obj["asset"] in by_id["assets"], f"{obj['id']} missing asset {obj['asset']}")
    check({p["asset"] for p in scene["placements"]} == set(by_id["assets"]), "unused asset")
    for obj in scene["markers"]:
        keys(obj, ("id", "type", "position", "rotation"), obj["id"])
        check(obj["type"] in ("spawn", "dock"), f"{obj['id']} unsupported marker type")
    for obj in scene["collisions"]:
        keys(obj, ("id", "owner", "type", "center", "size"), obj["id"])
        check(obj["type"] == "box", f"{obj['id']} unsupported shape")
        check(obj["owner"] in by_id["placements"], f"{obj['id']} unknown owner")
        vector(obj, "center")
        vector(obj, "size", positive=True)
    return by_id


def _text(s):
    check(isinstance(s, str) and s.strip() and s.isascii() and s.isprintable()
          and len(s) <= 256 and not any(c in s for c in "/\\:"), "expected portable descriptive text")


def metadata(meta, assets, public):
    keys(meta, META, "metadata")
    check(meta["adapter"] in ("fixture", "fixture_blender", "unreal"), "unknown adapter")
    identifier(meta["source"])
    _text(meta["toolVersion"])
    check(isinstance(meta["settings"], dict) and meta["settings"], "missing settings")
    for k, v in meta["settings"].items():
        identifier(k)
        _text(v)
    keys(meta["provenance"], assets, "asset provenance")
    warnings = []
    for uid, status in meta["provenance"].items():
        check(status in ("permitted", "restricted", "unknown"), f"{uid} invalid provenance")
        if status != "permitted":
            message = f"{uid} provenance {status}, private use only pending rights review"
            check(not public, message)
            warnings.append(message)
    seen = set()
    check(isinstance(meta["features"], list), "features must be a list")
    for feature in meta["features"]:
        uid = identifier(feature["id"])
        check(uid not in seen, f"duplicate feature {uid}")
        seen.add(uid)
        _text(feature["reason"])
        check(feature["required"] is False, f"required {uid} unsupported: {feature['reason']}")
        keys(feature, ("id", "required", "reason", "fallback"), uid)
        _text(feature["fallback"])
        warnings.append(f"{uid}: {feature['reason']}. {feature['fallback']}")
    meta["features"].sort(key=lambda f: f["id"])
    return sorted(warnings)
