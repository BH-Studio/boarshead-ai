"""Strict JSON, closed directory reads and publication to a fresh destination."""

import hashlib
import json
import math
import os
import shutil
import stat
import tempfile
from contextlib import contextmanager
from pathlib import Path

JSON_LIMIT = 4 * 1024 * 1024
GLB_LIMIT = 32 * 1024 * 1024


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("ascii")


def decode(data):
    def number(s):
        n = float(s)
        check(math.isfinite(n), "non-finite number")
        return n

    def unique(pairs):
        out = dict(pairs)
        check(len(out) == len(pairs), "duplicate JSON key")
        return out

    check(len(data) <= JSON_LIMIT, "JSON too large")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=number, parse_float=number)


def _safe(path, directory=False):
    s = path.lstat()
    check(not (getattr(s, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
          and (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode) and s.st_nlink == 1),
          f"link or unexpected file type: {path.name}")
    return s


def read(root, relative, limit=JSON_LIMIT):
    """Only called with fixed names or schema-checked paths."""
    root = Path(root)
    _safe(root, True)
    file = root / relative
    if file.parent != root:
        _safe(file.parent, True)
    check(_safe(file).st_size <= limit, f"{relative} too large")
    with file.open("rb") as stream:
        data = stream.read(limit + 1)
    check(len(data) <= limit, f"{relative} too large")
    return data


def exact_names(directory, expected):
    _safe(directory, True)
    actual = {x.name for x in directory.iterdir()}
    check(actual == set(expected), f"unexpected or missing files: {sorted(actual ^ set(expected))}")


@contextmanager
def publish(directory):
    """One writer per destination. Never replace a previous revision."""
    directory = Path(directory)
    check(not os.path.lexists(directory), "output exists, choose a new revision directory")
    directory.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=directory.parent, prefix=".bh-"))
    try:
        yield tmp
        check(not os.path.lexists(directory), "output appeared during export")
        tmp.rename(directory)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
