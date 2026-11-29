"""Tests for the non-disclosing K08 phrase checker."""
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import h17_check_phrase as checker


class PhraseCheckerTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(
            checker.normalize("  The SEA—looks different!  "),
            "the sea looks different",
        )

    def test_component_is_truncated_to_16_bytes(self):
        component = checker.derive_component("A quiet sea", b"synthetic-test-key")
        self.assertEqual(len(component), 16)

    def test_commitment_match_and_mismatch(self):
        phrase = "A quiet sea"
        nonce = b"synthetic-test-key"
        component = checker.derive_component(phrase, nonce)
        target = hashlib.sha256(component).hexdigest()
        self.assertTrue(checker.matches(phrase, nonce, target))
        self.assertFalse(checker.matches(phrase + " elsewhere", nonce, target))

    def test_cli_never_echoes_phrase_or_component(self):
        phrase = "A quiet sea"
        nonce = b"synthetic-test-key"
        component = checker.derive_component(phrase, nonce)
        target = hashlib.sha256(component).hexdigest()

        with tempfile.TemporaryDirectory() as temp:
            route = Path(temp) / "route.json"
            acceptance = Path(temp) / "acceptance.json"
            route.write_text(
                json.dumps({"K08": {"desk_nonce": nonce.hex()}}),
                encoding="utf-8",
            )
            acceptance.write_text(
                json.dumps({"slot_sha256": {"K08": target}}),
                encoding="utf-8",
            )
            output = io.StringIO()
            with (
                patch.object(checker, "ROUTE", route),
                patch.object(checker, "ACCEPTANCE", acceptance),
                patch.object(sys, "stdin", io.StringIO(phrase)),
                patch.object(sys, "stdout", output),
                patch.object(sys, "argv", ["h17_check_phrase.py", "--json"]),
            ):
                self.assertEqual(checker.main(), 0)

        rendered = output.getvalue()
        self.assertEqual(rendered, '{"slot": "K08", "status": "PASS"}\n')
        self.assertNotIn(phrase, rendered)
        self.assertNotIn(component.hex().upper(), rendered)


if __name__ == "__main__":
    unittest.main()
