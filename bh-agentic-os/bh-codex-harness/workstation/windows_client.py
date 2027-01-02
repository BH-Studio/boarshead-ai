"""Private, opt-in workstation checks. The game owns its build pins and packaging."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent / "windows-client"
TRIPLET = "x64-windows"
LIBRARIES = ("SDL3", "SDL3_ttf")
DXC = Path("tools/directx-dxc/dxc.exe")


def local(path):
    return path.is_absolute() and not path.drive.startswith("\\\\") and ";" not in str(path)


def prefixes(cache, vs):
    """Look only at named tool locations and managed caches, never arbitrary game trees."""
    for name in ("SDL3_ROOT", "SDL3_ttf_ROOT", "CMAKE_PREFIX_PATH"):
        for path in os.environ.get(name, "").split(";"):
            if path and local(Path(path)):
                yield Path(path)
    if os.environ.get("VCPKG_ROOT"):
        yield Path(os.environ["VCPKG_ROOT"]) / "installed" / TRIPLET
    yield vs / "VC/vcpkg/installed" / TRIPLET
    yield cache / "client" / TRIPLET
    for prior in sorted(cache.parents[1].glob("*/windows-client"), reverse=True):
        if re.fullmatch(r"\d+\.\d+\.\d+(?:\.\d+)?", prior.parent.name):
            yield prior / "client" / TRIPLET
            yield prior / "dxc" / TRIPLET
    yield cache / "dxc" / TRIPLET


def sdk_paths():
    roots = [Path(os.environ.get("ProgramFiles(x86)", "")) / "Windows Kits/10"]
    if os.environ.get("WindowsSdkDir"):
        roots.insert(0, Path(os.environ["WindowsSdkDir"]))
    for root in roots:
        if local(root):
            executables = (p for p in root.glob("bin/10.*/x64/dxc.exe")
                           if re.fullmatch(r"10(?:\.\d+){3}", p.parents[1].name))
            yield from sorted(executables, key=lambda p: tuple(map(int, p.parents[1].name.split("."))), reverse=True)


def on_path(name):
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if entry and local(Path(entry)):
            yield Path(entry) / name


def inspect_client(prefix):
    files = {}
    for lib in LIBRARIES:
        header = prefix / "include" / lib / ("SDL_version.h" if lib == "SDL3" else "SDL_ttf.h")
        stem = "SDL" if lib == "SDL3" else "SDL_TTF"
        if not all((prefix / part).is_file() for part in (f"lib/{lib}.lib", f"bin/{lib}.dll")):
            raise ValueError(f"Missing {lib} import library or DLL")
        content = header.read_text(encoding="utf-8")
        version = []
        for part in ("MAJOR", "MINOR", "MICRO"):
            found = re.search(rf"^#define\s+{stem}_{part}_VERSION\s+(\d+)\b", content, re.M)
            if not found:
                raise ValueError(f"Unknown {lib} header version")
            version.append(int(found[1]))
        if version[0] != 3 or version[1] < 2:
            raise ValueError(f"{lib} requires the 3.2+ API in major version 3")
        directories = (prefix / "share" / lib.lower(), prefix / "lib/cmake" / lib, prefix / "cmake")
        config = next((d for d in directories if (d / f"{lib}Config.cmake").is_file()
                       or (d / f"{lib.lower()}-config.cmake").is_file()), None)
        if not config:
            raise ValueError(f"Missing {lib} CMake config")
        files[lib + "_DIR"] = str(config)
        files[lib + "Version"] = ".".join(map(str, version))
    return dict(WindowsClientRoot=str(prefix), **files)


def select(paths, compiler_paths, explicit_root=None, explicit_dxc=None):
    """Any partial installation prevents a silent duplicate. Explicit paths never fall back."""
    tools = {}
    issue = None
    for path in ([explicit_root] if explicit_root is not None else paths):
        if not local(path):
            if explicit_root is not None:
                raise ValueError("Use a trusted absolute local -WindowsClientRoot")
            continue
        if explicit_root is None and not any((path / part).exists() for lib in LIBRARIES
                for part in (f"include/{lib}", f"lib/{lib}.lib", f"bin/{lib}.dll", f"share/{lib.lower()}")):
            continue
        try:
            tools.update(inspect_client(path))
            break
        except (ValueError, OSError) as exc:
            issue = exc
    if not tools and issue:
        raise ValueError(f"Repair existing SDL prefix or select -WindowsClientRoot. {issue}")
    candidates = [explicit_dxc] if explicit_dxc is not None else compiler_paths
    for path in candidates:
        if local(path) and path.name.lower() == "dxc.exe" and path.is_file() and path.stat().st_size:
            tools["DXC"] = str(path)
            tools["DXCSHA256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            break
        if explicit_dxc is not None or path.exists():
            raise ValueError("Select a working local x64 dxc.exe using -DxcPath")
    return tools


def command(argv, cwd, timeout=120, dlls=None):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(
        ("VCPKG_", "BH_", "GITHUB_", "CMAKE_", "GIT_CONFIG_"))}
    env.update(VCPKG_DISABLE_METRICS="1", VCPKG_BINARY_SOURCES="clear", GIT_TERMINAL_PROMPT="0",
               VSCMD_SKIP_SENDTELEMETRY="1")
    if dlls:
        env["PATH"] = str(dlls) + os.pathsep + str(Path(os.environ["SystemRoot"]) / "System32")
    result = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=timeout)
    if result.returncode:
        raise ValueError(f"{Path(argv[0]).name} failed ({result.returncode}). "
                         + result.stdout.decode("utf-8", "replace")[-1000:])
    return result.stdout


def provision(cache, vs, feature):
    candidates = [vs / "VC/vcpkg/vcpkg.exe", *on_path("vcpkg.exe")]
    if os.environ.get("VCPKG_ROOT"):
        candidates.insert(0, Path(os.environ["VCPKG_ROOT"]) / "vcpkg.exe")
    exe = next((p for p in candidates if local(p) and p.is_file()), None)
    if not exe:
        raise ValueError("Enable the Visual Studio vcpkg component or expose vcpkg.exe on PATH")
    destination = cache / feature
    if destination.exists() or destination.is_symlink() or destination.is_junction():
        raise ValueError(f"Existing incomplete cache preserved. Inspect {destination}")
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as scratch:
        # Keep registry settings and temporary vcpkg files outside the checkout.
        (Path(scratch) / "vcpkg.json").write_bytes((SOURCE / "vcpkg.json").read_bytes())
        stage = Path(scratch) / "installed"
        command([exe, "install", f"--x-manifest-root={scratch}", f"--x-install-root={stage}",
                 f"--triplet={TRIPLET}", f"--x-feature={feature}"], Path(scratch), timeout=3600)
        if feature == "client":
            inspect_client(stage / TRIPLET)
        elif not (stage / TRIPLET / DXC).is_file():
            raise ValueError("DXC missing after vcpkg installation")
        stage.rename(destination)


def resolve(args, changes):
    paths = list(dict.fromkeys(prefixes(args.cache, args.vs)))
    dxc = [*(p / DXC for p in ([args.root] if args.root else []) + paths), *sdk_paths(), *on_path("dxc.exe")]
    tools = select(paths, dxc, args.root, args.dxc)
    missing = [name for name, key in (("client", "WindowsClientRoot"), ("dxc", "DXC")) if key not in tools]
    if missing and not args.install:
        raise ValueError("Missing " + ", ".join(missing) + ". Supply paths or run -WindowsClient -Install.")
    for feature in missing:
        changes.append("vcpkg x64-windows " + feature)
        provision(args.cache, args.vs, feature)
    if missing:
        tools = select(paths, dxc, args.root, args.dxc)
        if not {"WindowsClientRoot", "DXC"} <= tools.keys():
            raise ValueError("Provisioned client dependencies could not be verified")
    return tools


def smoke(tools, cmake, ninja):
    with tempfile.TemporaryDirectory(prefix="bh-client-") as tmp:
        build = Path(tmp)
        command([cmake, "-S", SOURCE, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 "-DCMAKE_CXX_COMPILER=cl.exe", f"-DCMAKE_MAKE_PROGRAM:FILEPATH={ninja}",
                 f"-DSDL3_DIR:PATH={tools['SDL3_DIR']}", f"-DSDL3_ttf_DIR:PATH={tools['SDL3_ttf_DIR']}",
                 f"-DCMAKE_PREFIX_PATH:PATH={tools['WindowsClientRoot']}",
                 f"-DDXC_EXECUTABLE:FILEPATH={tools['DXC']}"], build)
        command([cmake, "--build", build], build)
        shader = (build / "probe.dxil").read_bytes()
        if len(shader) < 64 or not shader.startswith(b"DXBC") or b"DXIL" not in shader:
            raise ValueError("Expected a compiled DXIL container")
        output = command([build / "bh_probe.exe"], build, timeout=20, dlls=Path(tools["WindowsClientRoot"]) / "bin")
        if output.strip() != b"BH SDL and TTF runtime versions match":
            raise ValueError("Runtime probe did not confirm the selected libraries")
        return hashlib.sha256(shader).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("vs", "cache", "root", "dxc", "cmake", "ninja"):
        parser.add_argument("--" + key, type=Path, required=key in ("vs", "cache"))
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)
    report = {"tools": {}, "changes": [], "shader": "", "error": ""}
    try:
        if sys.platform != "win32" or not local(args.vs) or not local(args.cache):
            raise ValueError("Use local paths on a native Windows host")
        report["tools"] = resolve(args, report["changes"])
        if args.smoke:
            if not args.cmake or not args.ninja:
                raise ValueError("CMake and Ninja are required for the compiler probe")
            report["shader"] = smoke(report["tools"], args.cmake, args.ninja)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        report["error"] = str(exc)
    print(json.dumps(report))
    return 2 if report["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
