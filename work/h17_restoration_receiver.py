"""Verify a sealed export-06 package against an independently supplied pin.

Use only in a stable, access-controlled directory. The expected digest must
come through an independently authenticated custody channel, not the package.
No receipt, signature, archive access, or historical authenticity is inferred.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import stat
import sys

SCHEMA = "h17-restoration-package/1"
PAYLOADS = {"source.zip", "integrity.json", "inventory.json", "timeline.json",
            "receipt.template.json"}
HEX = re.compile(r"[0-9a-fA-F]{64}")
MANIFEST_LIMIT = 16384
FILE_LIMIT = 16 << 20


def valid_digest(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate manifest key")
        obj[key] = value
    return obj


def file_digest(path):
    h = hashlib.sha256()
    count = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            count += len(chunk)
            if count > FILE_LIMIT:
                raise ValueError("Payload exceeds size cap")
            h.update(chunk)
    return h.hexdigest()


def verify_received(directory, expected):
    """Return aggregate checks, never a custody acceptance or signature."""
    if not valid_digest(expected):
        raise ValueError("Expected manifest SHA-256 must be 64 hex digits")
    if not stat.S_ISDIR(directory.lstat().st_mode):
        raise ValueError("Not a regular package directory")
    paths = {p.name: p for p in directory.iterdir()}
    if set(paths) != PAYLOADS | {"manifest.json"}:
        raise ValueError("Package member set mismatch")
    if any(not stat.S_ISREG(p.lstat().st_mode) for p in paths.values()):
        raise ValueError("Non-regular package member")
    # Hash and parse the same bounded byte buffer, never re-read the manifest.
    with paths["manifest.json"].open("rb") as f:
        raw = f.read(MANIFEST_LIMIT + 1)
    if len(raw) > MANIFEST_LIMIT:
        raise ValueError("Manifest exceeds size cap")
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected.lower()):
        raise ValueError("Independent manifest pin mismatch")
    manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(manifest, dict) or set(manifest) != {"schema", "sha256"}
            or manifest["schema"] != SCHEMA or not isinstance(manifest["sha256"], dict)
            or set(manifest["sha256"]) != PAYLOADS
            or not all(valid_digest(v) for v in manifest["sha256"].values())):
        raise ValueError("Invalid manifest schema or digest map")
    for name in sorted(PAYLOADS):
        if not hmac.compare_digest(file_digest(paths[name]), manifest["sha256"][name].lower()):
            raise ValueError("Payload digest mismatch")
    return {"independent_manifest_pin_match": True, "files_matching_manifest": len(PAYLOADS),
            "custodian_acceptance": "pending_separate_signed_receipt",
            "archive_access": "not_established", "historical_authenticity": "not_established"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--expected-manifest-sha256", required=True)
    args = p.parse_args(argv)
    try:
        result = verify_received(args.directory, args.expected_manifest_sha256)
    except (OSError, ValueError, UnicodeError):
        print("Receiver verification failed; no record data emitted.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
