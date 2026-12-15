from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path


RELEASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RELEASE / "install"))


def load_tool(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ReleaseInstallTests(unittest.TestCase):
    def test_skill_install_conflict_protection_upgrade_and_uninstall(self) -> None:
        verifier = load_tool("release_verify", RELEASE / "install" / "verify_release.py")
        self.assertEqual(verifier.verify(), [])
        manager = load_tool("release_manage_skill", RELEASE / "install" / "manage_skill.py")
        with tempfile.TemporaryDirectory(prefix="mdpub-release-skill-") as temporary:
            project = Path(temporary)
            installed = manager.install("install", "codex", "project", project)
            target = Path(installed["path"])
            self.assertTrue((target / "SKILL.md").is_file())

            with self.assertRaises(FileExistsError):
                manager.install("install", "codex", "project", project)
            self.assertTrue((target / "SKILL.md").is_file())

            marker_path = target / manager.MARKER
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["version"] = "0.0.9"
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            upgraded = manager.install("upgrade", "codex", "project", project)
            self.assertEqual(upgraded["status"], "upgraded")
            self.assertTrue(Path(upgraded["backup"]).is_dir())
            self.assertEqual(json.loads((target / manager.MARKER).read_text())["version"], "0.1.0")

            removed = manager.install("uninstall", "codex", "project", project)
            self.assertFalse(target.exists())
            self.assertTrue(Path(removed["backup"]).is_dir())

            simulated_home = project / "isolated-user-home"
            simulated_home.mkdir()
            with mock.patch.object(manager.Path, "home", return_value=simulated_home):
                user_install = manager.install("install", "claude", "user", project)
            self.assertTrue(Path(user_install["path"]).is_relative_to(simulated_home))
            self.assertTrue((Path(user_install["path"]) / "SKILL.md").is_file())

    def test_engine_offline_install_upgrade_uninstall_and_no_overwrite(self) -> None:
        manager = load_tool("release_manage_engine", RELEASE / "install" / "manage_engine.py")
        with tempfile.TemporaryDirectory(prefix="mdpub-release-engine-") as temporary:
            project = Path(temporary)
            install_result = manager.manage("install", project)
            environment = project / ".mdpub"
            executable = manager.mdpub_in(environment)
            profiles = subprocess.run([str(executable), "profiles", "--format", "json"],
                                      capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(profiles.returncode, 0, profiles.stderr + profiles.stdout)
            listing = json.loads(profiles.stdout)
            self.assertEqual(len(listing["profiles"]), 6)
            self.assertEqual(sum(len(item["layouts"]) for item in listing["profiles"]), 10)
            doctor = manager.manage("doctor", project)
            self.assertEqual(doctor["status"], "passed")

            source = RELEASE / "samples" / "source" / "academic-textbook.md"
            source_hash = __import__("hashlib").sha256(source.read_bytes()).hexdigest()
            output = project / "detached-install.pdf"
            conversion = subprocess.run([str(executable), "convert", str(source), "-o", str(output), "--format", "json"],
                                        capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(conversion.returncode, 0, conversion.stderr + conversion.stdout)
            self.assertTrue(output.is_file())
            self.assertEqual(__import__("hashlib").sha256(source.read_bytes()).hexdigest(), source_hash)
            quality = subprocess.run([str(executable), "check", str(output), "--format", "json"],
                                     capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(quality.returncode, 0, quality.stderr + quality.stdout)

            with self.assertRaises(FileExistsError):
                manager.manage("install", project)
            self.assertTrue(executable.is_file())

            marker_path = environment / manager.MARKER
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["version"] = "0.0.9"
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            upgrade_result = manager.manage("upgrade", project)
            self.assertTrue(Path(upgrade_result["backup"]).is_dir())
            self.assertEqual(json.loads(marker_path.read_text()) ["version"], "0.1.0")
            self.assertTrue(manager.mdpub_in(environment).is_file())

            removal = manager.manage("uninstall", project)
            self.assertFalse(environment.exists())
            self.assertTrue(Path(removal["backup"]).is_dir())

    def test_engine_failure_rolls_back_partial_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-release-rollback-") as temporary:
            release_copy = Path(temporary) / "release"
            shutil.copytree(RELEASE, release_copy, ignore=shutil.ignore_patterns("__pycache__"))
            wheel = release_copy / "engine" / "markdown_publishing_engine-0.1.0-py3-none-any.whl"
            wheel.write_bytes(b"invalid wheel")
            manifest_path = release_copy / "SHA256SUMS.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            entry = next(item for item in manifest["files"] if item["path"].endswith(wheel.name))
            altered_hash = __import__("hashlib").sha256(wheel.read_bytes()).hexdigest()
            entry["sha256"] = altered_hash
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            release_metadata_path = release_copy / "release.json"
            release_metadata = json.loads(release_metadata_path.read_text(encoding="utf-8"))
            release_metadata["engine_wheel_sha256"] = altered_hash
            release_metadata_path.write_text(json.dumps(release_metadata), encoding="utf-8")
            next(item for item in manifest["files"] if item["path"] == "release.json")["sha256"] = (
                __import__("hashlib").sha256(release_metadata_path.read_bytes()).hexdigest()
            )
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            manager = load_tool("release_manage_engine_bad_wheel", release_copy / "install" / "manage_engine.py")
            project = Path(temporary) / "project"
            project.mkdir()
            with self.assertRaises((RuntimeError, ValueError)):
                manager.manage("install", project)
            self.assertFalse((project / ".mdpub").exists())

    def test_engine_failed_upgrade_restores_the_previous_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-release-upgrade-rollback-") as temporary:
            release_copy = Path(temporary) / "release"
            shutil.copytree(RELEASE, release_copy, ignore=shutil.ignore_patterns("__pycache__"))
            manager = load_tool("release_manage_engine_upgrade_rollback", release_copy / "install" / "manage_engine.py")
            project = Path(temporary) / "project"
            project.mkdir()
            manager.manage("install", project)
            environment = project / ".mdpub"
            marker_path = environment / manager.MARKER
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["version"] = "0.0.9"
            marker_path.write_text(json.dumps(marker), encoding="utf-8")

            wheel = release_copy / "engine" / "markdown_publishing_engine-0.1.0-py3-none-any.whl"
            wheel.write_bytes(b"invalid wheel for upgrade rollback")
            metadata_path = release_copy / "release.json"
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            altered_hash = __import__("hashlib").sha256(wheel.read_bytes()).hexdigest()
            metadata["engine_wheel_sha256"] = altered_hash
            metadata_path.write_text(json.dumps(metadata), encoding="utf-8")

            manifest_path = release_copy / "SHA256SUMS.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            entries = {item["path"]: item for item in manifest["files"]}
            entries["engine/markdown_publishing_engine-0.1.0-py3-none-any.whl"]["sha256"] = altered_hash
            entries["release.json"]["sha256"] = __import__("hashlib").sha256(metadata_path.read_bytes()).hexdigest()
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            with self.assertRaises(RuntimeError):
                manager.manage("upgrade", project)
            self.assertTrue(manager.mdpub_in(environment).is_file())
            self.assertEqual(json.loads(marker_path.read_text(encoding="utf-8"))["version"], "0.0.9")
            profiles = subprocess.run([str(manager.mdpub_in(environment)), "profiles", "--format", "json"],
                                      capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(profiles.returncode, 0, profiles.stderr + profiles.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
