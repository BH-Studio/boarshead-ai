"""python -m bhscene --help"""

import argparse
import json
import struct
import sys
import time
from pathlib import Path

from . import __version__, bundle, fixture


def parser():
    root = argparse.ArgumentParser(prog="python -m bhscene", description="BH Scene Pipeline")
    root.add_argument("--version", action="version", version=__version__)
    commands = root.add_subparsers(dest="command", required=True)
    make = commands.add_parser("fixture", help="create original authoring input")
    make.add_argument("out", type=Path)
    make.add_argument("--edited", action="store_true")
    make.add_argument("--module", type=Path, help="use a Blender sidecar and GLB instead of the generated module")
    for name in ("pack", "validate", "inspect", "compare"):
        p = commands.add_parser(name)
        if name == "pack":
            p.add_argument("source", type=Path)
            p.add_argument("out", type=Path)
        elif name == "compare":
            for arg in ("base", "repeat", "edited"):
                p.add_argument(arg, type=Path)
        else:
            p.add_argument("root", type=Path)
            p.add_argument("--pin", help="expected SHA-256 of inventory.json from outside this bundle")
        if name != "compare":
            p.add_argument("--pilot", choices=("base", "edited"), help="also assert docking bay expectations")
        p.add_argument("--public", action="store_true", help="require permitted provenance on all assets")
    return root


def main():
    opts = vars(parser().parse_args())
    name = opts.pop("command")
    started = time.perf_counter()
    try:
        if name == "fixture":
            result = fixture.generate(**opts)
        elif name == "pack":
            result = bundle.pack(**opts)
        elif name == "compare":
            result = bundle.compare(**opts)
        else:
            result = bundle.validate(**opts, inspect=name == "inspect")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError,
            RecursionError, struct.error) as error:
        print(json.dumps(dict(format="bh.report/1", stages={name: "fail"}, errors=[str(error)],
                              elapsedMs=round(1000*(time.perf_counter()-started), 3))), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
