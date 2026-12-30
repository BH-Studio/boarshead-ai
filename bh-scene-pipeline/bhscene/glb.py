"""Decode the deliberately narrow static mesh profile used by the pilot."""

import math
import struct

from .io import check, decode


def _index(array, n):
    check(type(n) is int and 0 <= n < len(array), "GLB index out of range")
    return array[n]


def _unpack(data):
    check(len(data) >= 28, "short GLB")
    magic, version, size, n, tag = struct.unpack_from("<4sIII4s", data)
    check((magic, version, size, tag) == (b"glTF", 2, len(data), b"JSON")
          and n % 4 == 0 and 28+n <= size, "GLB header or JSON chunk")
    count, label = struct.unpack_from("<I4s", data, 20+n)
    check(label == b"BIN\0" and count % 4 == 0 and 28+n+count == size, "GLB binary chunk")
    doc = decode(data[20:20+n])
    check(doc["asset"]["version"] == "2.0" and len(doc["buffers"]) == 1, "GLB version/buffer")
    length = doc["buffers"][0]["byteLength"]
    check(type(length) is int and 0 <= count-length <= 3, "GLB byteLength")
    return doc, data[28+n:28+n+length]


def _closed(value):
    if isinstance(value, list):
        for elem in value:
            _closed(elem)
    elif isinstance(value, dict):
        for key, item in value.items():
            check(key not in {"uri", "extensions", "extensionsUsed", "extensionsRequired",
                              "images", "textures", "animations", "skins", "cameras",
                              "targets", "sparse", "byteStride", "extras"}
                  and not key.endswith("Texture"), f"unsupported GLB {key}, bake to solid materials")
            _closed(item)


def _values(doc, blob, index, shape):
    acc = _index(doc["accessors"], index)
    view = _index(doc["bufferViews"], acc["bufferView"])
    check(view["buffer"] == 0 and acc["type"] == shape and not acc.get("normalized"),
          "GLB accessor type/buffer")
    kind = acc["componentType"]
    if shape == "SCALAR":
        check(kind in (5121, 5123, 5125), "GLB index type")
        fmt = {5121: "<B", 5123: "<H", 5125: "<I"}[kind]
    else:
        check(kind == 5126, "GLB attributes need float32")
        fmt = "<3f" if shape == "VEC3" else "<2f"
    step = struct.calcsize(fmt)
    offset, size = view.get("byteOffset", 0), view["byteLength"]
    start, n = acc.get("byteOffset", 0), acc["count"]
    check(all(type(x) is int and x >= 0 for x in (offset, size, start, n))
          and 0 < n <= 500_000 and offset+size <= len(blob) and start+step*n <= size
          and (offset+start) % min(step, 4) == 0, "GLB accessor bounds or alignment")
    rows = list(struct.iter_unpack(fmt, blob[offset+start:offset+start+step*n]))
    check(all(math.isfinite(x) for row in rows for x in row), "non-finite GLB attribute")
    return rows


def read_parts(data):
    """Return local (material name, linear RGB, triangles) for supported GLB bytes."""
    doc, blob = _unpack(data)
    _closed(doc)
    check(doc["scene"] == 0 and len(doc["scenes"]) == 1 and doc["scenes"][0]["nodes"] == [0]
          and len(doc["nodes"]) == len(doc["meshes"]) == 1
          and doc["nodes"][0]["mesh"] == 0 and set(doc["nodes"][0]) <= {"name", "mesh"},
          "GLB must hold one untransformed local mesh")
    out = []
    total = 0
    for p in doc["meshes"][0]["primitives"]:
        attrs = p["attributes"]
        check(p.get("mode", 4) == 4 and set(attrs) <= {"POSITION", "NORMAL", "TEXCOORD_0"},
              "expected static triangles with flat materials")
        pos = _values(doc, blob, attrs["POSITION"], "VEC3")
        normal = _values(doc, blob, attrs["NORMAL"], "VEC3")
        check(len(pos) == len(normal) and all(abs(math.hypot(*n)-1) < 0.001 for n in normal),
              "GLB normals")
        if "TEXCOORD_0" in attrs:
            check(len(_values(doc, blob, attrs["TEXCOORD_0"], "VEC2")) == len(pos), "GLB UVs")
        if "indices" in p:
            indices = _values(doc, blob, p["indices"], "SCALAR")
            pos = [_index(pos, i) for i, in indices]
        total += len(pos)
        check(total <= 500_000 and len(pos) % 3 == 0, "GLB triangle count")
        mat = _index(doc["materials"], p["material"])
        color = mat["pbrMetallicRoughness"]["baseColorFactor"]
        check(len(color) == 4 and all(type(c) in (float, int) and 0 <= c <= 1 for c in color)
              and color[3] == 1 and mat.get("alphaMode", "OPAQUE") == "OPAQUE", "GLB solid color")
        out.append((mat.get("name", "Surface"), color[:3], [pos[i:i+3] for i in range(0, len(pos), 3)]))
    check(out, "GLB has no primitives")
    return out
