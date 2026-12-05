"""Synthetic-only tests for chronology and output containment."""
import contextlib
import io
import json
from pathlib import Path
import stat
import struct
import tempfile
import unittest
import warnings
from zipfile import ZipFile, ZipInfo
import zlib

import h17_restoration_timeline as t

CANARY = "SYNTHETIC_DO_NOT_EMIT_9b6b"
PDF = "evidence/h17-supplemental-office-files/BX25-08.pdf"


def frame(stamp, good):
    body = struct.pack("<I", stamp) + b"ABCD" * 4
    return body + struct.pack("<I", zlib.crc32(body) ^ (0 if good else 1))


def fixtures():
    d = {name: ("Date: Sat, 03 Oct 2026 10:00:00 +0100\nSubject: " + CANARY + "\n\n" + CANARY).encode() for name in t.MAIL}
    d.update({
        t.INSPECTION: ("header\n2026-10-03T09:00Z " + CANARY + "\n[omitted]\n").encode(),
        t.REGISTER: ("2026-10-03  " + CANARY + "\nScanner retrieval order unknown\n").encode(),
        t.SPOOL: ("# heading\n2026-10-03T09:00:01Z PAYLOAD=" + CANARY + "\n").encode(),
        t.TELEMETRY: (json.dumps({"ts":"2026-10-03T10:00:02+01:00", "value":CANARY}) + "\n").encode(),
        t.TRANSFER: (json.dumps({"kind":"CHUNK", "checkpoint":CANARY}) + "\n" + json.dumps({"kind":"COMMIT", "receipt_utc":"2026-10-03T09:00:03Z", "object":CANARY}) + "\n").encode(),
        t.RECORDER: struct.pack("<8sHHI",b"TRP2DUMP",2,24,2) + frame(100,True) + frame(200,False),
        PDF: b"%PDF-1.7 synthetic canary not a real source",
        "candidate.json": CANARY.encode(),
    })
    return d


class TimelineTests(unittest.TestCase):
    def archive(self, files=None, duplicate=None):
        f = io.BytesIO()
        with ZipFile(f,"w") as z:
            for k,v in (fixtures() if files is None else files).items():
                z.writestr(k,v)
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    z.writestr(duplicate,b"duplicate")
        f.seek(0)
        return f

    def test_precision_custody_and_no_secret_output(self):
        with ZipFile(self.archive()) as z:
            opened = []
            original = z.open
            def tracked(name, *a, **k):
                opened.append(name.filename if isinstance(name, ZipInfo) else name)
                return original(name,*a,**k)
            z.open = tracked
            index = t.collect(z)
        self.assertEqual(set(opened),t.ALLOWED)
        self.assertNotIn(PDF,opened)
        self.assertNotIn("candidate.json",opened)
        self.assertNotIn(CANARY,json.dumps(index))
        self.assertEqual(t.summary(index)["timed"],25)
        self.assertEqual(t.summary(index)["date_only"],1)
        self.assertEqual(t.summary(index)["undated"],2)
        self.assertEqual(index["date_only"][0]["time"],"2026-10-03")
        self.assertTrue(any(r["quality"]=="crc_failed" and r["time"] is None for r in index["undated"]))
        self.assertTrue(any(r["kind"]=="mail_header" and r["time"]=="2026-10-03T09:00:00Z" for r in index["timed"]))
        self.assertTrue(any(r["kind"]=="inspection_entry" and r["precision"]=="minute" for r in index["timed"]))
        self.assertTrue(any(r["kind"]=="dispatch_fragment" and r["quality"]=="payload_integrity_unverified" for r in index["timed"]))

    def test_duplicate_required_member_rejected(self):
        with ZipFile(self.archive(duplicate=t.MAIL[0])) as z:
            with self.assertRaises(ValueError):
                t.collect(z)

    def test_truncated_record_rejected(self):
        d=fixtures(); d[t.RECORDER]=d[t.RECORDER][:-1]
        with ZipFile(self.archive(d)) as z:
            with self.assertRaises(ValueError):
                t.collect(z)

    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            t.utc_time("2026-10-03T09:00:00")

    def test_nonregular_member_rejected(self):
        f=io.BytesIO()
        with ZipFile(f,"w") as z:
            i=ZipInfo(t.MAIL[0]); i.create_system=3; i.external_attr=(stat.S_IFLNK|0o777)<<16
            z.writestr(i,b"target")
        with ZipFile(f) as z:
            with self.assertRaises(ValueError):
                t.read_member(z,t.MAIL[0])

    def test_private_output_is_exclusive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"index.json"
            t.write_private(p,{"sample":True})
            self.assertEqual(stat.S_IMODE(p.stat().st_mode),0o600)
            with self.assertRaises(FileExistsError):
                t.write_private(p,{"sample":False})
            self.assertEqual(json.loads(p.read_text()),{"sample":True})

    def test_malformed_input_cli_does_not_echo(self):
        d=fixtures(); d[t.TELEMETRY]=(CANARY+"\n").encode()
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"fixture.zip"; path.write_bytes(self.archive(d).getvalue())
            out,err=io.StringIO(),io.StringIO()
            with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
                self.assertEqual(t.main([str(path)]),1)
            self.assertEqual(out.getvalue(),"")
            self.assertNotIn(CANARY,err.getvalue())

if __name__ == "__main__":
    unittest.main()
