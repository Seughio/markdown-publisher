"""Filesystem checks shared by the offline release installers."""
from __future__ import annotations

import stat
from contextlib import contextmanager
from pathlib import Path


def plain_path(base: Path, relative: Path) -> Path:
    """Check every component below a trusted, resolved base."""
    if relative.anchor or ".." in relative.parts or not relative.parts:
        raise ValueError(f"Invalid relative path: {relative}")
    path = base
    for part in relative.parts:
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Refusing a symlink or reparse point: {path}")
    return path


@contextmanager
def install_lock(parent: Path, name: str):
    lock = parent / name
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError(f"Installer lock already exists: {lock}") from exc
    try:
        yield
    finally:
        lock.rmdir()
