"""Source-free receiver tests; no incident records or recovery secrets."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from h17_restoration_receiver import PAYLOADS, SCHEMA, main, verify_received


def sha(data):
    return hashlib.sha256(data).hexdigest()


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.package = Path(self.temp.name) / "package"
        self.package.mkdir()
        for name in PAYLOADS:
            (self.package / name).write_bytes(("synthetic " + name).encode())
        self.manifest = self.package / "manifest.json"
        self.pin = self.seal()

    def seal(self):
        data = {"schema": SCHEMA, "sha256": {
            name: sha((self.package / name).read_bytes()) for name in sorted(PAYLOADS)}}
        self.manifest.write_bytes(json.dumps(data, sort_keys=True).encode())
        return sha(self.manifest.read_bytes())

    def test_correct_external_pin(self):
        result = verify_received(self.package, self.pin.upper())
        self.assertEqual(result["files_matching_manifest"], 5)
        self.assertEqual(result["custodian_acceptance"], "pending_separate_signed_receipt")
        self.assertEqual(result["archive_access"], "not_established")

    def test_substitute_package_and_manifest(self):
        (self.package / "timeline.json").write_bytes(b"substitute")
        attacker_pin = self.seal()
        self.assertNotEqual(attacker_pin, self.pin)
        # Every payload matches the substituted manifest (sender-style check).
        manifest = json.loads(self.manifest.read_bytes())
        self.assertTrue(all(sha((self.package / name).read_bytes()) == digest
                            for name, digest in manifest["sha256"].items()))
        with self.assertRaisesRegex(ValueError, "Independent manifest pin mismatch"):
            verify_received(self.package, self.pin)

    def test_wrong_pin(self):
        with self.assertRaisesRegex(ValueError, "Independent manifest pin mismatch"):
            verify_received(self.package, "0" * 64)

    def test_malformed_pin(self):
        for pin in (None, "", "a" * 63, "z" * 64, "a" * 64 + "\n"):
            with self.subTest(pin=pin), self.assertRaises(ValueError):
                verify_received(self.package, pin)

    def test_missing_cli_pin(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            main([str(self.package)])
        self.assertEqual(exc.exception.code, 2)

    def test_payload_modified_without_reseal(self):
        (self.package / "inventory.json").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Payload digest mismatch"):
            verify_received(self.package, self.pin)

    def test_duplicate_manifest_key_even_with_matching_pin(self):
        raw = b'{"schema":"h17-restoration-package/1","schema":"h17-restoration-package/1","sha256":{}}'
        self.manifest.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "Duplicate manifest key"):
            verify_received(self.package, sha(raw))

    def test_extra_receipt_rejected(self):
        (self.package / "signed-receipt.json").touch()
        with self.assertRaisesRegex(ValueError, "member set"):
            verify_received(self.package, self.pin)

    def test_symlink_rejected(self):
        path = self.package / "timeline.json"
        path.unlink()
        path.symlink_to(self.package / "inventory.json")
        with self.assertRaisesRegex(ValueError, "Non-regular"):
            verify_received(self.package, self.pin)

    def test_cli_no_success_on_wrong_pin(self):
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()) as out:
            rc = main([str(self.package), "--expected-manifest-sha256", "0" * 64])
        self.assertEqual(rc, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("failed", err.getvalue())


if __name__ == "__main__":
    unittest.main()
