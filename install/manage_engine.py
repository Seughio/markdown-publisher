#!/usr/bin/env python3
"""Manage an offline, project-local mdpub engine environment."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from paths import install_lock, plain_path
from verify_release import verified_files


RELEASE_ROOT = Path(__file__).resolve().parents[1]
ENGINE_DIR = RELEASE_ROOT / "engine"
ENGINE_WHEEL = ENGINE_DIR / "markdown_publishing_engine-0.1.0-py3-none-any.whl"
MARKER = ".mdpub-release.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_release_bundle() -> tuple[str, list[Path]]:
    files = verified_files(RELEASE_ROOT, {"LICENSE", "release.json", f"engine/{ENGINE_WHEEL.name}"})
    metadata = json.loads((RELEASE_ROOT / "release.json").read_text(encoding="utf-8"))
    if sha256(ENGINE_WHEEL) != metadata.get("engine_wheel_sha256"):
        raise ValueError("Engine wheel SHA-256 does not match release metadata.")
    wheels = [ENGINE_WHEEL]
    for entry in metadata["python_dependency_wheels"]:
        name = entry["file"]
        if Path(name).name != name or f"engine/{name}" not in files or not name.endswith(".whl"):
            raise ValueError("Invalid dependency wheel in release metadata.")
        wheel = ENGINE_DIR / name
        if sha256(wheel) != entry["sha256"]:
            raise ValueError("Dependency wheel SHA-256 does not match release metadata.")
        wheels.append(wheel)
    return metadata["version"], wheels


def python_in(environment: Path) -> Path:
    return environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def mdpub_in(environment: Path) -> Path:
    return environment / ("Scripts/mdpub.exe" if os.name == "nt" else "bin/mdpub")


def backups(project: Path, action: str) -> Path:
    directory = plain_path(project, Path(".mdpub-backups"))
    directory.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return directory / f"engine-{action}-{stamp}"


def move_with_retry(source: Path, destination: Path) -> None:
    for attempt in range(5):
        try:
            source.rename(destination)
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.2 * (attempt + 1))


def ensure_managed(environment: Path) -> dict:
    marker = plain_path(environment, Path(MARKER))
    if not marker.is_file():
        raise ValueError(f"Refusing to change an unrecognized .mdpub environment: {environment}")
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid engine install marker in {environment}: {exc}") from exc
    if (not isinstance(payload, dict) or payload.get("product") != "markdown-publishing-engine"
            or payload.get("managed_by") != "mdpub-release-installer"):
        raise ValueError(f"Refusing to change an unrecognized .mdpub environment: {environment}")
    return payload


def build_environment(path: Path, version: str, wheels: list[Path]) -> None:
    created = False
    try:
        path.mkdir()
        created = True
        result = subprocess.run([sys.executable, "-I", "-m", "venv", str(path)], capture_output=True,
                                text=True, encoding="utf-8", errors="replace", check=False)
        if result.returncode:
            raise RuntimeError(result.stderr or result.stdout or "venv creation failed")
        env_python = python_in(path)
        pip_env = {key: value for key, value in os.environ.items() if not key.upper().startswith("PIP_")}
        pip_env["PIP_CONFIG_FILE"] = os.devnull
        result = subprocess.run([
            str(env_python), "-I", "-m", "pip", "install", "--no-index", "--no-deps",
            "--disable-pip-version-check", *(str(wheel) for wheel in wheels)
        ], env=pip_env, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if result.returncode:
            raise RuntimeError(result.stderr or result.stdout or "offline pip install failed")
        (path / MARKER).write_text(json.dumps({
            "product": "markdown-publishing-engine", "version": version,
            "wheel_sha256": sha256(ENGINE_WHEEL), "managed_by": "mdpub-release-installer"
        }, indent=2) + "\n", encoding="utf-8")
    except Exception as install_error:
        if created:
            try:
                shutil.rmtree(path)
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                raise RuntimeError(f"{install_error}; partial environment cleanup failed at {path}: {cleanup_error}") from install_error
        raise


def manage(action: str, project_root: Path) -> dict[str, str]:
    version, wheels = verify_release_bundle()
    project = project_root.resolve(strict=True)
    with install_lock(project, ".mdpub-engine.lock"):
        return manage_locked(action, project, version, wheels)


def manage_locked(action: str, project: Path, version: str, wheels: list[Path]) -> dict[str, str]:
    environment = plain_path(project, Path(".mdpub"))
    if action == "doctor":
        ensure_managed(environment)
        launcher = plain_path(environment, mdpub_in(environment).relative_to(environment))
        result = subprocess.run([str(launcher), "doctor", "--format", "json"],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if result.returncode:
            raise RuntimeError(result.stdout or result.stderr or "mdpub doctor failed")
        return {"action": action, "status": "passed", "project": str(project), "result": result.stdout.strip()}

    if action == "install":
        if environment.exists():
            raise FileExistsError(f"Existing .mdpub environment was left untouched: {environment}")
        build_environment(environment, version, wheels)
        return {"action": action, "status": "installed", "project": str(project), "environment": str(environment)}

    if action == "upgrade":
        current = ensure_managed(environment)
        if current.get("version") == version:
            raise ValueError(f"Engine is already at version {version}.")
        backup = backups(project, "upgrade")
        move_with_retry(environment, backup)
        try:
            build_environment(environment, version, wheels)
        except Exception as upgrade_error:
            if os.path.lexists(environment):
                raise RuntimeError(f"Upgrade failed. Previous engine remains at {backup}: {upgrade_error}") from upgrade_error
            move_with_retry(backup, environment)
            raise RuntimeError(f"Upgrade failed. Previous engine restored from {backup}: {upgrade_error}") from upgrade_error
        return {"action": action, "status": "upgraded", "project": str(project), "environment": str(environment), "backup": str(backup)}

    if action == "uninstall":
        current = ensure_managed(environment)
        backup = backups(project, "uninstall")
        move_with_retry(environment, backup)
        return {"action": action, "status": "removed from project", "project": str(project),
                "backup": str(backup), "previous_version": str(current.get("version", "unknown"))}

    raise ValueError(f"Unknown action: {action}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "upgrade", "uninstall", "doctor"))
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        result = manage(args.action, args.project_root)
        print(json.dumps({"schema_version": "1", "kind": "engine-install-result", **result}, ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(json.dumps({"schema_version": "1", "kind": "error", "code": "ENGINE_INSTALL_FAILED",
                          "message": str(exc)}, ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
