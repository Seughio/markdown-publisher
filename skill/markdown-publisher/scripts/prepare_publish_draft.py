#!/usr/bin/env python3
"""Create a same-directory Markdown sidecar without replacing an existing file."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def create(source: Path) -> dict[str, str]:
    source = source.resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in {".md", ".markdown", ".mdown"}:
        raise ValueError("Source must be a Markdown file.")
    base_name = f"{source.stem}.publish-draft"
    candidate = source.with_name(f"{base_name}{source.suffix}")
    sequence = 2
    while candidate.exists():
        candidate = source.with_name(f"{base_name}-{sequence}{source.suffix}")
        sequence += 1

    created = False
    try:
        with source.open("rb") as input_stream:
            with candidate.open("xb") as output_stream:
                created = True
                shutil.copyfileobj(input_stream, output_stream)
    except OSError:
        if created:
            candidate.unlink(missing_ok=True)
        raise

    source_hash = digest(source)
    draft_hash = digest(candidate)
    if source_hash != draft_hash:
        candidate.unlink(missing_ok=True)
        raise ValueError("Source changed while the sidecar was being copied. Retry from the current source.")
    return {
        "schema_version": "1",
        "kind": "publish-draft",
        "source": str(source),
        "source_sha256": source_hash,
        "draft": str(candidate.resolve()),
        "draft_sha256": draft_hash,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(create(args.source), ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"schema_version": "1", "kind": "error", "code": "DRAFT_CREATE_FAILED",
                          "message": "Could not create a protected Markdown sidecar.", "detail": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
