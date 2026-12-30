"""Exercise the installed C++ checker against tiny, disposable clean and faulty controls."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "project-template/Tools/BH"))
import cpp_quality as cpp
sys.path.pop(0)

CLEAN = "int speed(double units) { return static_cast<int>(units); }"
UNUSED = "int speed(double units) { return 0; }"
# Type.4 flags qualifier removal. A numeric cast alone need not trigger this check.
BORROW = "const int* read_only(const int* source) { return source; }"
CAST = "int* read_only(const int* source) { return (int*)source; }"
SANITIZERS = {
    "undefined": (
        "int main() { volatile int value = __INT_MAX__; return value + CHANGE == 0; }",
        "runtime error: signed integer overflow"),
    "address": (
        # ASan bounds only. LeakSanitizer cannot run on traced hosts and is a different measurement.
        'extern "C" const char* __asan_default_options() { return "detect_leaks=0"; }\n'
        "int main() { volatile int i = CHANGE; int* p = new int[1]{0}; int n = p[i]; delete[] p; return n; }",
        "AddressSanitizer: heap-buffer-overflow"),
}


def diagnostic(source, code, compiler, tidy=None, expected=None, marker=""):
    source.write_text(code + "\n", encoding="utf8")
    _, failed, detail = cpp.inspect_unit(source, compiler, tidy)
    if failed != expected or marker not in detail:
        raise AssertionError(f"expected {expected or 'clean'} {marker}, got {failed}: {detail[:500]}")


def sanitizer(work, compiler, name):
    """Execute only the two built-in fixtures, never an incoming game binary."""
    template, marker = SANITIZERS[name]
    source = work / "runtime.cpp"
    for changed in (0, 1):
        source.write_text(template.replace("CHANGE", str(changed)), encoding="utf8")
        build = work / f"{name}{changed}.exe"
        code, detail = cpp.invoke([compiler[0], "-std=c++17", "-O0", "-fsanitize=" + name,
                                   "-fno-sanitize-recover=all", str(source), "-o", str(build)])
        if code:
            if not changed and any(s in detail for s in ("unsupported", "unrecognized", "cannot find -l",
                                                          "cannot open file", "library not found")):
                raise cpp.Unavailable(f"{name} sanitizer unavailable: {detail[:300]}")
            raise ValueError(f"{name} control did not build: {detail[:300]}")
        code, detail = cpp.invoke([str(build)])
        if not changed:
            if code or detail.strip():
                raise ValueError(f"{name} clean runtime failed: {detail[:300]}")
        elif not code or marker not in detail:
            raise AssertionError(f"{name} control missed {marker}: {detail[:300]}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--compiler", choices=cpp.COMPILERS, default="clang++")
    parser.add_argument("--tidy", action="store_true")
    parser.add_argument("--ubsan", action="store_true")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args(argv)
    try:
        compiler = cpp.tool(args.compiler)
        tidy = cpp.tool("clang-tidy") if args.tidy else None
        print(args.compiler, compiler[1])
        if tidy:
            print("clang-tidy", tidy[1])
        with tempfile.TemporaryDirectory(prefix="bh-controls-") as tmp:
            work = Path(tmp).resolve()
            source = work / "check.cpp"
            diagnostic(source, CLEAN, compiler, tidy)
            diagnostic(source, UNUSED, compiler, expected="warnings", marker="unused-parameter")
            print("PASS compiler clean and unused parameter")
            if tidy:
                diagnostic(source, BORROW, compiler, tidy)
                diagnostic(source, CAST, compiler, tidy, "tidy", "cppcoreguidelines-pro-type-cstyle-cast")
                print("PASS clang-tidy clean and C-style cast")
            for name, enabled in (("undefined", args.ubsan), ("address", args.asan)):
                if enabled:
                    sanitizer(work, compiler, name)
                    print("PASS", name, "sanitizer clean and seeded fault")
        return 0
    except cpp.Unavailable as exc:
        print("BLOCKED", exc, file=sys.stderr)
        return 2
    except AssertionError as exc:
        print("FAIL", exc, file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print("ERROR", exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
