"""Stage an offline installer and emit its ZIP and SHA-256 files."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
DIST = f"markdown-publisher-v{VERSION}"
ENGINE = f"markdown_publishing_engine-{VERSION}-py3-none-any.whl"
DEPENDENCY = "pypdf-6.21.4-py3-none-any.whl"
DEPENDENCY_HASH = "33e4fb41ca352810eb4e9838aa0d82d6888a5f8bf682f43e99cce5faa666255c"
DOCUMENTS = (
    "LICENSE", "THIRD-PARTY-NOTICES.md", "RELEASE-README.md", "RELEASE-README.zh-CN.md",
    "CHANGELOG.md", "SECURITY.md", "CONTRIBUTING.md", "LICENSE-AUDIT.md",
)
DOCS = ("architecture.md", "hosts.md", "installation.md", "known-limits.md",
        "maintenance.md", "README.md", "usage.md")
DIRECTORIES = ("install", "licenses", "samples", "skill")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify_wheel(path: Path) -> None:
    with zipfile.ZipFile(path) as wheel:
        for source in sorted((ROOT / "src/mdpub").rglob("*")):
            if source.is_file() and "__pycache__" not in source.parts:
                if wheel.read(source.relative_to(ROOT / "src").as_posix()) != source.read_bytes():
                    raise ValueError(f"Wheel differs from source: {source.name}")
        dist_info = f"markdown_publishing_engine-{VERSION}.dist-info"
        metadata = wheel.read(f"{dist_info}/METADATA").decode()
        if "License-Expression: MIT AND OFL-1.1\n" not in metadata:
            raise ValueError("Engine wheel must declare MIT and OFL-1.1 in package metadata")
        for source in [ROOT / "LICENSE", ROOT / "THIRD-PARTY-NOTICES.md", *(ROOT / "licenses/third-party").iterdir()]:
            name = source.relative_to(ROOT).as_posix()
            if wheel.read(f"{dist_info}/licenses/{name}") != source.read_bytes():
                raise ValueError(f"Wheel license data differs from source: {name}")


def copy_file(source: Path, target: Path) -> None:
    info = source.lstat()
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise ValueError(f"Linked release input: {source.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def build(wheel: Path, dependency: Path, output: Path) -> Path:
    if wheel.name != ENGINE or dependency.name != DEPENDENCY or sha256(dependency) != DEPENDENCY_HASH:
        raise ValueError("Expected the source-built v0.1.0 wheel and the approved pypdf 6.21.4 wheel")
    verify_wheel(wheel)
    cases = json.loads((ROOT / "samples/samples.json").read_text(encoding="utf-8"))["cases"]
    if len(cases) != 10 or len({(case["profile"], case["layout"]) for case in cases}) != 10:
        raise ValueError("Expected ten distinct Gallery layouts")
    for case in cases:
        for kind in ("source", "pdf", "preview"):
            if sha256(ROOT / "samples" / case[kind]) != case[f"{kind}_sha256"]:
                raise ValueError(f"Gallery {kind} checksum mismatch: {case['name']}")
        fixture = ROOT / "skill/markdown-publisher/references/examples/fixtures" / Path(case["source"]).name
        if sha256(fixture) != case["source_sha256"]:
            raise ValueError(f"Gallery and Skill example differ: {case['name']}")
    stage = output / DIST
    stage.mkdir(parents=True)
    for name in DOCUMENTS:
        target_name = {"RELEASE-README.md": "README.md",
                       "RELEASE-README.zh-CN.md": "README.zh-CN.md"}.get(name, name)
        copy_file(ROOT / name, stage / target_name)
    for name in DOCS:
        copy_file(ROOT / "docs" / name, stage / "docs" / name)
    for name in DIRECTORIES:
        for source in sorted((ROOT / name).rglob("*")):
            if source.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in source.relative_to(ROOT).parts):
                copy_file(source, stage / source.relative_to(ROOT))
    for source in (wheel, dependency):
        copy_file(source, stage / "engine" / source.name)
    write_json(stage / "release.json", {
        "product": "Markdown Publisher", "version": VERSION, "project_license": "MIT",
        "brand_assets": "BRAND.md and docs/brand",
        "engine_distribution": ENGINE, "engine_wheel_sha256": sha256(wheel),
        "python_dependency_wheels": [{"file": DEPENDENCY, "sha256": DEPENDENCY_HASH}],
    })
    files = sorted(path for path in stage.rglob("*") if path.is_file())
    write_json(stage / "SHA256SUMS.json", {
        "schema_version": "1", "version": VERSION, "files": [
            {"path": path.relative_to(stage).as_posix(), "bytes": path.stat().st_size, "sha256": sha256(path)}
            for path in files
        ],
    })
    archive = output / f"{DIST}.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as release:
        for path in sorted([*files, stage / "SHA256SUMS.json"]):
            info = zipfile.ZipInfo(path.relative_to(output).as_posix(), (2026, 12, 14, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            release.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    copy_file(wheel, output / wheel.name)
    (output / "SHA256SUMS").write_text(
        "".join(f"{sha256(path)}  {path.name}\n" for path in (archive, wheel)), encoding="ascii"
    )
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", required=True, type=Path)
    parser.add_argument("--dependency", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(build(args.wheel, args.dependency, args.output))
