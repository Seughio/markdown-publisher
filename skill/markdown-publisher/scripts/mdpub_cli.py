#!/usr/bin/env python3
"""Launch mdpub through an installed executable or an isolated project engine environment."""
from __future__ import annotations

import os
import json
import shutil
import subprocess
import sys
from pathlib import Path


def local_engine(source: Path | None) -> Path | None:
    roots = []
    if source is not None:
        resolved = source.resolve()
        roots.extend((resolved.parent, *resolved.parent.parents))
    roots.extend((Path.cwd(), *Path.cwd().parents))
    visited = set()
    for root in roots:
        if root in visited:
            continue
        visited.add(root)
        candidates = (
            root / ".mdpub" / "Scripts" / "mdpub.exe",
            root / ".mdpub" / "Scripts" / "python.exe",
            root / ".mdpub" / "bin" / "mdpub",
            root / ".mdpub" / "bin" / "python",
        )
        for candidate in candidates:
            if candidate.is_file():
                if candidate.name.lower() in {"python", "python.exe"}:
                    return candidate
                return candidate
    return None


def command_for(arguments: list[str]) -> list[str]:
    configured = os.environ.get("MDPUB_EXECUTABLE")
    if configured:
        return [configured, *arguments]

    found = shutil.which("mdpub")
    if found:
        return [found, *arguments]

    source = next((Path(value) for value in arguments
                   if value.lower().endswith((".md", ".markdown", ".mdown"))), None)
    if source is None:
        source = next((Path(value) for value in arguments
                       if value.lower().endswith(".pdf") and Path(value).is_file()), None)
    isolated = local_engine(source)
    if isolated is not None:
        if isolated.name.lower() in {"python", "python.exe"}:
            return [str(isolated), "-m", "mdpub.cli", *arguments]
        return [str(isolated), *arguments]

    try:
        import mdpub.cli  # noqa: F401
    except ImportError:
        message = ("mdpub was not found. Install the Markdown Publisher engine into a project-local .mdpub environment, "
                   "set MDPUB_EXECUTABLE, or add mdpub to PATH.")
        if "--format" in arguments and "json" in arguments:
            print(json.dumps({"schema_version": "1", "kind": "error", "code": "MDPUB_NOT_FOUND",
                              "message": message, "detail": "", "hint": "See the Skill runtime-setup reference."},
                             ensure_ascii=False, sort_keys=True))
        else:
            print(message, file=sys.stderr)
        return []
    return [sys.executable, "-m", "mdpub.cli", *arguments]


def main() -> int:
    arguments = sys.argv[1:]
    if not arguments or arguments[0] in {"-h", "--help"}:
        print("Usage: python mdpub_cli.py <convert|inspect|check|doctor|profiles> ...")
        return 0 if arguments else 2
    command = command_for(arguments)
    if not command:
        return 127
    try:
        return subprocess.run(command, check=False).returncode
    except OSError as exc:
        if "--format" in arguments and "json" in arguments:
            print(json.dumps({"schema_version": "1", "kind": "error", "code": "MDPUB_LAUNCH_FAILED",
                              "message": "Could not start the mdpub executable.", "detail": str(exc)},
                             ensure_ascii=False, sort_keys=True))
        else:
            print(f"mdpub launcher failed: {exc}", file=sys.stderr)
        return 127


if __name__ == "__main__":
    raise SystemExit(main())
