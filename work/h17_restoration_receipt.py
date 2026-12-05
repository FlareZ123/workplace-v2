"""Validate a separate, detached Ed25519 restoration receipt in private custody.

This proposed profile does not sign, create, or approve any real receipt.
Use an independently authenticated receiver key pin, manifest pin and transfer
reference. First run the existing receiver package verification. No external
services are contacted. Requires cryptography; use an approved installation.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import hmac
import json
from pathlib import Path
import re
import stat
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SCHEMA = "h17-restoration-receipt/1"
DOMAIN = b"H17-EXPORT06-RESTORATION-RECEIPT-V1\x00"
LIMIT = 4096
FIELDS = {"schema", "manifest_sha256", "transfer_reference", "receiver_reference",
          "received_at_utc", "disposition", "archive_access", "historical_authenticity"}
DISPOSITIONS = {"accepted", "received_with_exceptions", "rejected"}
HEX = re.compile(r"[0-9a-f]{64}")
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def require(pattern, value):
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        raise ValueError("Invalid receipt field or independent input")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate receipt key")
        result[key] = value
    return result


def canonical_receipt(obj):
    """Strict schema, with deterministic ASCII UTF-8 bytes and one final LF."""
    if not isinstance(obj, dict) or set(obj) != FIELDS or obj["schema"] != SCHEMA:
        raise ValueError("Receipt schema mismatch")
    require(HEX, obj["manifest_sha256"])
    require(REF, obj["transfer_reference"])
    require(REF, obj["receiver_reference"])
    when = require(UTC, obj["received_at_utc"])
    dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ")
    if not isinstance(obj["disposition"], str) or obj["disposition"] not in DISPOSITIONS:
        raise ValueError("Invalid disposition")
    if obj["archive_access"] != "not_established" or obj["historical_authenticity"] != "not_established":
        raise ValueError("Receipt exceeds preservation scope")
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def verify_receipt(raw, signature, public_key, *, expected_key_sha256,
                   expected_manifest_sha256, expected_transfer, expected_receiver):
    """Verify signed attestation against independent pins; never establish access."""
    require(HEX, expected_key_sha256)
    require(HEX, expected_manifest_sha256)
    require(REF, expected_transfer)
    require(REF, expected_receiver)
    if len(raw) > LIMIT or len(signature) != 64 or len(public_key) != 32:
        raise ValueError("Unexpected receipt, signature or key size")
    if not hmac.compare_digest(hashlib.sha256(public_key).hexdigest(), expected_key_sha256):
        raise ValueError("Receiver key pin mismatch")
    obj = json.loads(raw.decode("ascii"), object_pairs_hook=unique_object)
    if raw != canonical_receipt(obj):
        raise ValueError("Noncanonical receipt")
    if not hmac.compare_digest(obj["manifest_sha256"], expected_manifest_sha256):
        raise ValueError("Receipt manifest mismatch")
    if obj["transfer_reference"] != expected_transfer or obj["receiver_reference"] != expected_receiver:
        raise ValueError("Receipt transfer or receiver mismatch")
    Ed25519PublicKey.from_public_bytes(public_key).verify(signature, DOMAIN + raw)
    return {"signed_receipt_matches_pins": True, "attested_disposition": obj["disposition"],
            "archive_access": "not_established", "historical_authenticity": "not_established"}


def bounded_read(path, limit):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Nonregular receipt input")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Oversize receipt input")
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipt", type=Path)
    p.add_argument("signature", type=Path)
    p.add_argument("receiver_key", type=Path)
    p.add_argument("--expected-key-sha256", required=True)
    p.add_argument("--expected-manifest-sha256", required=True)
    p.add_argument("--expected-transfer", required=True)
    p.add_argument("--expected-receiver", required=True)
    args = p.parse_args(argv)
    try:
        result = verify_receipt(bounded_read(args.receipt, LIMIT), bounded_read(args.signature, 64),
                                bounded_read(args.receiver_key, 32),
                                expected_key_sha256=args.expected_key_sha256,
                                expected_manifest_sha256=args.expected_manifest_sha256,
                                expected_transfer=args.expected_transfer, expected_receiver=args.expected_receiver)
    except (OSError, ValueError, UnicodeError, InvalidSignature, RecursionError):
        print("Receipt verification failed; no record data emitted.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
