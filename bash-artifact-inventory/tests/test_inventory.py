import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "inventory.sh"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "build files"
        self.root.mkdir()
        self.manifest = Path(self.temp.name) / "manifest.json"

    def cli(self, *args):
        return subprocess.run(["bash", str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True)

    def snapshot(self):
        result = self.cli("snapshot", self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.manifest.write_text(result.stdout, encoding="utf-8")
        return json.loads(result.stdout)

    def verify(self, code):
        result = self.cli("verify", self.root, self.manifest)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout)

    def test_empty(self):
        self.assertEqual(self.snapshot()["files"], {})
        self.assertTrue(self.verify(0)["match"])

    def test_hash_and_names(self):
        (self.root / "nested").mkdir()
        p = self.root / "nested" / "café file.txt"
        p.write_bytes(b"hello")
        self.assertEqual(self.snapshot()["files"],
                         {"nested/café file.txt": hashlib.sha256(b"hello").hexdigest()})
        self.assertTrue(self.verify(0)["match"])

    def test_deterministic(self):
        (self.root / "b").write_text("b")
        (self.root / "a").write_text("a")
        self.snapshot()
        self.assertEqual(self.cli("snapshot", self.root).stdout, self.manifest.read_text())

    def test_all_drift_types(self):
        (self.root / "keep").write_text("first")
        (self.root / "gone").write_text("gone")
        self.snapshot()
        (self.root / "keep").write_text("other")
        (self.root / "gone").unlink()
        (self.root / "new").write_text("new")
        self.assertEqual(self.verify(1), {"match": False, "added": ["new"],
                                          "removed": ["gone"], "changed": ["keep"]})

    def test_reject_symlink(self):
        (self.root / "link").symlink_to(self.manifest)
        result = self.cli("snapshot", self.root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("symbolic link", result.stderr)

    def test_reject_symlink_directory(self):
        (self.root / "link-dir").symlink_to(self.root, target_is_directory=True)
        self.assertEqual(self.cli("snapshot", self.root).returncode, 2)

    def test_invalid_root(self):
        self.assertEqual(self.cli("snapshot", self.root / "absent").returncode, 2)

    def test_reject_traversal_in_manifest(self):
        self.manifest.write_text(json.dumps({"format": 1, "algorithm": "sha256",
                                              "files": {"../escape": "a" * 64}}))
        self.assertEqual(self.cli("verify", self.root, self.manifest).returncode, 2)

    def test_invalid_manifest_json(self):
        self.manifest.write_text("{")
        self.assertEqual(self.cli("verify", self.root, self.manifest).returncode, 2)

    def test_duplicate_keys(self):
        self.manifest.write_text('{"format":1,"algorithm":"sha256","files":{},"files":{}}')
        self.assertEqual(self.cli("verify", self.root, self.manifest).returncode, 2)

    def test_no_mutation(self):
        p = self.root / "artifact"
        p.write_text("original")
        self.snapshot()
        self.verify(0)
        self.assertEqual(list(self.root.iterdir()), [p])
        self.assertEqual(p.read_text(), "original")


if __name__ == "__main__":
    unittest.main()
