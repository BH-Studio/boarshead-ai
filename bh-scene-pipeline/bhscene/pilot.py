"""Literal independent expectations. No imports from any authoring adapter."""

import math

from .geometry import check_original
from .io import check


def _near(actual, expected, label, tolerance=0.001):
    check(math.dist(actual, expected) <= tolerance, f"{label} expected {expected}, got {actual}")


def expectations(by_id, variant):
    check(variant in ("base", "edited"), "unknown pilot variant")
    check(set(by_id["assets"]) == {"module", "beacon"}, "expected module and beacon")
    placements = by_id["placements"]
    markers = by_id["markers"]
    boxes = by_id["collisions"]
    repeat = sum(p["asset"] == "module" for p in placements.values())
    check(repeat == 4 and len(placements) == 5, f"module count {repeat}/4, placements {len(placements)}/5")
    check(len(boxes) == 4, f"box count {len(boxes)}/4")
    for uid, center in {"module_a": [-3, 0, -2], "module_b": [3, 0, -2], "module_c": [-3, 0, -8],
                        "module_d": [3, 0, -8], "beacon_a": [7, 0, -5]}.items():
        check(uid in placements, f"missing {uid}")
        row = placements[uid]
        check(row["asset"] == uid[:-2], f"{uid} asset")
        _near(row["position"], center, uid + ".position")
        _near(row["scale"], [1, 1, 1], uid + ".scale", 1e-6)
        target = [0, math.sqrt(0.5), 0, math.sqrt(0.5)] if uid == "module_d" else [0, 0, 0, 1]
        _near(row["rotation"] if row["rotation"][3] >= 0 else [-v for v in row["rotation"]],
              target, uid + ".rotation", 1e-5)
        if uid == "beacon_a":
            continue
        key = "box_" + uid[-1]
        check(key in boxes and boxes[key]["owner"] == uid, f"{key} needs owner {uid}")
        _near(boxes[key]["center"], [0, 0, 0], key + ".center")
        _near(boxes[key]["size"], [2, 2, 2], key + ".size")
    for uid, point in {"spawn_a": [2 if variant == "edited" else 1, 2, 3], "dock_a": [0, 1, -6]}.items():
        check(uid in markers and markers[uid]["type"] == uid[:-2], f"missing or wrong type {uid}")
        _near(markers[uid]["position"], point, uid + ".position")
        _near(list(map(abs, markers[uid]["rotation"])), [0, 0, 0, 1], uid + ".rotation", 1e-5)
    check(len(markers) == 2, f"marker count {len(markers)}/2")


def geometry_probe(asset, parts):
    """Measure actual local vertices, including the front panel's position."""
    hull, stripe = [], []
    for _, (r, g, b), triangles in parts:
        dest = stripe if r > 0.8 and g > 0.6 and b < 0.2 else hull
        dest.extend(pt for tri in triangles for pt in tri)
    check(len(hull) == 36, f"{asset} hull triangle count {len(hull)//3}/12")
    check(len(stripe) == (6 if asset == "module" else 0), f"{asset} stripe triangle count")
    half = 1 if asset == "module" else 0.5
    check(hull, f"empty {asset} hull")
    for op, sign in [(min, -1), (max, 1)]:
        _near([op(axis) for axis in zip(*hull)], [sign*half]*3, asset + " visual bounds")
        if asset == "module":
            check(stripe, "missing yellow stripe")
            _near([op(axis) for axis in zip(*stripe)], [0.5+sign*0.175, sign*0.8, -1.01],
                  "stripe visual bounds")
    check_original(asset, [tri for _, _, group in parts for tri in group])
