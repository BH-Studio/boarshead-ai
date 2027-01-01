"""Installed checks in disposable local Git checkouts. No model, network or game development."""
import shutil
import unittest

import test_harness as lab
from test_coordination import demo


class Health(unittest.TestCase):
    def setUp(self):
        self.game = lab.Harness()
        self.addCleanup(self.game.doCleanups)
        self.game.setUp()
        self.root = self.game.root
        shutil.copytree(lab.DIST / "project-template", self.root, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.project = self.root / ".bh/project.json"
        self.catalog = self.root / ".bh/modules.json"
        self.receipt = self.root / ".bh/install/managed.json"
        self.mirror = self.root / "Registry/BH-Framework-Registry.json"
        self.data = lab.read(demo.HERE / "registry.json")
        self.config = dict(lab.read(self.project), project="Pilot", targets=["native", "web"])
        lab.write(self.project, self.config)
        lab.write(self.mirror, self.data)
        self.game.git("remote", "add", "origin", "git@github.com:Example/Pilot.git")
        self.game.commit()

    def preflight(self, *args, bad=False):
        return self.game.bh("preflight", *args, bad=bad)

    def test_no_private_files_needed_for_release_comparison(self):
        output = self.preflight("--release", lab.DIST / "release.json")
        self.assertIn("Example/Pilot", output)
        self.assertIn("no build or tooling verification", output)
        self.assertIn("runners []", output)
        self.assertFalse(self.receipt.exists())
        self.assertEqual(self.game.git("status", "--porcelain"), "")

    def test_registered_spelling_and_placeholder(self):
        for value in ("Orbit", "pilot", "Unconfigured"):
            lab.write(self.project, dict(self.config, project=value))
            self.assertIn("project", self.preflight(bad=True))

    def test_registry_identity_and_role_cannot_be_inverted(self):
        self.game.git("remote", "set-url", "origin", "ssh://git@github.com:22/BH-Studio/BHF-GamePlay.git")
        for project, role in (("Orbit", "framework"), ("BHF-GamePlay", "game")):
            entry = dict(id=project, role=role, repository="BH-Studio/BHF-GamePlay")
            lab.write(self.mirror, dict(version="1.0.0", repositories=[entry], modules=[], pins=[]))
            lab.write(self.project, dict(self.config, project=project))
            self.assertIn("role mismatch", self.preflight(bad=True))

    def test_missing_and_invalid_platforms(self):
        for value in ([], ["native", "native"], ["Web"], ["wasm"], ["native", "server"]):
            lab.write(self.project, dict(self.config, targets=value))
            self.assertIn("STOP", self.preflight(bad=True))

    def test_remote_owner_and_mirror_must_match(self):
        master = self.game.tmp / "master.json"
        lab.write(master, self.data)
        self.preflight("--registry", master)
        lab.write(master, dict(self.data, pins=[]))
        self.assertIn("registry drift", self.preflight("--registry", master, bad=True))
        self.game.git("remote", "set-url", "origin", "https://github.com/Fork/Pilot.git")
        self.assertIn("different or missing remote", self.preflight(bad=True))

    def test_push_destination_and_credentials(self):
        self.game.git("remote", "set-url", "--push", "origin", "https://github.com/Other/Pilot.git")
        self.assertIn("conflict", self.preflight(bad=True))
        self.game.git("remote", "set-url", "--push", "origin", "https://fixture-value@github.com/Example/Pilot")
        self.assertNotIn("fixture-value", self.preflight(bad=True))

    def test_managed_receipt_and_payload_drift(self):
        release = lab.read(lab.DIST / "release.json")
        receipt = dict(version=release["version"], repository="Example/Pilot", project="Pilot",
                       files=release["payload"])
        for change in (dict(version="0.0.0"), dict(project="Orbit"), dict(repository="Fork/Pilot"), dict(files={})):
            lab.write(self.receipt, dict(receipt, **change))
            self.assertIn("STOP", self.preflight(bad=True))
        lab.write(self.receipt, receipt)
        self.preflight()
        (self.root / "AGENTS.md").write_text("custom edit", encoding="utf8")
        self.assertIn("file drift", self.preflight(bad=True))

    def test_release_version_and_missing_file(self):
        release = lab.read(lab.DIST / "release.json")
        path = self.game.tmp / "release.json"
        lab.write(path, dict(release, version="0.0.0"))
        self.assertIn("version drift", self.preflight("--release", path, bad=True))
        lab.write(path, release)
        (self.root / "AGENTS.md").unlink()
        self.assertIn("missing harness file", self.preflight("--release", path, bad=True))

    def test_owner_api_catalog_and_subset(self):
        self.game.git("remote", "set-url", "origin", "ssh://git@github.com/Example/BHF-Orbit")
        lab.write(self.project, dict(self.config, project="BHF-Orbit"))
        self.assertIn("owner catalog", self.preflight(bad=True))
        module = dict(id="Orbit", version="1.0.0", layer="module", roots=["Orbit"], capabilities=["OrbitSampling"],
                      public_contract=demo.API, consumers=[], depends=[], verified_targets=[])
        lab.write(self.catalog, dict(version="1.0.0", modules=[module]))
        self.assertIn("API missing", self.preflight(bad=True))
        demo.write(self.root / demo.API, "Synthetic API")
        self.preflight()
        for invalid in (dict(version="2.0.0"), dict(verified_targets=["web"]), dict(roots=["Other"])):
            lab.write(self.catalog, dict(version="1.0.0", modules=[dict(module, **invalid)]))
            self.assertIn("STOP", self.preflight(bad=True))

    def test_dependency_compatibility(self):
        original = self.data["modules"][0]
        other = dict(original, id="Clock", path="Clock", capabilities=["tick"], api="Clock/api.md",
                     depends=["Orbit"], targets=["native", "web"])
        lab.write(self.mirror, dict(self.data, modules=[original, other]))
        self.assertIn("incompatible registry dependency", self.preflight(bad=True))

    def test_historical_pin_notice_preserves_revision(self):
        self.data["pins"][0]["commit"] = "b" * 40
        lab.write(self.mirror, self.data)
        before = self.mirror.read_bytes()
        self.assertIn("Historical dependency pin", self.preflight())
        self.assertEqual(before, self.mirror.read_bytes())

    def test_fmr_targets_must_fit_provider(self):
        # Both Git remotes are local metadata. Neither the request nor the exchange contacts a provider.
        provider = self.game.tmp / "Provider"
        shutil.copytree(self.root, provider, ignore=shutil.ignore_patterns(".git"))
        demo.run(provider, "git", "init", "-q", "-b", "lab")
        demo.run(provider, "git", "remote", "add", "origin", "https://github.com/Example/BHF-Orbit.git")
        lab.write(provider / ".bh/project.json", dict(self.config, project="BHF-Orbit", targets=["native"]))
        draft = self.game.tmp / "request.json"
        lab.write(draft, dict(lab.read(demo.HERE / "request.json"), targets=["native", "web"]))
        request = demo.fmr(self.root, "request", self.mirror, draft)
        with self.assertRaisesRegex(ValueError, "provider project targets"):
            demo.transfer(self.root, provider, self.mirror, request)
        self.assertFalse((provider / request["packet"]).exists())
        lab.write(provider / ".bh/project.json", dict(self.config, project="BHF-Orbit"))
        self.assertEqual(demo.transfer(self.root, provider, self.mirror, request)["status"], "requested")
