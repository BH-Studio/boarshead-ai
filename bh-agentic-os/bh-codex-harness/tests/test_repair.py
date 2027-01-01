"""Exercise the public installer in disposable checkouts. No network, models, secrets or game writes."""
import json
import os
import shutil
import sys
import unittest
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST))
import install
sys.path.pop(0)


class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.g = lab.Harness()
        self.addCleanup(self.g.doCleanups)
        self.g.setUp()
        self.root = self.g.root
        self.project = self.root / ".bh/project.json"
        self.modules = self.root / ".bh/modules.json"
        self.state = self.root / ".bh/install/managed.json"
        self.journal = self.root / ".bh/install/last.json"
        self.args = ["--target", self.root, "--manual"]
        self.command = [*lab.PY, lab.DIST / "install.py"]
        self.owner = "BHF-GamePlay"
        self.registry = self.root / "Registry/BH-Framework-Registry.json"

    def setup_owner(self):
        self.remote("git@github.com:BH-Studio/BHF-GamePlay.git")
        lab.write(self.registry, dict(version="1.1.0", repositories=[
            dict(id=self.owner, role="framework", repository="BH-Studio/" + self.owner)],
            modules=[], planned=[], pins=[]))

    def remote(self, url):
        self.g.git("remote", "add", "origin", url)

    def run_tool(self, *options, bad=False):
        return self.g.call(*self.command, *options, *self.args, bad=bad)

    def preview(self, *options):
        return json.loads(self.run_tool("preview", *options))

    def apply(self, *options):
        p = self.preview(*options)
        self.run_tool("apply", *options, "--confirm", p["token"])
        return p

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.root).parts}

    def wrong_seed(self):
        self.setup_owner()
        self.apply()
        lab.write(self.project, dict(lab.read(self.project), project="Orbit", targets=["native"]))
        lab.write(self.state, dict(lab.read(self.state), project="Orbit"))
        return ["--repair", "--project", self.owner, "--platform", "native", "--platform", "web"]

    def test_first_preview_has_no_writes_and_apply_is_idempotent(self):
        self.setup_owner()
        before = self.snapshot()
        p = self.preview()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((p["project"], p["targets"], p["role"]), (self.owner, ["native", "web"], "framework"))
        self.assertFalse(p["synthetic"])
        self.apply()
        after = self.snapshot()
        self.assertEqual(self.apply()["changes"], [])
        self.assertEqual(self.snapshot(), after)

    def test_https_ssh_and_port_inference(self):
        self.remote("https://github.com/BH-Studio/ER-LoM.git")
        for url in ("https://github.com/BH-Studio/ER-LoM/", "ssh://git@github.com/BH-Studio/ER-LoM.git",
                    "git@github.com:BH-Studio/ER-LoM.git", "ssh://git@ssh.github.com:443/BH-Studio/ER-LoM"):
            self.g.git("remote", "set-url", "origin", url)
            p = self.preview()
            self.assertEqual((p["project"], p["targets"]), ("ER-LoM", ["native", "web"]))

    def test_explicit_id_must_match_registry_including_case(self):
        self.setup_owner()
        for bad in ("Orbit", "BHF-Gameplay", "Elsewhere"):
            self.assertIn("mismatch", self.run_tool("preview", "--project", bad, "--custom-id", bad=True))
        self.assertFalse(self.project.exists())
        self.assertIn("single --project", self.run_tool("preview", "--project", "Orbit", "--project",
                                                       self.owner, bad=True))

    def test_local_explicit_and_ambiguous_remote_selection(self):
        self.assertIn("infer", self.run_tool("preview", bad=True))
        self.assertEqual(self.preview("--project", "Offline")["targets"], ["native"])
        self.remote("https://github.com/Studio/Game")
        self.g.git("remote", "add", "upstream", "git@github.com:Other/Source.git")
        self.assertIn("ambiguous", self.run_tool("preview", bad=True))
        self.apply("--remote", "upstream")
        self.assertEqual(lab.read(self.project)["remote"], "upstream")
        self.assertEqual(self.preview()["project"], "Source")

    def test_placeholder_context_and_legitimate_orbit(self):
        self.remote("https://github.com/Studio/Game.git")
        for name in ("Orbit", "Example", "Unconfigured", "Placeholder"):
            self.assertIn("STOP", self.run_tool("preview", "--project", name, "--custom-id", bad=True))
        self.g.git("remote", "set-url", "origin", "git@github.com:Studio/Orbit.git")
        self.apply("--project", "Orbit")
        self.assertEqual(self.preview()["project"], "Orbit")

    def test_unregistered_custom_identity_preserved(self):
        self.remote("https://github.com/Other/long-game-name.git")
        args = ["--project", "Game-2"]
        self.assertIn("--custom-id", self.run_tool("preview", *args, bad=True))
        self.apply(*args, "--custom-id", "--platform", "web")
        self.assertEqual(self.preview()["project"], "Game-2")
        self.assertEqual(self.preview()["targets"], ["web"])
        self.g.git("remote", "set-url", "origin", "https://github.com/Fork/long-game-name.git")
        self.assertIn("repository changed", self.run_tool("preview", "--repair", bad=True))

    def test_stale_preview_on_remote_and_registry_change(self):
        self.setup_owner()
        token = self.preview()["token"]
        r = lab.read(self.registry)
        r["repositories"].append(dict(id="Other", role="game", repository="Other/Game"))
        lab.write(self.registry, r)
        self.assertIn("stale", self.run_tool("apply", "--confirm", token, bad=True))
        self.assertFalse(self.project.exists())
        self.g.git("remote", "set-url", "origin", "https://github.com/Fork/BHF-GamePlay.git")
        self.assertIn("STOP", self.run_tool("preview", bad=True))

    def test_only_explicit_repair_can_change_targets(self):
        self.remote("https://github.com/Other/Game")
        self.apply("--platform", "native")
        self.assertIn("--repair", self.run_tool("preview", "--platform", "web", bad=True))
        both = ["--repair", "--platform", "native", "--platform", "web"]
        self.apply(*both)
        self.assertEqual(lab.read(self.project)["targets"], ["native", "web"])
        self.assertEqual(self.apply(*both)["changes"], [])
        self.assertEqual(self.apply("--repair", "--platform", "native")["removed_targets"], ["web"])
        self.assertEqual(lab.read(self.project)["targets"], ["native"])

    def test_invalid_duplicate_and_missing_targets(self):
        self.remote("https://github.com/Other/Game")
        for args in (["--platform", "wasm"], ["--platform", "native", "--platform", "native"]):
            self.assertIn("platform", self.run_tool("preview", *args, bad=True))
        self.apply()
        cfg = lab.read(self.project)
        del cfg["targets"]
        lab.write(self.project, cfg)
        self.assertIn("missing target", self.run_tool("preview", bad=True))
        self.apply("--repair", "--platform", "native")
        self.assertEqual(lab.read(self.project), dict(cfg, targets=["native"]))

    def test_existing_verified_module_protects_target(self):
        self.remote("https://github.com/Other/Game")
        self.apply("--platform", "web", "--platform", "native")
        m = lab.read(lab.LAB / "package.json")["placements"][0]["module"]
        lab.write(self.modules, dict(version="1.0.0", modules=[dict(m, verified_targets=["web"])]))
        self.assertIn("verification outside", self.run_tool("preview", "--repair", "--platform", "native", bad=True))

    def test_repair_and_rollback_restore_exact_state(self):
        args = self.wrong_seed()
        lab.write(self.root / ".bh/local.json", dict(bindings=[]))
        (self.root / "untouched.dat").write_bytes(b"\x00\xff")
        lab.write(self.project, dict(lab.read(self.project), review="independent", protected=["Keep"]))
        original = self.snapshot()
        self.assertIn("mismatch", self.run_tool("preview", bad=True))
        self.assertEqual(self.snapshot(), original)
        p = self.apply(*args)
        self.assertEqual(p["changes"], [".bh/project.json"])
        self.assertEqual(lab.read(self.project)["protected"], ["Keep"])
        self.assertEqual(lab.read(self.project)["review"], "independent")
        self.assertEqual(lab.read(self.state)["project"], self.owner)
        after = self.snapshot()
        self.assertEqual(self.apply(*args)["changes"], [])
        self.assertEqual(after, self.snapshot())
        self.run_tool("rollback", "--confirm", p["token"])
        restored = self.snapshot()
        self.assertEqual({k: restored[k] for k in original}, original)

    def test_private_receipt_reconciliation_after_git_update(self):
        self.setup_owner()
        self.apply()
        lab.write(self.state, dict(lab.read(self.state), project="Orbit", version="1.6.1.3"))
        original = self.state.read_bytes()
        self.assertIn("receipt", self.run_tool("preview", bad=True))
        p = self.apply("--repair")
        self.assertEqual(p["changes"], [])
        self.assertEqual(lab.read(self.state)["project"], self.owner)
        self.run_tool("rollback", "--confirm", p["token"])
        self.assertEqual(self.state.read_bytes(), original)

    def test_active_lock_and_open_request_cannot_be_waived(self):
        args = self.wrong_seed()
        for path in ("active.json", "lock", "coordination/FMR-CHECK.json"):
            p = self.root / ".bh/runtime" / path
            data = dict(response=None, outcome=None)
            lab.write(p, dict(data=data, sha256=install.common.digest(data)))
            self.assertIn("STOP", self.run_tool("preview", *args, "--ack-history", "anything", bad=True))
            p.unlink()
        self.assertEqual(lab.read(self.project)["project"], "Orbit")

    def test_archive_and_pin_review_is_digest_bound(self):
        args = self.wrong_seed()
        archive = self.root / ".bh/runtime/archive/past.json"
        pin = self.root / "Dependencies/Pin.json"
        lab.write(archive, dict(project="Orbit"))
        lab.write(pin, dict(commit="f" * 40))
        p = self.preview(*args)
        self.assertEqual(p["history_count"], 2)
        self.assertIn("--ack-history", self.run_tool("apply", *args, "--confirm", p["token"], bad=True))
        lab.write(pin, dict(commit="a" * 40))
        self.assertIn("stale", self.run_tool("apply", *args, "--confirm", p["token"],
                                            "--ack-history", p["history_digest"], bad=True))
        self.apply(*args, "--ack-history", self.preview(*args)["history_digest"])
        self.assertEqual(lab.read(archive), dict(project="Orbit"))
        self.assertEqual(lab.read(pin), dict(commit="a" * 40))

    def test_edited_overlay_or_backup_stops_before_write(self):
        args = self.wrong_seed()
        overlay = self.root / "Tools/BH/common.py"
        prior = overlay.read_bytes()
        overlay.write_bytes(b"local edits")
        self.assertIn("collision", self.run_tool("preview", *args, bad=True))
        overlay.write_bytes(prior)
        p = self.apply(*args)
        saved = lab.read(self.journal)["changes"][".bh/project.json"][0]
        (self.state.parent / "backup" / saved).write_bytes(b"damaged")
        self.assertIn("damaged", self.run_tool("rollback", "--confirm", p["token"], bad=True))
        self.assertEqual(lab.read(self.project)["project"], self.owner)

    def test_partial_write_requires_offline_rollback(self):
        self.setup_owner()
        p = self.preview()
        argv = ["install.py", "apply", "--target", str(self.root), "--manual", "--confirm", p["token"]]
        original = install.store

        def interrupt(path, raw):
            if path == self.project:
                raise OSError("simulated failure")
            original(path, raw)

        with patch.object(install, "store", side_effect=interrupt), patch.object(sys, "argv", argv):
            with patch("builtins.print"), self.assertRaisesRegex(OSError, "simulated failure"):
                install.main()
        self.assertIn("interrupted", self.run_tool("preview", bad=True))
        self.run_tool("rollback", "--confirm", p["token"])
        self.assertFalse(self.project.exists())
        self.assertFalse(self.state.exists())
        self.apply()

    def test_clone_adoption_requires_known_tracked_payload(self):
        self.setup_owner()
        shutil.copytree(lab.DIST / "project-template", self.root, dirs_exist_ok=True)
        lab.write(self.project, dict(lab.read(self.project), project=self.owner, targets=["native", "web"]))
        self.assertIn("incomplete", self.run_tool("preview", "--repair", bad=True))
        self.g.commit()
        self.assertIn("--repair", self.run_tool("preview", bad=True))
        self.assertEqual(self.apply("--repair")["changes"], [])
        self.assertEqual(lab.read(self.state)["project"], self.owner)

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell 7 unavailable")
    def test_powershell_preview_apply_repair_and_rollback(self):
        self.setup_owner()
        self.command = ["pwsh", "-NoProfile", "-NonInteractive", "-File", lab.DIST / "Install-BH.ps1"]
        with patch.dict(os.environ, BH_PYTHON=sys.executable):
            self.apply("--platform", "native")
            change = self.apply("--repair", "--platform", "native", "--platform", "web")
            self.run_tool("rollback", "--confirm", change["token"])
            self.assertEqual(self.preview()["targets"], ["native"])
