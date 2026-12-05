"""Local-only tests for the handoff wrapper. No incident source required."""
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from h17_restoration_package import FILES, SCHEMA, build, digest, tree_id, verify_package
from h17_source_integrity import git_blob_id


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "package"
        self.package.mkdir()
        for name in FILES:
            (self.package / name).write_bytes(b"synthetic content\n")
        self.manifest = self.package / "manifest.json"
        self.manifest.write_text(json.dumps({"schema": SCHEMA, "sha256": {
            name: digest(self.package / name) for name in FILES}}), encoding="utf-8")

    def test_manifest(self):
        self.assertEqual(verify_package(self.package)["files_matching_manifest"], len(FILES))

    def test_modified_file(self):
        (self.package / "timeline.json").write_bytes(b"modified")
        with self.assertRaises(ValueError):
            verify_package(self.package)

    def test_missing_file(self):
        (self.package / "timeline.json").unlink()
        with self.assertRaises(ValueError):
            verify_package(self.package)

    def test_extra_file(self):
        (self.package / "extra").touch()
        with self.assertRaises(ValueError):
            verify_package(self.package)

    def test_symlink(self):
        path = self.package / "timeline.json"
        path.unlink()
        path.symlink_to(self.package / "inventory.json")
        with self.assertRaises(ValueError):
            verify_package(self.package)

    def test_wrong_schema(self):
        self.manifest.write_text('{"schema":"wrong","sha256":{}}', encoding="utf-8")
        with self.assertRaises(ValueError):
            verify_package(self.package)

    def test_existing_destination_untouched(self):
        source = self.root / "source.zip"
        with ZipFile(source, "w") as archive:
            archive.writestr("test", "synthetic")
        before = digest(self.manifest)
        with self.assertRaises(FileExistsError):
            build(source, self.package)
        self.assertEqual(digest(self.manifest), before)

    def test_bad_source_cleans_new_destination(self):
        source = self.root / "source.zip"
        with ZipFile(source, "w") as archive:
            archive.writestr("test", "synthetic")
        target = self.root / "new-package"
        with self.assertRaises(ValueError):
            build(source, target)
        self.assertFalse(target.exists())

    def test_empty_git_tree(self):
        self.assertEqual(tree_id({}).hex(), "4b825dc642cb6eb9a060e54bf8d69288fbee4904")

    def test_blob_tree_changes(self):
        a = {"a/file": git_blob_id(b"one"), "a0": git_blob_id(b"two")}
        b = {"a0": git_blob_id(b"two"), "a/file": git_blob_id(b"one")}
        self.assertEqual(tree_id(a), tree_id(b))
        b["a/file"] = git_blob_id(b"different")
        self.assertNotEqual(tree_id(a), tree_id(b))


if __name__ == "__main__":
    unittest.main()
