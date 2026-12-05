"""Synthetic-only regressions for structured diagnostic and binary redaction."""
import json
import unittest
from h17_redaction import redact_sensitive, redact_by_default


class DiagnosticContainerTests(unittest.TestCase):
    def test_structured_diagnostics_are_opaque(self):
        marker = "SYNTHETIC confidential test text"
        raw = {"error": {"detail": [marker, {marker: marker}]},
               "stderr": [marker], "message": (marker,),
               "exception": ValueError(marker),
               "errors": [{"error": marker, "record_count": 1}],
               "accepted": False}
        result = redact_sensitive(raw)
        for key in ("error", "stderr", "message", "exception"):
            self.assertEqual(result[key], "[redacted diagnostic]")
        self.assertEqual(result["errors"], [{"error": "[redacted diagnostic]", "record_count": 1}])
        self.assertIs(result["accepted"], False)
        self.assertNotIn(marker, json.dumps(result))
        self.assertEqual(raw["stderr"], [marker])

    def test_exception_nested_arguments_do_not_disclose(self):
        marker = "SYNTHETIC private nested argument"

        @redact_by_default
        def fail():
            raise ValueError({"detail": [marker]}, marker)

        with self.assertRaises(ValueError) as caught:
            fail()
        self.assertEqual(str(caught.exception), "[redacted diagnostic]")
        self.assertEqual(caught.exception.args, ("[redacted diagnostic]",))
        self.assertIsNone(caught.exception.__context__)
        with self.assertRaises(ValueError) as revealed:
            fail(reveal=True)
        self.assertIn(marker, str(revealed.exception))

    def test_binary_buffers_are_json_safe_and_report_byte_length(self):
        raw = {"a": bytearray(b"fixture"), "b": memoryview(b"ABCD").cast("H"),
               "c": b"fixture"}
        result = redact_sensitive(raw)
        self.assertEqual(result["a"], {"redacted": True, "byte_length": 7})
        self.assertEqual(result["b"], {"redacted": True, "byte_length": 4})
        self.assertEqual(result["c"], {"redacted": True, "byte_length": 7})
        self.assertNotIn("fixture", json.dumps(result))

    def test_exception_with_nonstandard_constructor_falls_back_safely(self):
        @redact_by_default
        def fail():
            raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "synthetic failure")
        with self.assertRaises(RuntimeError) as caught:
            fail()
        self.assertEqual(str(caught.exception), "[redacted diagnostic]")
        self.assertIsNone(caught.exception.__context__)


if __name__ == "__main__":
    unittest.main()
