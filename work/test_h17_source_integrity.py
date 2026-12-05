"""Synthetic-only regression tests for archive/checkout containment."""
import stat
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

from h17_source_integrity import compare_archive, git_tree_id


class SourceIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "resources"
        (self.root / "evidence").mkdir(parents=True)
        (self.root / "evidence" / "a").write_bytes(b"synthetic-a")
        (self.root / "evidence" / "b").write_bytes(b"synthetic-b")
        (self.base / "outside").write_bytes(b"synthetic-outside")
        self.archive = self.base / "test.zip"

    def make_zip(self, entries):
        with ZipFile(self.archive, "w") as z:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                for name, content in entries:
                    z.writestr(name, content)

    def assert_rejected_before_member_read(self):
        with patch.object(ZipFile, "read", side_effect=AssertionError("member read before validation")):
            with self.assertRaises(ValueError):
                compare_archive(self.archive, self.root)

    def test_valid_summary(self):
        self.make_zip([("evidence/", b""), ("evidence/a", b"synthetic-a"),
                       ("evidence/b", b"changed"), ("evidence/c", b"new")])
        (self.root / "evidence" / "d").write_bytes(b"missing")
        result = compare_archive(self.archive, self.root)
        self.assertEqual(result["unchanged_count"], 1)
        self.assertEqual(result["changed"], ["evidence/b"])
        self.assertEqual(result["new"], ["evidence/c"])
        self.assertEqual(result["missing_relative_to_repository_source"], ["evidence/d"])
        self.assertEqual(result["repository_evidence_git_tree"], git_tree_id(self.root / "evidence").hex())

    def test_traversal_absolute_and_aliases(self):
        for bad in ("../outside", str(self.base / "outside"), "evidence/../outside",
                    "evidence/./a", "evidence//a", "evidence\\a", "C:/outside", "evidence/a\n"):
            with self.subTest(bad=bad):
                self.make_zip([("evidence/a", b"synthetic-a"), (bad, b"synthetic-outside")])
                self.assert_rejected_before_member_read()

    def test_duplicates_and_file_directory_conflicts(self):
        for names in (("evidence/a", "evidence/a"), ("evidence/a", "evidence/a/"),
                      ("evidence/a", "evidence/a/child")):
            with self.subTest(names=names):
                self.make_zip([(n, b"") for n in names])
                self.assert_rejected_before_member_read()

    def test_zip_special_type(self):
        for mode in (stat.S_IFLNK, stat.S_IFIFO, stat.S_IFDIR):
            with self.subTest(mode=mode):
                member = ZipInfo("evidence/link")
                member.create_system = 3
                member.external_attr = (mode | 0o777) << 16
                self.make_zip([(member, b"../outside")])
                self.assert_rejected_before_member_read()

    def test_checkout_file_symlink(self):
        (self.root / "evidence" / "link").symlink_to(self.base / "outside")
        self.make_zip([("evidence/link", b"synthetic-outside")])
        self.assert_rejected_before_member_read()
        with self.assertRaises(ValueError):
            git_tree_id(self.root / "evidence")

    def test_checkout_directory_symlink(self):
        (self.root / "evidence" / "link").symlink_to(self.base, target_is_directory=True)
        self.make_zip([("evidence/link/outside", b"synthetic-outside")])
        self.assert_rejected_before_member_read()

    def test_checkout_root_symlink(self):
        alias = self.base / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        self.make_zip([("evidence/a", b"synthetic-a")])
        with patch.object(ZipFile, "read", side_effect=AssertionError("member read before validation")):
            with self.assertRaises(ValueError):
                compare_archive(self.archive, alias)


if __name__ == "__main__":
    unittest.main()
