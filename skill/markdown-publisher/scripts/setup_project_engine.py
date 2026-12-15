#!/usr/bin/env python3
"""Install a supplied Markdown Publisher engine wheel into a new project-local environment."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path


def setup(wheel: Path, project: Path) -> dict[str, str]:
    project = project.resolve(strict=True)
    environment = project / ".mdpub"
    if environment.exists():
        raise FileExistsError(f"Refusing to replace existing environment: {environment}")

    wheel = wheel.resolve(strict=True)
    if wheel.suffix.lower() != ".whl":
        raise ValueError("Engine package must be a wheel file.")

    created = False
    try:
        environment.mkdir()
        created = True
        venv.EnvBuilder(with_pip=True).create(environment)
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        result = subprocess.run([str(python), "-m", "pip", "install", str(wheel)],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if result.returncode:
            raise RuntimeError(result.stderr or result.stdout or "pip install failed")
        mdpub = environment / ("Scripts/mdpub.exe" if os.name == "nt" else "bin/mdpub")
        return {"schema_version": "1", "kind": "mdpub-project-install", "status": "installed",
                "python": str(python), "mdpub": str(mdpub), "environment": str(environment)}
    except Exception as installation_error:
        if created:
            try:
                shutil.rmtree(environment)
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                raise RuntimeError(
                    f"{installation_error}; could not remove partial environment {environment}: {cleanup_error}"
                ) from installation_error
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--project-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = setup(args.wheel, args.project_root)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"schema_version": "1", "kind": "error", "code": "MDPUB_INSTALL_FAILED",
                          "message": "Could not install the engine wheel into the project-local environment.",
                          "detail": str(exc)}, ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
