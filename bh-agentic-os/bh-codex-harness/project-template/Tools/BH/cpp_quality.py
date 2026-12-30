"""Opt-in C++17 diagnostics for a reviewed, self-contained translation unit."""
import argparse
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile

import common
import process_guard

COMPILERS = ("clang++", "g++")
FLAGS = ("-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-Werror")
CHECKS = ("bugprone-use-after-move", "cppcoreguidelines-pro-type-cstyle-cast", "performance-for-range-copy")
TIDY = ("--config={}", "--checks=-*," + ",".join(CHECKS))
LIMIT = 65536


class Unavailable(Exception):
    """The requested tool or capability is missing."""


def tool(name, pin=None):
    common.require(name in (*COMPILERS, "clang-tidy"), "unsupported tool")
    common.require("BH_RUN" not in os.environ or pin, "bound checks need SHA-256 tool pins")
    # Search absolute tool directories only. Preserve clang++'s driver name through symlinks.
    exe = name + (".exe" if os.name == "nt" else "")
    dirs = [d for d in os.get_exec_path() if os.path.isabs(d) and not d.startswith(("//", "\\\\"))]
    path = next((Path(d) / exe for d in dirs if os.access(Path(d) / exe, os.X_OK)
                 and (Path(d) / exe).is_file()), None)
    if path is None:
        raise Unavailable(name + " missing on the approved PATH")
    actual = common.sha(path)
    common.require(pin is None or actual == pin, name + " changed")
    return str(path), actual


def invoke(argv):
    """Keep bound children inside their runner's job. Supervise manual checks independently."""
    item = dict(name="CppDiagnostics", inputs=[], timeout=30)
    with tempfile.TemporaryDirectory(prefix="bh-cxx-") as tmp:
        folder = Path(tmp)
        stdout, stderr = folder / "stdout", folder / "stderr"
        if "BH_RUN" in os.environ:
            env = process_guard._environment(item, argv, folder, {}, None)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                code = subprocess.run(argv, cwd=folder, env=env, timeout=item["timeout"],
                                      stdin=subprocess.DEVNULL, stdout=out, stderr=err).returncode
        else:
            code = process_guard.run(item, argv, folder, item["timeout"], {})
        common.require(stdout.stat().st_size + stderr.stat().st_size <= LIMIT, "diagnostic limit exceeded")
        return code, (stdout.read_bytes() + stderr.read_bytes()).decode("utf8", errors="replace")


def completed(code, detail):
    # Unexplained nonzero exits (for instance a broken toolchain) must never trigger game repair.
    if code == 0 and not re.search(r"(?:warning|error):", detail):
        return
    if code == 1 and re.search(r":\d+:(?:\d+:)? (?:fatal )?error:", detail):
        return
    raise ValueError(f"unexpected diagnostic exit {code}: {detail[:500]}")


def inspect_unit(path, compiler, tidy=None):
    """The caller selects a trusted absolute source. Never infer options from the project."""
    common.require(path.is_absolute() and path.suffix.lower() in (".cpp", ".cc", ".cxx")
                   and path.is_file() and path.stat().st_nlink == 1
                   and 0 < path.stat().st_size <= 2**20, "expected one regular C++ source up to 1 MiB")
    before = common.sha(path)
    cxx, pin = compiler
    common.require(common.sha(Path(cxx)) == pin, "compiler pin mismatch")
    code, detail = invoke([cxx, *FLAGS, "-fsyntax-only", str(path)])
    completed(code, detail)
    failed = "warnings" if code else None
    if tidy and not failed:
        lint, lint_pin = tidy
        common.require(common.sha(Path(lint)) == lint_pin, "clang-tidy pin mismatch")
        code, listing = invoke([lint, *TIDY, "--list-checks"])
        if code or not set(CHECKS).issubset(listing.split()):
            raise Unavailable("clang-tidy lacks one or more required checks")
        code, detail = invoke([lint, *TIDY, "--quiet", "--warnings-as-errors=*",
                               str(path), "--", "-std=c++17"])
        completed(code, detail)
        if code:
            failed = "tidy"
    common.require(common.sha(path) == before, "source changed during check")
    common.require(common.sha(Path(cxx)) == pin and (not tidy or common.sha(Path(tidy[0])) == tidy[1]),
                   "tool changed during check")
    return before, failed, detail


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("source", help="reviewed project-relative path with forward slashes")
    parser.add_argument("--compiler", choices=COMPILERS, default="clang++")
    parser.add_argument("--compiler-sha256")
    parser.add_argument("--tidy", action="store_true")
    parser.add_argument("--tidy-sha256")
    args = parser.parse_args(argv)
    try:
        path = common.safe(common.ROOT / common.relative(args.source))
        common.require(args.tidy or args.tidy_sha256 is None, "tidy pin requires --tidy")
        compiler = tool(args.compiler, args.compiler_sha256)
        tidy = tool("clang-tidy", args.tidy_sha256) if args.tidy else None
        digest, failed, detail = inspect_unit(path, compiler, tidy)
        print(args.source, digest, args.compiler, compiler[1], file=sys.stderr)
        if tidy:
            print("clang-tidy", tidy[1], file=sys.stderr)
        if detail:
            print(detail, file=sys.stderr)
        if failed:
            print("cpp.failed." + failed)
            return 1
        print("cpp.warnings")
        if tidy:
            print("cpp.tidy")
        return 0
    except Unavailable as exc:
        print("BLOCKED", exc, file=sys.stderr)
        return 2
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print("ERROR", exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
