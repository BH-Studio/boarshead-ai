"""BH Scene Exporter. Pure data boundary, also tested without Unreal Editor."""

import math

from bhscene.geometry import check_original, fingerprint, mesh_glb
from bhscene.io import encode, publish

VERSION = "0.1.0"
ANCHORS = ("module_a", "module_b", "module_c", "module_d")
MARKERS = {"spawn_a": "spawn", "dock_a": "dock"}
ROLES = ("rack", "beacon_a", *ANCHORS, *MARKERS)
BODY = (0.025, 0.18, 0.48)
STRIPE = (1.0, 0.8, 0.01)
BEACON = (0.07, 0.65, 0.5)


def _round(v):
    if not all(math.isfinite(x) for x in v):
        raise ValueError("non-finite Unreal transform or vertex")
    return [round(x, 8) or 0 for x in v]


def point(v):
    x, y, z = v
    return _round([y / 100, z / 100, -x / 100])


def local_cm(v):
    x, y, z = v
    return (-100 * z, 100 * x, 100 * y)


def pose(translation, quaternion, scale):
    x, y, z, w = quaternion
    if not math.isclose(math.hypot(*quaternion), 1.0, abs_tol=1e-5):
        raise ValueError("invalid Unreal quaternion")
    # Quaternion vector parts are axial vectors. Under reflection use det(C) C.
    q = _round([-y, -z, x, w])
    if next(v for v in reversed(q) if v) < 0:
        q = _round([-v for v in q])
    sx, sy, sz = scale
    if min(scale) <= 0:
        raise ValueError("mirrored or zero Unreal scale")
    return dict(position=point(translation), rotation=q, scale=_round([sy, sz, sx]))


def face(vertices, normal):
    """Use Unreal's geometric normal to resolve winding after changing basis."""
    tri = [point(v) for v in vertices]
    a, b, c = tri
    u, v = [p-q for p, q in zip(b, a)], [p-q for p, q in zip(c, a)]
    n = [u[i-2]*v[i-1] - v[i-2]*u[i-1] for i in range(3)]
    nx, ny, nz = normal
    dot = sum(x*y for x, y in zip(n, (ny, nz, -nx)))
    if not math.isfinite(dot) or abs(dot) < 1e-12:
        raise ValueError("degenerate Unreal triangle or invalid normal")
    if dot < 0:
        tri.reverse()
    # Canonical cyclic order preserves orientation.
    return min(tri[i:] + tri[:i] for i in range(3))


def direct_asset(asset, triangles):
    check_original(asset, triangles)
    if asset == "beacon":
        return mesh_glb([("beacon", BEACON, sorted(triangles))])
    shell, stripe = [], []
    for tri in sorted(triangles):
        # Dedicated front panel lies beyond the 2 m hull.
        (stripe if all(p[2] < -1.005 for p in tri) else shell).append(tri)
    if len(shell) != 12 or len(stripe) != 2:
        raise ValueError("module needs the pilot hull and front panel, bake or replace")
    return mesh_glb([("body", BODY, shell), ("stripe", STRIPE, stripe)])


def bind_instances(anchors, instances):
    """Join marked authoring anchors to the actual ISM world poses, bijectively."""
    if len(instances) != len(ANCHORS):
        raise ValueError(f"rack instance count {len(instances)}, expected {len(ANCHORS)}")
    used = set()
    placements = []
    for name in ANCHORS:
        anchor = anchors[name]
        matches = [i for i, p in enumerate(instances)
                   if all(math.dist(anchor[k], p[k]) < 1e-5 for k in anchor)]
        if len(matches) != 1 or matches[0] in used:
            raise ValueError(f"{name} lacks a unique ISM world pose, resync anchors")
        used.add(matches[0])
        placements.append(dict(id=name, asset="module", **instances[matches[0]]))
    return placements


def source(version, poses, instances, proxy, linked=None):
    placements = bind_instances(poses, instances)
    placements.append(dict(id="beacon_a", asset="beacon", **poses["beacon_a"]))
    markers = []
    for name, kind in MARKERS.items():
        p = poses[name]
        if p["scale"] != [1, 1, 1]:
            raise ValueError(f"unsupported marker scale on {name}")
        markers.append(dict(id=name, type=kind, position=p["position"], rotation=p["rotation"]))
    collisions = [dict(id="box_" + k[-1], owner=k, **proxy) for k in ANCHORS]
    scene = dict(format="bh.scene/1", id="bay",
                 assets=[dict(id=k, path=f"assets/{k}.glb") for k in ("module", "beacon")],
                 placements=placements, markers=markers, collisions=collisions)
    settings = dict(exporter=VERSION, geometry="source_model_0",
                    route="blender" if linked else "unreal")
    provenance = dict(module="permitted", beacon="permitted")
    if linked:
        settings.update(blender=linked["toolVersion"], digest=linked["sha256"],
                        module_source=linked["source"])
        provenance["module"] = linked["provenance"]
    features = [dict(id="editor_materials", required=False,
                     reason="Unreal shader graphs require baking for portable rendering",
                     fallback="Use the linked GLB materials and a flat beacon" if linked
                     else "Replace graph materials with the pilot flat palette")]
    return dict(adapter="unreal", toolVersion=version, source="synthetic_bay",
                settings=settings, provenance=provenance, features=features, scene=scene)


def write_source(directory, manifest, module, beacon):
    """Publish a complete new input to the offline packer, never overwrite a run."""
    with publish(directory) as root:
        (root / "assets").mkdir()
        (root / "assets/module.glb").write_bytes(module)
        (root / "assets/beacon.glb").write_bytes(beacon)
        (root / "source.json").write_bytes(encode(manifest))
