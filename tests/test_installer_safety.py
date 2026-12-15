import json
import os
import stat
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "install"))
import manage_engine
import manage_skill
from paths import install_lock, plain_path
from verify_release import verified_files


class InstallerSafetyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="mdpub-safety-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = self.root / "project"
        self.outside = self.root / "outside"
        self.project.mkdir()
        self.outside.mkdir()

    def test_manifest_rejects_ancestor_components(self):
        (self.project / "SHA256SUMS.json").write_text(
            json.dumps({"files": [{"path": "../outside/file", "sha256": ""}]}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "Invalid relative path"):
            verified_files(self.project, set())

    def test_lock_serializes_independent_callers_and_recovers_after_error(self):
        attempts = []
        def try_second_lock():
            try:
                with install_lock(self.project, ".mdpub-engine.lock"):
                    attempts.append("acquired")
            except ValueError:
                attempts.append("refused")

        with self.assertRaisesRegex(RuntimeError, "rollback"):
            with install_lock(self.project, ".mdpub-engine.lock"):
                thread = threading.Thread(target=try_second_lock)
                thread.start()
                thread.join(timeout=5)
                self.assertEqual(attempts, ["refused"])
                raise RuntimeError("rollback")
        try_second_lock()
        self.assertEqual(attempts, ["refused", "acquired"])

    def assert_installers_refuse_links(self, make_link):
        make_link(self.project / ".mdpub", self.outside)
        make_link(self.project / ".agents", self.outside)
        with patch.object(manage_engine, "verify_release_bundle", return_value=("0.1.0", [])):
            for action in ("install", "upgrade", "uninstall", "doctor"):
                with self.subTest(engine=action), self.assertRaisesRegex(ValueError, "reparse point"):
                    manage_engine.manage(action, self.project)
        with patch.object(manage_skill, "verify_release_bundle", return_value=[]):
            for action in ("install", "upgrade", "uninstall"):
                with self.subTest(skill=action), self.assertRaisesRegex(ValueError, "reparse point"):
                    manage_skill.install(action, "codex", "project", self.project)
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_symbolic_links(self):
        def link(path, target):
            try:
                path.symlink_to(target, target_is_directory=True)
            except OSError as exc:
                if getattr(exc, "winerror", None) == 1314:
                    self.skipTest("Windows directory symlink privilege is unavailable")
                raise
        self.assert_installers_refuse_links(link)

    def test_symlink_mode_is_refused_without_os_privilege(self):
        path = self.project / "linked"
        with patch.object(Path, "lstat", return_value=os.stat_result(
            (stat.S_IFLNK, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        )):
            with self.assertRaisesRegex(ValueError, "symlink"):
                plain_path(self.project, path.relative_to(self.project))

    @unittest.skipUnless(os.name == "nt", "Windows Junctions")
    def test_junctions_and_backup_directory(self):
        from _winapi import CreateJunction

        self.assert_installers_refuse_links(lambda path, dest: CreateJunction(str(dest), str(path)))
        CreateJunction(str(self.outside), str(self.project / ".mdpub-backups"))
        with self.assertRaisesRegex(ValueError, "reparse point"):
            manage_engine.backups(self.project, "uninstall")
        with self.assertRaisesRegex(ValueError, "reparse point"):
            manage_skill.backup_name(self.project, "uninstall")
        self.assertEqual(list(self.outside.iterdir()), [])

    def test_failed_skill_promotion_restores_previous_directory(self):
        target = self.project / ".agents" / "skills" / "markdown-publisher"
        target.mkdir(parents=True)
        (target / manage_skill.MARKER).write_text(json.dumps({
            "product": "markdown-publisher", "version": "0.0.9", "managed_by": "mdpub-release-installer",
        }), encoding="utf-8")
        (target / "keep").touch()
        rename = Path.rename

        def fail_promotion(path, destination):
            if path.name == "markdown-publisher" and path.parent.name.startswith(".mdpub-skill-stage-"):
                raise OSError("simulated promotion failure")
            return rename(path, destination)

        with (patch.object(manage_skill, "verify_release_bundle", return_value=[]),
              patch.object(manage_skill, "release_version", return_value="0.1.0"),
              patch.object(Path, "rename", fail_promotion)):
            with self.assertRaisesRegex(OSError, "simulated promotion"):
                manage_skill.install("upgrade", "codex", "project", self.project)
        self.assertTrue((target / "keep").is_file())
        self.assertEqual(list(target.parent.glob(".mdpub-skill*")), [])
