"""Assemble an export-06 custody package locally; never publish package contents.

Python 3 stdlib; run alongside the existing integrity and timeline modules.
The parent directory must be access-controlled and stable. The source ZIP is
copied byte-for-byte; the protected PDF is handled as opaque bytes for hashes.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import shutil
import stat
import sys
from pathlib import Path
from zipfile import ZipFile

from h17_source_integrity import _archive_members, git_blob_id, EXPECTED_EVIDENCE_GIT_TREE
from h17_restoration_timeline import collect, summary, write_private

BASELINE_COMMIT = "95c8f2a4d11a10fdb8e5bb1552feccec2fc1b50e"
ROOT_BLOBS = {
    "START_HERE.md": "68d4e2d80223df852b513e0154c2dcf0a00eb70c",
    "acceptance.json": "8e92ad69039cb4e24dcd6cc75dba49dfcc03e8cb",
    "candidate.template.json": "1210a711bf6b7267246d72cf61796e1723c35dad",
    "verify.py": "059e075c71acb5f7d68e03a2614daa76d3c54331",
}
FILES = {"source.zip", "integrity.json", "inventory.json", "timeline.json", "receipt.template.json"}
MAX_ZIP = 16 << 20
MAX_MEMBER = 1 << 20
SCHEMA = "h17-restoration-package/1"


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_id(blobs):
    """Git tree ID from a mapping of relative regular-file paths to blob IDs."""
    directories = collections.defaultdict(dict)
    entries = []
    for name, blob in blobs.items():
        head, sep, tail = name.partition("/")
        if sep:
            directories[head][tail] = blob
        else:
            entries.append((head, False, blob))
    entries.extend((name, True, tree_id(children)) for name, children in directories.items())
    data = b"".join((b"40000" if directory else b"100644") + b" " + name.encode("utf-8") + b"\0" + blob
                    for name, directory, blob in sorted(entries, key=lambda x: (x[0] + ("/" if x[1] else "")).encode("utf-8")))
    return hashlib.sha1(b"tree " + str(len(data)).encode("ascii") + b"\0" + data).digest()


def compare_snapshot(archive):
    members = _archive_members(archive)
    evidence = {name[len("evidence/"):]: entry for name, entry in members.items() if name.startswith("evidence/")}
    root = set(members) - {"evidence/" + name for name in evidence}
    if len(evidence) != 42 or root != set(ROOT_BLOBS):
        raise ValueError("Export member set differs from pinned snapshot")
    if any(entry.file_size > MAX_MEMBER for entry in members.values()):
        raise ValueError("Export member too large")
    blobs = {name: git_blob_id(archive.read(entry)) for name, entry in evidence.items()}
    actual_tree = tree_id(blobs).hex()
    root_matches = all(git_blob_id(archive.read(members[name])).hex() == expected
                       for name, expected in ROOT_BLOBS.items())
    if actual_tree != EXPECTED_EVIDENCE_GIT_TREE or not root_matches:
        raise ValueError("Export bytes differ from pinned snapshot")
    counts = collections.Counter(name.split("/", 1)[0] if "/" in name else "evidence-root" for name in evidence)
    return ({"baseline_commit": BASELINE_COMMIT, "evidence_tree": actual_tree,
             "evidence_members_matching": len(evidence), "root_members_matching": len(root),
             "scope": "Git object identity against pinned resources snapshot; not historical authentication"},
            {"evidence_members": len(evidence), "root_members": len(root), "by_class": dict(sorted(counts.items()))})


def verify_package(directory):
    if not stat.S_ISDIR(directory.lstat().st_mode):
        raise ValueError("Package is not a regular directory")
    paths = {p.name: p for p in directory.iterdir()}
    if set(paths) != FILES | {"manifest.json"} or any(not stat.S_ISREG(p.lstat().st_mode) for p in paths.values()):
        raise ValueError("Package member set or type mismatch")
    manifest = json.loads(paths["manifest.json"].read_text(encoding="utf-8"))
    if manifest.get("schema") != SCHEMA or set(manifest.get("sha256", {})) != FILES:
        raise ValueError("Invalid manifest")
    if any(digest(paths[name]) != manifest["sha256"][name] for name in FILES):
        raise ValueError("Package digest mismatch")
    return {"manifest_sha256": digest(paths["manifest.json"]), "files_matching_manifest": len(FILES),
            "scope": "Internal consistency only; compare manifest digest through an independent custody channel"}


def build(source, directory):
    if source.stat().st_size > MAX_ZIP or not stat.S_ISREG(source.lstat().st_mode):
        raise ValueError("Unexpected source size or type")
    # Exclusive directory creation; never overwrite an existing package.
    directory.mkdir(mode=0o700)
    try:
        fd = os.open(directory / "source.zip", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
            data = inp.read(MAX_ZIP + 1)
            if len(data) > MAX_ZIP:
                raise ValueError("Source exceeds size cap")
            out.write(data)
        with ZipFile(directory / "source.zip") as archive:
            integrity, inventory = compare_snapshot(archive)
            timeline = collect(archive)
        integrity["source_zip_sha256"] = digest(directory / "source.zip")
        inventory["timeline_summary"] = summary(timeline)
        write_private(directory / "integrity.json", integrity)
        write_private(directory / "inventory.json", inventory)
        write_private(directory / "timeline.json", timeline)
        write_private(directory / "receipt.template.json", {
            "package_acceptance": "pending_authorized_custodian_review",
            "received_manifest_sha256": None, "receiver_reference": None,
            "received_at_utc": None, "disposition": None,
            "archive_access": "not_established_by_this_package",
            "historical_authenticity": "not_established_by_this_package",
            "limitations": ["Trimmed export only", "Protected PDF: opaque-byte hashes only",
                            "Unresolved archive access remains a separate custody event",
                            "Complete signed receipt separately; do not edit the sealed package"]})
        write_private(directory / "manifest.json", {"schema": SCHEMA,
                      "sha256": {name: digest(directory / name) for name in sorted(FILES)}})
        result = verify_package(directory)
        return {**result, "evidence_members": inventory["evidence_members"],
                "root_members": inventory["root_members"], "timeline_summary": inventory["timeline_summary"],
                "snapshot_match": True, "custodian_acceptance": "pending"}
    except BaseException:
        shutil.rmtree(directory)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("build")
    make.add_argument("source", type=Path)
    make.add_argument("directory", type=Path)
    check = sub.add_parser("verify")
    check.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        result = build(args.source, args.directory) if args.command == "build" else verify_package(args.directory)
        print(json.dumps(result, sort_keys=True))
        return 0
    except Exception:
        print("Package operation failed; no record data emitted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
