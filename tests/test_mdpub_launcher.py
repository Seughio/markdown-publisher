from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skill" / "markdown-publisher"
LAUNCHER = SKILL / "scripts" / "mdpub_cli.py"
SETUP = SKILL / "scripts" / "setup_project_engine.py"

spec = importlib.util.spec_from_file_location("setup_project_engine", SETUP)
setup_module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(setup_module)

launcher_spec = importlib.util.spec_from_file_location("mdpub_cli", LAUNCHER)
launcher_module = importlib.util.module_from_spec(launcher_spec)
assert launcher_spec.loader is not None
launcher_spec.loader.exec_module(launcher_module)


def make_test_wheel(path: Path) -> Path:
    metadata = """Metadata-Version: 2.1
Name: mdpub-protection-test
Version: 0.0.1

"""
    wheel = """Wheel-Version: 1.0
Generator: unittest
Root-Is-Purelib: true
Tag: py3-none-any
"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("mdpub_protection_test-0.0.1.dist-info/METADATA", metadata)
        archive.writestr("mdpub_protection_test-0.0.1.dist-info/WHEEL", wheel)
        archive.writestr("mdpub_protection_test-0.0.1.dist-info/RECORD", "")
    return path


class MdpubLauncherTests(unittest.TestCase):
    def test_missing_engine_has_stable_json_error_without_directory_search(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-not-installed-") as temporary:
            root = Path(temporary)
            source = root / "input.md"
            source.write_text("# Title\n\nA brief note.\n", encoding="utf-8")
            environment = {
                "PATH": os.environ.get("WINDIR", "C:/Windows") + "/System32",
            }
            if os.name == "nt" and "SystemRoot" in os.environ:
                environment["SystemRoot"] = os.environ["SystemRoot"]
            result = subprocess.run(
                [sys.executable, "-S", str(LAUNCHER), "inspect", str(source), "--format", "json"],
                cwd=root, env=environment, capture_output=True, text=True, encoding="utf-8", check=False,
            )
            self.assertEqual(result.returncode, 127)
            self.assertEqual(result.stderr, "")
            self.assertEqual(__import__("json").loads(result.stdout)["code"], "MDPUB_NOT_FOUND")

    def test_setup_refuses_to_overwrite_project_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-existing-env-") as temporary:
            root = Path(temporary)
            wheel = make_test_wheel(root / "valid-protection-test-0.0.1-py3-none-any.whl")
            environment = root / ".mdpub"
            environment.mkdir()
            marker = environment / "keep.txt"
            marker.write_text("existing", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SETUP), str(wheel), "--project-root", str(root)],
                capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
            )
            self.assertEqual(result.returncode, 3)
            self.assertTrue(marker.is_file())

    def test_absolute_pdf_path_finds_project_engine_outside_project_cwd(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-project-pdf-absolute-") as temporary:
            project = Path(temporary) / "project"
            scripts = project / ".mdpub" / "Scripts"
            scripts.mkdir(parents=True)
            engine = scripts / "mdpub.exe"
            engine.touch()
            pdf = project / "output.pdf"
            pdf.write_bytes(b"%PDF-1.7")
            with mock.patch.object(launcher_module.shutil, "which", return_value=None):
                command = launcher_module.command_for(["check", str(pdf.resolve()), "--format", "json"])
            self.assertTrue(Path(command[0]).samefile(engine))
            self.assertEqual(command[1], "check")
            self.assertTrue(Path(command[2]).samefile(pdf))
            self.assertEqual(command[3:], ["--format", "json"])

    def test_failed_install_removes_partial_project_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mdpub-install-rollback-") as temporary:
            root = Path(temporary)
            environment = root / ".mdpub"
            wheel = make_test_wheel(root / "valid-rollback-test-0.0.1-py3-none-any.whl")

            def create_partial(path: Path) -> None:
                (path / "Scripts").mkdir(parents=True)
                (path / "partial.txt").write_text("partial environment", encoding="utf-8")

            failed = subprocess.CompletedProcess([], 1, "", "simulated pip failure")
            with mock.patch.object(setup_module.venv, "EnvBuilder") as builder, \
                    mock.patch.object(setup_module.subprocess, "run", return_value=failed):
                builder.return_value.create.side_effect = create_partial
                with self.assertRaisesRegex(RuntimeError, "simulated pip failure"):
                    setup_module.setup(wheel, root)

            self.assertFalse(environment.exists())


if __name__ == "__main__":
    unittest.main()
