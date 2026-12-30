"""Optional offline dependency checks for Windows release validation. No installs or test launches."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PINS = {"playwright": "1.62.0", "Pillow": "13.0.0"}


def result(status, detail):
    return {"status": status, "detail": detail}


def probe(function, *args):
    """Keep other checks running and avoid echoing local paths or tool diagnostics."""
    try:
        return function(*args)
    except subprocess.TimeoutExpired:
        return result("ERROR", "Local capability check timed out.")
    except OSError as exc:
        winerror = getattr(exc, "winerror", None)
        if winerror == 1314:
            return result("BLOCKED", "WinError 1314. Use an approved symlink-capable test host.")
        if isinstance(exc, (FileNotFoundError, PermissionError)):
            return result("BLOCKED", "Required file or permission unavailable.")
        return result("ERROR", f"Local filesystem or process error {winerror or exc.errno}.")
    except (ValueError, subprocess.SubprocessError):
        return result("ERROR", "Invalid input or tool response.")


def command(args, cwd=None):
    keys = ("SystemRoot", "SystemDrive", "WINDIR", "PATH", "PATHEXT", "COMSPEC", "LANG", "LC_ALL",
            "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR",
            "XDG_CACHE_HOME", "PLAYWRIGHT_BROWSERS_PATH")
    env = {key: os.environ[key] for key in keys if key in os.environ}
    env.update(POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off", GIT_TERMINAL_PROMPT="0")
    proc = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=15)
    return proc.returncode, proc.stdout.decode("utf8", "replace").strip()


def tool(name):
    binary = shutil.which(name)
    if not binary or (os.name == "nt" and Path(binary).suffix.lower() != ".exe"):
        return result("BLOCKED", f"Make the native {name} executable available on PATH.")
    if name == "pwsh":
        args = ["-NoLogo", "-NoProfile", "-NonInteractive", "-Command", "$PSVersionTable.PSVersion.ToString()"]
        pattern = r"(\d+\.\d+(?:\.\d+){0,2})"
    else:
        args = ["--version"]
        pattern = r"git version (\d+\.\d+\.\d+)(?:[. -].*)?"
    code, output = command([binary, *args])
    match = re.fullmatch(pattern, output)
    if code or not match:
        return result("ERROR", f"Could not verify {name} version.")
    version = match[1]
    if name == "pwsh" and tuple(map(int, version.split(".")[:2])) < (7, 2):
        return result("BLOCKED", "PowerShell Core 7.2 or newer is required.")
    return result("PASS", version)


def filesystem(kind):
    if kind == "junction" and os.name != "nt":
        return result("BLOCKED", "Junction validation requires native Windows.")
    with tempfile.TemporaryDirectory(prefix="bh-ready-") as scratch:
        root = Path(scratch)
        target, link = root / "target", root / "link"
        if kind == "junction":
            if not os.environ.get("SystemRoot") or not hasattr(link, "is_junction"):
                return result("BLOCKED", "Junction validation requires Windows and Python 3.12+.")
            target.mkdir()
            cmd = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
            # Only fixed literal names enter cmd. Never interpolate the temporary path.
            code, _ = command([str(cmd), "/d", "/c", "mklink", "/J", "link", "target"], cwd=root)
            if code:
                return result("BLOCKED", "Junction creation unavailable in the temporary directory.")
            verified = link.is_junction() and link.samefile(target)
            link.rmdir()
        else:
            target.touch()
            if kind == "hardlink":
                link.hardlink_to(target)
                verified = link.samefile(target) and target.stat().st_nlink == 2
            else:
                link.symlink_to(target)
                verified = link.is_symlink() and link.samefile(target)
            link.unlink()
    if not verified:
        return result("ERROR", "Link identity check failed.")
    return result("PASS", "Created, verified and removed a temporary link.")


def package(name):
    # Local runners disable the user site. Inspect the same interpreter without user packages.
    script = ("from importlib.metadata import version\n"
              f"print(version({name!r}))\n" +
              ("import playwright.sync_api" if name == "playwright" else "import PIL.Image"))
    code, actual = command([sys.executable, "-I", "-B", "-c", script])
    if code or actual != PINS[name]:
        return result("BLOCKED", f"Provide importable {name}=={PINS[name]} in the selected interpreter.")
    return result("PASS", actual)


def chromium(browser, playwright_ready):
    if browser is None:
        if not playwright_ready:
            return result("BLOCKED", "Provide Playwright for discovery or specify --browser FULL_PATH.")
        # Start only the local driver to resolve its expected executable. No browser launch.
        script = ("from playwright.sync_api import sync_playwright\n"
                  "with sync_playwright() as driver:\n    driver.request.new_context().dispose()\n    print(driver.chromium.executable_path)")
        code, browser = command([sys.executable, "-I", "-B", "-X", "utf8", "-c", script])
        if code:
            return result("BLOCKED", "Playwright discovery failed. Specify --browser FULL_PATH.")
    path = Path(browser)
    if (not path.is_absolute() or any(c in str(path) for c in "{}")
            or (os.name == "nt" and (path.drive.startswith("\\\\") or path.suffix.lower() != ".exe"))
            or not path.is_file() or not os.access(path, os.X_OK)):
        return result("BLOCKED", "Provide the absolute path to a trusted local Chromium executable.")
    return result("PASS", "Executable present. Browser behavior requires the pilot.")


def assess(browser=None):
    checks = {
        "windows": (result("PASS", "Native Windows") if os.name == "nt" else
                    result("BLOCKED", "Use native Windows Python for Windows sign-off.")),
        "python": (result("PASS", sys.version.split()[0]) if sys.version_info >= (3, 12) and __debug__ else
                   result("BLOCKED", "Use Python 3.12+ with assertions enabled.")),
        "git": probe(tool, "git"),
        "pwsh": probe(tool, "pwsh"),
    }
    for kind in ("hardlink", "symlink", "junction"):
        checks[kind] = probe(filesystem, kind)
    for name in PINS:
        checks[name.lower()] = probe(package, name)
    checks["chromium"] = probe(chromium, browser, checks["playwright"]["status"] == "PASS")
    return {"ready": all(row["status"] == "PASS" for row in checks.values()), "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--browser", type=Path, help="Trusted local Chromium executable, absolute path")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable summary")
    args = parser.parse_args(argv)
    report = assess(args.browser)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for name, row in report["checks"].items():
            print(f"{name:12} {row['status']:8} {row['detail']}")
        print("Readiness only. Run Windows validation to obtain test evidence.")
    return 0 if report["ready"] else 2


if __name__ == "__main__":
    sys.exit(main())
