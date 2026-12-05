"""Read-only export-06 chronology finding aid; no recovery or candidate values.

Default output is aggregate counts. An optional, new mode-0600 JSON file contains
UTC timestamps and source locators only. Keep that file in approved private custody.
No extraction, network, candidate/commitment reads, or PDF member access.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import email.parser
import email.policy
import email.utils
import json
import os
import re
import stat
import struct
import sys
import zlib
from pathlib import Path
from zipfile import ZipFile

MAIL = tuple(f"evidence/mail/{i:02}.eml" for i in range(1, 21))
INSPECTION = "evidence/maintenance/inspection-rounds.log"
REGISTER = "evidence/procedures/document-register.log"
SPOOL = "evidence/print/spool-reconstruction.log"
TELEMETRY = "evidence/telemetry/freeze-export.jsonl"
TRANSFER = "evidence/transfers/transfer-audit.jsonl"
RECORDER = "evidence/recorder/trip-recorder.raw"
ALLOWED = frozenset((*MAIL, INSPECTION, REGISTER, SPOOL, TELEMETRY, TRANSFER, RECORDER))
MAX_MEMBER = 1 << 20
UTC = dt.timezone.utc
ISO_TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})\Z")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")


def utc_time(value: str) -> str:
    if not isinstance(value, str) or not ISO_TIME.fullmatch(value):
        raise ValueError("Invalid timestamp")
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC).isoformat().replace("+00:00", "Z")


def clock_precision(value: str) -> str:
    return "second" if re.search(r"T\d{2}:\d{2}:\d{2}", value) else "minute"


def day(value: str) -> str:
    if not DATE.fullmatch(value):
        raise ValueError("Invalid calendar date")
    return dt.date.fromisoformat(value).isoformat()


def read_member(archive: ZipFile, name: str) -> bytes:
    if name not in ALLOWED:
        raise ValueError("Member not allowed")
    matches = [i for i in archive.infolist() if i.orig_filename == name or i.filename == name]
    if len(matches) != 1:
        raise ValueError("Missing or duplicate required member")
    info = matches[0]
    kind = stat.S_IFMT(info.external_attr >> 16) if info.create_system == 3 else 0
    if info.orig_filename != name or info.filename != name or info.is_dir() or kind not in (0, stat.S_IFREG):
        raise ValueError("Unexpected member type")
    if info.file_size > MAX_MEMBER:
        raise ValueError("Member too large")
    with archive.open(info) as f:
        data = f.read(MAX_MEMBER + 1)
    if len(data) > MAX_MEMBER or len(data) != info.file_size:
        raise ValueError("Member size mismatch")
    return data


def collect(archive: ZipFile) -> dict:
    rows = []
    def add(source, locator, kind, value=None, precision="undated", quality="not_assessed"):
        rows.append(dict(source=source, locator=locator, kind=kind, time=value,
                         precision=precision, quality=quality))

    for name in MAIL:
        # Only header bytes are handed to the parser; no subject, sender or body in output.
        data = read_member(archive, name)
        header = re.split(br"\r?\n\r?\n", data, maxsplit=1)[0]
        msg = email.parser.BytesHeaderParser(policy=email.policy.default).parsebytes(header)
        dates = msg.get_all("Date", [])
        if len(dates) != 1:
            raise ValueError("Missing or duplicate mail date")
        d = email.utils.parsedate_to_datetime(str(dates[0]))
        if d.tzinfo is None or d.utcoffset() is None:
            raise ValueError("Mail date lacks offset")
        add(name, "Date header", "mail_header", d.astimezone(UTC).isoformat().replace("+00:00", "Z"), ("second" if re.search(r"\d{2}:\d{2}:\d{2}", str(dates[0])) else "minute"))

    for n, line in enumerate(read_member(archive, INSPECTION).decode("utf-8").splitlines(), 1):
        if n == 1 or not line or line.startswith("["):
            continue
        stamp = line.split(maxsplit=1)[0]
        add(INSPECTION, n, "inspection_entry", utc_time(stamp), clock_precision(stamp))
    for n, line in enumerate(read_member(archive, REGISTER).decode("utf-8").splitlines(), 1):
        if not line or line.startswith("Scanner retrieval order"):
            continue
        stamp = line.split(maxsplit=1)[0]
        add(REGISTER, n, "document_register_entry", day(stamp), "day")
    for n, line in enumerate(read_member(archive, SPOOL).decode("utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        stamp = line.split(maxsplit=1)[0]
        add(SPOOL, n, "dispatch_fragment", utc_time(stamp), clock_precision(stamp), "payload_integrity_unverified")
    for n, line in enumerate(read_member(archive, TELEMETRY).decode("utf-8").splitlines(), 1):
        item = json.loads(line)
        add(TELEMETRY, n, "telemetry_sample", utc_time(item["ts"]), clock_precision(item["ts"]))
    for n, line in enumerate(read_member(archive, TRANSFER).decode("utf-8").splitlines(), 1):
        item = json.loads(line)
        if item["kind"] == "CHUNK":
            add(TRANSFER, n, "transfer_chunk")
        elif item["kind"] in ("COMMIT", "ABORT"):
            add(TRANSFER, n, "transfer_receipt", utc_time(item["receipt_utc"]), clock_precision(item["receipt_utc"]))
        else:
            raise ValueError("Unexpected transfer kind")

    data = read_member(archive, RECORDER)
    if len(data) < 16:
        raise ValueError("Truncated recorder header")
    magic, version, size, count = struct.unpack_from("<8sHHI", data)
    if (magic, version, size) != (b"TRP2DUMP", 2, 24) or len(data) != 16 + size * count:
        raise ValueError("Recorder framing mismatch")
    for i in range(count):
        off = 16 + i * size
        rec = data[off:off+size]
        expected = struct.unpack_from("<I", rec, 20)[0]
        if zlib.crc32(rec[:20]) != expected:
            # Untrusted timestamp cannot be placed on the chronology.
            add(RECORDER, off, "recorder_record", quality="crc_failed")
        else:
            stamp = struct.unpack_from("<I", rec)[0]
            add(RECORDER, off, "recorder_record", dt.datetime.fromtimestamp(stamp, UTC).isoformat().replace("+00:00", "Z"), "second", "crc_valid")
    timed = [r for r in rows if r["precision"] in ("second", "minute")]
    dated = [r for r in rows if r["precision"] == "day"]
    undated = [r for r in rows if r["precision"] == "undated"]
    # Separate precision groups; date-only rows are not invented midnight events.
    timed.sort(key=lambda r: (r["time"], r["source"], str(r["locator"])))
    dated.sort(key=lambda r: (r["time"], r["source"], str(r["locator"])))
    return {"schema": "h17-restoration-timeline/1", "timed": timed, "date_only": dated, "undated": undated,
            "scope": "Exported record timestamps and locators, not an authenticated incident chronology or access recovery"}


def summary(index: dict) -> dict:
    records = index["timed"] + index["date_only"] + index["undated"]
    return {"schema": index["schema"], "timed": len(index["timed"]), "date_only": len(index["date_only"]),
            "undated": len(index["undated"]), "by_kind": dict(sorted(collections.Counter(r["kind"] for r in records).items())),
            "by_quality": dict(sorted(collections.Counter(r["quality"] for r in records).items()))}


def write_private(path: Path, index: dict) -> None:
    # O_EXCL prevents replacement (including symlinks); parent must be controlled by custodian.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)
        f.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--private-index", type=Path, help="New file in a custodian-controlled private directory")
    args = parser.parse_args(argv)
    try:
        with ZipFile(args.archive) as archive:
            index = collect(archive)
        if args.private_index is not None:
            write_private(args.private_index, index)
        print(json.dumps(summary(index), sort_keys=True))
        return 0
    except Exception:
        # Do not echo source-controlled malformed strings, paths, or exception payloads.
        print("Restoration timeline failed; no record data emitted to stdout.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
