"""Exercise opt-in client inventory and install decisions without an SDK or network."""
from argparse import Namespace
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workstation"))
import windows_client as setup
sys.path.pop(0)


def write(path, content=b"fixture"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def client(root, minor=4):
    for lib, header, stem in (("SDL3", "SDL_version.h", "SDL"), ("SDL3_ttf", "SDL_ttf.h", "SDL_TTF")):
        write(root / f"include/{lib}/{header}", "".join(f"#define {stem}_{part}_VERSION  {value}\n"
              for part, value in zip(("MAJOR", "MINOR", "MICRO"), (3, minor, 9))).encode())
        write(root / f"bin/{lib}.dll")
        write(root / f"lib/{lib}.lib")
        write(root / f"share/{lib.lower()}/{lib}Config.cmake")
    return root


class WindowsClientSetup(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="test Win client ")
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.args = Namespace(vs=self.home / "vs", cache=self.home / "1.6.1.6/windows-client",
                              root=None, dxc=None, install=False)
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.calls = []
        self.enterContext(patch.object(setup, "command", side_effect=self.mock_install))

    def mock_install(self, args, cwd, **kwargs):
        self.calls.append(args)
        self.assertEqual(args[0], self.args.vs / "VC/vcpkg/vcpkg.exe")
        self.assertIn("--triplet=x64-windows", args)
        self.assertIn("install", args)
        self.assertTrue(cwd.is_relative_to(self.args.cache))
        prefix = Path(next(a[17:] for a in args[2:] if a.startswith("--x-install-root="))) / setup.TRIPLET
        self.assertTrue(prefix.is_relative_to(cwd))
        if "--x-feature=client" in args:
            client(prefix)
        elif "--x-feature=dxc" in args:
            write(prefix / setup.DXC)
        else:
            self.fail("Unrecognized installation request")

    def test_inventory_has_no_side_effects(self):
        with self.assertRaisesRegex(ValueError, "Missing client, dxc"):
            setup.resolve(self.args, [])
        self.assertEqual(self.calls, [])
        self.assertFalse(self.args.cache.exists())

    def test_explicit_paths_stop_without_fallback(self):
        self.args.install = True
        previous = client(self.home / "1.6.1.4/windows-client/client/x64-windows")
        write(previous / setup.DXC)
        for key in ("root", "dxc"):
            setattr(self.args, key, self.home / "absent")
            with self.assertRaises(ValueError):
                setup.resolve(self.args, [])
            setattr(self.args, key, None)
        self.assertFalse(self.calls)

    def test_reuse_newer_sdk_and_existing_sdl(self):
        self.args.install = True
        previous = client(self.home / "1.6.1.4/windows-client/client/x64-windows", 8)
        sdk = self.home / "sdk"
        os.environ["WindowsSdkDir"] = str(sdk)
        dxc = write(sdk / "bin/10.0.99999.0/x64/dxc.exe")
        found = setup.resolve(self.args, [])
        self.assertEqual(found["SDL3Version"], "3.8.9")
        self.assertEqual(found["SDL3_DIR"], str(previous / "share/sdl3"))
        self.assertEqual(found["DXC"], str(dxc))
        self.assertFalse(self.calls)

    def test_preserve_incomplete_or_old_installation(self):
        self.args.install = True
        self.args.root = client(self.home / "bad", 1)
        with self.assertRaisesRegex(ValueError, "3.2"):
            setup.resolve(self.args, [])
        client(self.args.root)
        (self.args.root / "lib/SDL3_ttf.lib").unlink()
        os.environ["SDL3_ROOT"] = str(self.args.root)
        self.args.root = None
        with self.assertRaisesRegex(ValueError, "Repair existing SDL"):
            setup.resolve(self.args, [])
        self.assertFalse(self.calls)

    def test_provision_once_in_private_cache(self):
        self.args.install = True
        write(self.args.vs / "VC/vcpkg/vcpkg.exe")
        changes = []
        installed = setup.resolve(self.args, changes)
        self.assertEqual(installed, setup.resolve(self.args, changes))
        self.assertEqual(len(changes), 2)
        self.assertEqual(len(self.calls), 2)
        self.assertTrue(Path(installed["DXC"]).is_relative_to(self.args.cache))
        self.assertTrue(Path(installed["WindowsClientRoot"]).is_relative_to(self.args.cache))

    def test_provision_only_missing_group(self):
        self.args.install = True
        write(self.args.vs / "VC/vcpkg/vcpkg.exe")
        self.args.dxc = write(self.home / "known/dxc.exe")
        self.assertEqual(setup.resolve(self.args, [])["DXC"], str(self.args.dxc))
        self.assertEqual(len(self.calls), 1)
        self.assertIn("--x-feature=client", self.calls[0])

    def test_missing_manager_and_interrupted_cache(self):
        self.args.install = True
        with self.assertRaisesRegex(ValueError, "vcpkg component"):
            setup.resolve(self.args, [])
        write(self.args.vs / "VC/vcpkg/vcpkg.exe")
        marker = write(self.args.cache / "client/partial")
        with self.assertRaisesRegex(ValueError, "cache preserved"):
            setup.resolve(self.args, [])
        self.assertEqual(marker.read_bytes(), b"fixture")
        self.assertFalse(self.calls)

    def test_require_dxil_and_actual_runtime_marker(self):
        tools = setup.inspect_client(client(self.home / "prefix"))
        tools["DXC"] = str(write(self.home / "dxc.exe"))

        def compile_fake(argv, cwd, **kwargs):
            if "--build" in argv:
                write(cwd / "probe.dxil", shader)
            elif "-S" in argv:
                self.assertIn("-DCMAKE_BUILD_TYPE=Release", argv)
            else:
                return marker

        with patch.object(setup, "command", side_effect=compile_fake):
            shader = b"incomplete"
            with self.assertRaisesRegex(ValueError, "DXIL"):
                setup.smoke(tools, "cmake", "ninja")
            shader = b"DXBC" + bytes(64) + b"DXIL"
            marker = b""
            with self.assertRaisesRegex(ValueError, "Runtime"):
                setup.smoke(tools, "cmake", "ninja")
            marker = b"BH SDL and TTF runtime versions match"
            self.assertEqual(setup.smoke(tools, "cmake", "ninja"), hashlib.sha256(shader).hexdigest())

    def test_dependencies_and_opt_in_boundary(self):
        config = json.loads((setup.SOURCE / "vcpkg.json").read_text())
        self.assertEqual(config["builtin-baseline"], "b16320d6606c9262dfa04b051be7fa16ebefd4ec")
        self.assertEqual({row["name"] for row in config["overrides"]}, {"sdl3", "sdl3-ttf", "directx-dxc"})
        for script in ["Install-BH-HarnessTools.ps1", "workstation/Setup.ps1"]:
            source = (ROOT / script).read_text()
            for key in ["[switch]$WindowsClient", "[string]$WindowsClientRoot", "[string]$DxcPath"]:
                self.assertIn(key, source)
        self.assertNotIn("windows_client.py", str(list((ROOT / "project-template").rglob("*"))))
