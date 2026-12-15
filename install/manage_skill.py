#!/usr/bin/env python3
"""Install, upgrade, or remove the bundled Markdown Publisher Skill safely."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from paths import install_lock, plain_path
from verify_release import verified_files


RELEASE_ROOT = Path(__file__).resolve().parents[1]
SKILL_PREFIX = "skill/markdown-publisher/"
MARKER = ".mdpub-release.json"
HOST_PATHS = {
    "codex": {"project": ".agents/skills", "user": ".agents/skills"},
    "claude": {"project": ".claude/skills", "user": ".claude/skills"},
    "gemini": {"project": ".gemini/skills", "user": ".gemini/skills"},
    "workbuddy": {"project": ".codebuddy/skills"},
}


def release_version() -> str:
    return json.loads((RELEASE_ROOT / "release.json").read_text(encoding="utf-8"))["version"]


def verify_release_bundle() -> list[str]:
    files = verified_files(RELEASE_ROOT, {"LICENSE", "release.json", SKILL_PREFIX + "SKILL.md"})
    return sorted(name for name in files if name.startswith(SKILL_PREFIX))


def target_for(host: str, scope: str, project_root: Path) -> Path:
    try:
        relative = HOST_PATHS[host][scope]
    except KeyError as exc:
        if host == "workbuddy" and scope == "user":
            raise ValueError("WorkBuddy user-scope path is managed through its interface. Use project scope or the UI import flow.") from exc
        raise ValueError(f"Unsupported host/scope combination: {host}/{scope}") from exc
    base = (Path.home() if scope == "user" else project_root).resolve(strict=True)
    return plain_path(base, Path(relative) / "markdown-publisher")


def marker_data(directory: Path) -> dict:
    marker = plain_path(directory, Path(MARKER))
    if not marker.is_file():
        raise ValueError(f"Refusing to change an unrecognized Skill directory: {directory}")
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid install marker in {directory}: {exc}") from exc
    if (not isinstance(payload, dict) or payload.get("product") != "markdown-publisher"
            or payload.get("managed_by") != "mdpub-release-installer"):
        raise ValueError(f"Refusing to change an unrecognized Skill directory: {directory}")
    return payload


def backup_name(parent: Path, kind: str) -> Path:
    backups = plain_path(parent, Path(".mdpub-backups"))
    backups.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return backups / f"markdown-publisher-{kind}-{stamp}"


def stage_skill(stage: Path, files: list[str]) -> None:
    stage.mkdir()
    for name in files:
        destination = plain_path(stage, Path(name.removeprefix(SKILL_PREFIX)))
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(plain_path(RELEASE_ROOT, Path(name)), destination)
    shutil.copyfile(RELEASE_ROOT / "LICENSE", stage / "LICENSE")
    with (stage / MARKER).open("x", encoding="utf-8") as marker:
        json.dump({"product": "markdown-publisher", "version": release_version(),
                   "managed_by": "mdpub-release-installer"}, marker, indent=2)


def install(action: str, host: str, scope: str, project_root: Path) -> dict[str, str]:
    files = verify_release_bundle()
    target = target_for(host, scope, project_root)
    parent = target.parent
    if action == "install":
        parent.mkdir(parents=True, exist_ok=True)
    with install_lock(parent, ".mdpub-skill.lock"):
        target = target_for(host, scope, project_root)
        return install_locked(action, host, scope, target, files)


def install_locked(action: str, host: str, scope: str, target: Path, files: list[str]) -> dict[str, str]:
    parent = target.parent
    if action == "install":
        if target.exists():
            raise FileExistsError(f"Target already exists. It was left untouched: {target}")
        with tempfile.TemporaryDirectory(prefix=".mdpub-skill-stage-", dir=parent) as temporary:
            stage = Path(temporary) / "markdown-publisher"
            stage_skill(stage, files)
            stage.rename(target)
        return {"action": action, "status": "installed", "host": host, "scope": scope, "path": str(target)}

    if action in {"upgrade", "uninstall"}:
        current = marker_data(target)
        if action == "upgrade":
            if current.get("version") == release_version():
                raise ValueError(f"Skill is already at version {release_version()}.")
            with tempfile.TemporaryDirectory(prefix=".mdpub-skill-stage-", dir=parent) as temporary:
                stage = Path(temporary) / "markdown-publisher"
                stage_skill(stage, files)
                backup = backup_name(parent, "upgrade")
                target.rename(backup)
                try:
                    stage.rename(target)
                except OSError:
                    backup.rename(target)
                    raise
            return {"action": action, "status": "upgraded", "host": host, "scope": scope,
                    "path": str(target), "backup": str(backup)}

        backup = backup_name(parent, "uninstall")
        target.rename(backup)
        return {"action": action, "status": "removed from discovery", "host": host, "scope": scope,
                "backup": str(backup), "previous_version": str(current.get("version", "unknown"))}

    raise ValueError(f"Unknown action: {action}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "upgrade", "uninstall"))
    parser.add_argument("--host", choices=sorted(HOST_PATHS), required=True)
    parser.add_argument("--scope", choices=("project", "user"), default="project")
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        result = install(args.action, args.host, args.scope, args.project_root)
        print(json.dumps({"schema_version": "1", "kind": "skill-install-result", **result}, ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"schema_version": "1", "kind": "error", "code": "SKILL_INSTALL_FAILED",
                          "message": str(exc)}, ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
