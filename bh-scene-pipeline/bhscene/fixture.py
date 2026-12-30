"""Author the bay in centimetres independently of the acceptance table."""

import platform
from pathlib import Path

from .geometry import cuboid, mesh_glb
from .glb import read_parts
from .io import GLB_LIMIT, check, decode, encode, publish, read, sha


def read_module(directory):
    directory = Path(directory)
    meta = decode(read(directory, "module.json"))
    check(meta["format"] == "bh.asset/1" and meta["id"] == "module", "module sidecar version/id")
    check(meta["adapter"] == "blender" and meta["source"] in ("synthetic_module", "blend_module"),
          "unexpected module adapter or source")
    data = read(directory, "module.glb", GLB_LIMIT)
    check(sha(data) == meta["sha256"], "module digest mismatch")
    read_parts(data)
    check(set(meta["collision"]) == {"type", "center", "size"}
          and meta["collision"]["type"] == "box", "module needs a local box")
    check(meta["provenance"] in ("permitted", "unknown", "restricted"), "module provenance")
    return meta, data


def _position(x, y, z):
    return [y / 100, z / 100, -x / 100]


def generate(out, edited=False, module=None):
    identity = [0, 0, 0, 1]
    box = dict(type="box", center=[0, 0, 0], size=[2, 2, 2])
    settings = {"authoring": "cm-z-up", "mesh": "flat"}
    rights = {"module": "permitted", "beacon": "permitted"}
    if module:
        meta, visual = read_module(module)
        box = meta["collision"]
        settings.update(blender=meta["toolVersion"], module_source=meta["source"],
                        digest=meta["sha256"], mesh="linked_glb")
        rights["module"] = meta["provenance"]
    else:
        a, b, c, d = [(x, y, -1.01) for x, y in ((0.325, -0.8), (0.325, 0.8),
                                                (0.675, 0.8), (0.675, -0.8))]
        visual = mesh_glb([
            ("Hull", [0.025, 0.18, 0.48], cuboid([0, 0, 0], [2, 2, 2])),
            ("Stripe", [1, 0.8, 0.01], [[a, b, c], [a, c, d]]),
        ])
    beacon = mesh_glb([("Signal", [0.07, 0.65, 0.5], cuboid([0, 0, 0], [1, 1, 1]))])
    places, boxes = [], []
    for key, x, y in [("a", 200, -300), ("b", 200, 300), ("c", 800, -300), ("d", 800, 300)]:
        owner = "module_" + key
        rot = [0, 0.70710678, 0, 0.70710678] if key == "d" else identity
        places.append(dict(id=owner, asset="module", position=_position(x, y, 0),
                           rotation=rot, scale=[1, 1, 1]))
        boxes.append(dict(id="box_" + key, owner=owner, **box))
    places.append(dict(id="beacon_a", asset="beacon", position=_position(500, 700, 0),
                       rotation=identity, scale=[1, 1, 1]))
    markers = [dict(id="spawn_a", type="spawn", position=_position(-300, 200 if edited else 100, 200),
                    rotation=identity),
               dict(id="dock_a", type="dock", position=_position(600, 0, 100), rotation=identity)]
    scene = dict(format="bh.scene/1", id="bay", placements=places, collisions=boxes, markers=markers,
                 assets=[dict(id=k, path=f"assets/{k}.glb") for k in ("module", "beacon")])
    features = [dict(id="beacon_pulse", required=False, reason="Time-driven shader needs baking",
                     fallback="Solid teal beacon in place of animated pulse")]
    source = dict(adapter="fixture_blender" if module else "fixture", toolVersion=platform.python_version(),
                  source="synthetic_bay", provenance=rights, features=features, settings=settings, scene=scene)
    with publish(out) as tmp:
        (tmp / "assets").mkdir()
        (tmp / "assets/module.glb").write_bytes(visual)
        (tmp / "assets/beacon.glb").write_bytes(beacon)
        (tmp / "source.json").write_bytes(encode(source))
    return {"adapter": source["adapter"], "edited": edited}
