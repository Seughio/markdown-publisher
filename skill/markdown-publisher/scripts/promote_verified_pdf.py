#!/usr/bin/env python3
"""Atomically replace the requested PDF only when final verifier JSON matches it."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def promote(candidate: Path, target: Path, verifier_result: Path, source: Path, draft: Path) -> dict[str, Any]:
    candidate = candidate.resolve(strict=True)
    target = target.resolve()
    verifier_result = verifier_result.resolve(strict=True)
    source = source.resolve(strict=True)
    draft = draft.resolve(strict=True)
    if not candidate.is_file() or candidate == target:
        raise ValueError("Candidate must be an existing PDF path separate from the requested target.")
    if candidate.parent != target.parent:
        raise ValueError("Candidate and target must be in the same directory for atomic replacement.")
    if candidate.suffix.lower() != ".pdf" or target.suffix.lower() != ".pdf":
        raise ValueError("Candidate and target must use the .pdf extension.")
    try:
        result = json.loads(verifier_result.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read final verifier JSON: {exc}") from exc
    if (not isinstance(result, dict) or result.get("schema_version") != "1"
            or result.get("kind") != "semantic-fidelity" or result.get("status") != "passed"):
        raise ValueError("Final verifier result did not pass semantic fidelity checks.")
    coverage = result.get("pdf_text_coverage")
    if not isinstance(coverage, dict) or coverage.get("status") != "passed" or coverage.get("missing_tokens") != 0:
        raise ValueError("Final verifier result has no passing PDF content coverage.")
    if result.get("source_sha256") != sha256(source) or result.get("draft_sha256") != sha256(draft):
        raise ValueError("Source or draft has changed since final verification.")
    expected_hash = coverage.get("pdf_sha256") if isinstance(coverage, dict) else None
    actual_hash = sha256(candidate)
    if not isinstance(expected_hash, str) or expected_hash.lower() != actual_hash:
        raise ValueError("Candidate PDF hash does not match the final verifier result.")

    os.replace(candidate, target)
    return {"schema_version": "1", "kind": "pdf-promotion", "status": "promoted",
            "target": str(target), "pdf_sha256": sha256(target)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--draft", required=True, type=Path)
    parser.add_argument("--verifier-result", required=True, type=Path)
    args = parser.parse_args()
    try:
        payload = promote(args.candidate, args.target, args.verifier_result, args.source, args.draft)
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"schema_version": "1", "kind": "error", "code": "PDF_PROMOTION_REJECTED",
                          "message": "Candidate PDF was not promoted.", "detail": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
