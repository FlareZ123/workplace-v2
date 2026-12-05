"""Read-only H-17 export integrity and source-difference check (Python 3 stdlib).

Invoke compare_archive(archive_zip, checkout_resources) from an ordinary Python session.
The JSON summary distinguishes byte-identical records from source additions/changes.
Use a stable, access-controlled checkout; this is not a concurrent-filesystem sandbox.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import stat
from zipfile import ZipFile


EXPECTED_EVIDENCE_GIT_TREE = "0196e2bc6b207b8065f50698273db9581ca3f286"


def git_blob_id(data: bytes) -> bytes:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).digest()


def _regular_children(root: Path) -> list[Path]:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid checkout directory")
    children = list(root.iterdir())
    for child in children:
        mode = child.lstat().st_mode
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            raise ValueError("Checkout contains a non-regular entry")
    return children


def _checkout_files(root: Path) -> dict[str, Path]:
    files = {}
    def visit(directory: Path) -> None:
        for child in _regular_children(directory):
            if child.is_dir():
                visit(child)
            else:
                files[child.relative_to(root).as_posix()] = child
    visit(root)
    return files


def git_tree_id(root: Path) -> bytes:
    entries = bytearray()
    children = sorted(_regular_children(root), key=lambda p: (p.name + ("/" if p.is_dir() else "")).encode("utf-8"))
    for child in children:
        if child.is_dir():
            mode = b"40000"
            object_id = git_tree_id(child)
        else:
            mode = b"100644"
            object_id = git_blob_id(child.read_bytes())
        entries.extend(mode + b" " + child.name.encode("utf-8") + b"\0" + object_id)
    return hashlib.sha1(b"tree " + str(len(entries)).encode("ascii") + b"\0" + entries).digest()


def _archive_members(zip_file: ZipFile) -> dict:
    """Validate all central-directory names/types before reading any member."""
    seen = {}
    for entry in zip_file.infolist():
        name = entry.orig_filename
        is_dir = entry.is_dir()
        canonical = name[:-1] if is_dir else name
        parts = canonical.split("/")
        if (name != entry.filename or "\\" in name or ":" in name
                or any(ord(char) < 32 or ord(char) == 127 for char in name)
                or any(part in ("", ".", "..") for part in parts)):
            raise ValueError("Archive contains an unsafe member name")
        mode = stat.S_IFMT(entry.external_attr >> 16) if entry.create_system == 3 else 0
        if mode not in (0, stat.S_IFDIR if is_dir else stat.S_IFREG):
            raise ValueError("Archive contains a non-regular or inconsistent member type")
        if canonical in seen:
            raise ValueError("Archive contains duplicate member names")
        seen[canonical] = entry
    for name in seen:
        parts = name.split("/")
        for index in range(1, len(parts)):
            parent = seen.get("/".join(parts[:index]))
            if parent is not None and not parent.is_dir():
                raise ValueError("Archive contains a file/directory conflict")
    return {name: entry for name, entry in seen.items() if not entry.is_dir()}


def compare_archive(archive_zip: Path, checkout_resources: Path) -> dict[str, object]:
    with ZipFile(archive_zip) as zip_file:
        source = _archive_members(zip_file)
        checkout = _checkout_files(checkout_resources)
        same, changed, new = [], [], []
        for name, entry in sorted(source.items()):
            repository_file = checkout.get(name)
            if repository_file is None:
                new.append(name)
            elif zip_file.read(entry) == repository_file.read_bytes():
                same.append(name)
            else:
                changed.append(name)
    excluded = {"candidate.json"}
    repo_files = {name for name in checkout
                  if name.split("/", 1)[0] != "work" and name not in excluded}
    missing = sorted(repo_files.difference(source))
    return {
        "zip_sha256": hashlib.sha256(archive_zip.read_bytes()).hexdigest(),
        "unchanged_count": len(same),
        "changed": changed,
        "new": new,
        "missing_relative_to_repository_source": missing,
        "repository_evidence_git_tree": git_tree_id(checkout_resources / "evidence").hex(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_zip", type=Path)
    parser.add_argument("checkout_resources", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare_archive(args.archive_zip, args.checkout_resources), indent=2))
