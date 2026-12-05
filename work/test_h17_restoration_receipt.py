"""Source-free controls; ephemeral keys and fictional identifiers only."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import h17_restoration_receipt as receipt


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.pub = self.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        self.obj = {"schema": receipt.SCHEMA, "manifest_sha256": "1" * 64,
                    "transfer_reference": "synthetic-transfer-1", "receiver_reference": "synthetic-receiver",
                    "received_at_utc": "2026-01-01T12:00:00Z", "disposition": "accepted",
                    "archive_access": "not_established", "historical_authenticity": "not_established"}
        self.pins = dict(expected_key_sha256=hashlib.sha256(self.pub).hexdigest(),
                         expected_manifest_sha256="1" * 64, expected_transfer="synthetic-transfer-1",
                         expected_receiver="synthetic-receiver")
        self.raw = receipt.canonical_receipt(self.obj)
        self.sig = self.sign(self.raw)

    def sign(self, raw):
        return self.key.sign(receipt.DOMAIN + raw)

    def verify(self, raw=None, sig=None, pub=None, **pins):
        return receipt.verify_receipt(self.raw if raw is None else raw, self.sig if sig is None else sig,
                                      self.pub if pub is None else pub, **(self.pins | pins))

    def test_valid(self):
        self.assertEqual(self.verify()["attested_disposition"], "accepted")
        self.assertEqual(self.verify()["archive_access"], "not_established")

    def test_altered_disposition(self):
        raw = receipt.canonical_receipt(self.obj | {"disposition": "rejected"})
        with self.assertRaises(InvalidSignature):
            self.verify(raw=raw)
        self.assertEqual(self.verify(raw=raw, sig=self.sign(raw))["attested_disposition"], "rejected")

    def test_untrusted_replacement_key(self):
        other = Ed25519PrivateKey.generate()
        pub = other.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        with self.assertRaises(ValueError):
            self.verify(pub=pub, sig=other.sign(receipt.DOMAIN + self.raw))

    def test_independent_manifest_receiver_transfer(self):
        for field, value in (("expected_manifest_sha256", "2" * 64),
                             ("expected_receiver", "someone-else"), ("expected_transfer", "different-transfer")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.verify(**{field: value})

    def test_wrong_signature_domain(self):
        with self.assertRaises(InvalidSignature):
            self.verify(sig=self.key.sign(self.raw))

    def test_duplicate_and_noncanonical(self):
        for raw in (self.raw.replace(b'"schema":', b'"schema":"duplicate","schema":'),
                    json.dumps(self.obj).encode("ascii")):
            with self.assertRaises(ValueError):
                self.verify(raw=raw, sig=self.sign(raw))

    def test_scope_and_calendar(self):
        for changes in ({"archive_access": "established"}, {"historical_authenticity": "established"},
                        {"received_at_utc": "2026-02-30T00:00:00Z"}, {"disposition": "unknown"}):
            raw = (json.dumps(self.obj | changes, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")
            with self.assertRaises(ValueError):
                self.verify(raw=raw, sig=self.sign(raw))

    def test_sizes_and_malformed_pins(self):
        for kwargs in ({"raw": b"x" * (receipt.LIMIT + 1)}, {"sig": b""}, {"pub": b""},
                       {"expected_key_sha256": "bad"}):
            with self.assertRaises(ValueError):
                self.verify(**kwargs)

    def test_cli_rejects_without_disclosure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [root / name for name in ("receipt", "signature", "key")]
            for path, data in zip(paths, (self.raw, self.sig, self.pub)):
                path.write_bytes(data)
            args = [str(x) for x in paths] + ["--expected-key-sha256", self.pins["expected_key_sha256"],
                    "--expected-manifest-sha256", "2" * 64, "--expected-transfer", self.pins["expected_transfer"],
                    "--expected-receiver", self.pins["expected_receiver"]]
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(receipt.main(args), 1)
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn("synthetic-", err.getvalue())


if __name__ == "__main__":
    unittest.main()
