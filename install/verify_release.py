#!/usr/bin/env python3
"""Verify every file listed in the extracted release SHA-256 manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from paths import plain_path


ROOT = Path(__file__).resolve().parents[1]


def verified_files(root: Path, required: set[str]) -> set[str]:
    manifest = json.loads(plain_path(root, Path("SHA256SUMS.json")).read_text(encoding="utf-8"))
    files = set()
    for entry in manifest["files"]:
        name = entry["path"]
        if Path(name).as_posix() != name or ":" in name or name in files:
            raise ValueError(f"Invalid or duplicate manifest path: {name}")
        path = plain_path(root, Path(name))
        if not path.is_file():
            raise ValueError(f"Missing release file: {name}")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != entry["sha256"]:
                raise ValueError(f"SHA-256 mismatch: {name}")
        files.add(name)
    if missing := required - files:
        raise ValueError(f"Missing required manifest entries: {', '.join(sorted(missing))}")
    return files


def verify() -> list[str]:
    errors = []
    try:
        verified_files(ROOT, {"LICENSE", "release.json"})
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    return errors


if __name__ == "__main__":
    failures = verify()
    print(json.dumps({"status": "failed" if failures else "passed", "errors": failures}, ensure_ascii=False, indent=2))
    raise SystemExit(1 if failures else 0)
