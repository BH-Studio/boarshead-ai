"""Minimal static mesh writer shared by the fixture and BH Scene Exporter."""

import hashlib
import json
import math
import struct


def _normal(tri):
    a, b, c = tri
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = [u[i-2] * v[i-1] - u[i-1] * v[i-2] for i in range(3)]
    length = math.hypot(*n)
    if not math.isfinite(length) or length < 1e-12:
        raise ValueError("degenerate triangle")
    return [x / length for x in n]


def mesh_glb(parts):
    """Encode (name, linear RGB, CCW triangles in metres) as one local mesh."""
    views, accessors, primitives, materials = [], [], [], []
    buf = bytearray()

    def attribute(values, bounds=False):
        start = len(buf)
        for row in values:
            buf.extend(struct.pack("<3f", *row))
        acc = dict(bufferView=len(views), componentType=5126, count=len(values), type="VEC3")
        if bounds:
            actual = list(struct.iter_unpack("<3f", buf[start:]))
            acc.update(min=list(map(min, zip(*actual))), max=list(map(max, zip(*actual))))
        accessors.append(acc)
        views.append(dict(buffer=0, byteOffset=start, byteLength=len(buf)-start, target=34962))
        return len(accessors)-1

    for name, color, triangles in parts:
        vertices, normals = [], []
        for tri in triangles:
            vertices.extend(tri)
            normals.extend([_normal(tri)] * 3)
        if not vertices:
            raise ValueError("empty primitive")
        attrs = dict(POSITION=attribute(vertices, True), NORMAL=attribute(normals))
        primitives.append(dict(attributes=attrs, material=len(materials)))
        materials.append(dict(name=name, pbrMetallicRoughness=dict(
            baseColorFactor=[*color, 1], metallicFactor=0, roughnessFactor=0.75)))

    gltf = dict(asset=dict(version="2.0", generator="BH Scene Pipeline"),
                scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0)],
                meshes=[dict(primitives=primitives)], materials=materials,
                buffers=[dict(byteLength=len(buf))], bufferViews=views, accessors=accessors)
    info = json.dumps(gltf, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    info += b" " * (-len(info) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(info)+len(buf), len(info), b"JSON")
            + info + struct.pack("<I4s", len(buf), b"BIN\0") + buf)


def cuboid(center, size):
    """Return twelve outward-facing triangles."""
    triangles = []
    for axis in range(3):
        for sign in (-1, 1):
            face = []
            for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                p = list(center)
                for i, factor in enumerate((sign, u, v * sign)):
                    k = (axis + i) % 3
                    p[k] += factor * size[k] / 2
                face.append(p)
            triangles.extend([[face[0], face[i], face[i+1]] for i in (1, 2)])
    return triangles


def fingerprint(triangles):
    # Keep winding. Ignore triangle order and cyclic permutation, quantize to 10 um.
    def key(tri):
        pts = [tuple(round(x * 100000) for x in p) for p in tri]
        return min(pts[i:] + pts[:i] for i in range(3))
    payload = json.dumps(sorted(key(t) for t in triangles)).encode()
    return hashlib.sha256(payload).hexdigest()


def check_original(asset, triangles):
    """Only the original box and panel may inherit the synthetic rights declaration."""
    if asset not in ("beacon", "module"):
        raise ValueError("not an original pilot asset")
    edge = 1 if asset == "beacon" else 2
    # Each face can use either diagonal, but must have its four original corners.
    reference = cuboid([0, 0, 0], [edge] * 3)
    faces = [reference[i] + [reference[i+1][-1]] for i in range(0, 12, 2)]
    if asset == "module":
        faces.append([[0.325, -0.8, -1.01], [0.325, 0.8, -1.01],
                      [0.675, 0.8, -1.01], [0.675, -0.8, -1.01]])
    if len(triangles) != 2 * len(faces):
        raise ValueError(f"unapproved {asset} triangle count")
    rounded = [[[round(x, 5) for x in p] for p in tri] for tri in triangles]
    for quad in faces:
        pair = [tri for tri in rounded if all(p in quad for p in tri)]
        a, b, c, d = quad
        if fingerprint(pair) not in (fingerprint([(a, b, c), (a, c, d)]),
                                     fingerprint([(b, c, d), (b, d, a)])):
            raise ValueError(f"unapproved {asset} geometry, check pivot and winding")
