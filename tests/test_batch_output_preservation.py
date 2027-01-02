import json
import tempfile
import unittest
from pathlib import Path

from datamorph import convert_batch


class BatchOutputPreservation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.source.mkdir()
        self.target.mkdir()

    def collide(self, existing=False):
        (self.source / "same.yaml").write_text("- name: alpha\n", encoding="utf-8")
        (self.source / "same.yml").write_text("- name: beta\n", encoding="utf-8")
        (self.source / "unique.yml").write_text("- name: gamma\n", encoding="utf-8")
        destination = self.target / "same.json"
        if existing:
            destination.write_bytes(b"existing destination")
        results = convert_batch(self.source, self.target, "yaml", "json")
        self.assertEqual(len(results.results), 3)
        self.assertEqual(sum(bool(r.errors) for r in results.results), 2)
        self.assertTrue(all("same output" in r.errors[0] for r in results.results if r.errors))
        if existing:
            self.assertEqual(destination.read_bytes(), b"existing destination")
        else:
            self.assertFalse(destination.exists())
        self.assertEqual(json.loads((self.target / "unique.json").read_text()), [{"name": "gamma"}])
        self.assertEqual((self.source / "same.yaml").read_text(), "- name: alpha\n")
        self.assertEqual((self.source / "same.yml").read_text(), "- name: beta\n")

    def test_collision(self):
        self.collide()

    def test_existing_destination(self):
        self.collide(existing=True)

    def test_matching_stems_in_separate_directories(self):
        for folder, name in [("a", "alpha"), ("b", "beta")]:
            (self.source / folder).mkdir()
            (self.source / folder / "same.yaml").write_text(f"- name: {name}\n")
        results = convert_batch(self.source, self.target, "yaml", "json", recursive=True)
        self.assertEqual(len(results.results), 2)
        self.assertFalse(any(r.errors for r in results.results))
        self.assertEqual(json.loads((self.target / "a" / "same.json").read_text()), [{"name": "alpha"}])
        self.assertEqual(json.loads((self.target / "b" / "same.json").read_text()), [{"name": "beta"}])

if __name__ == "__main__":
    unittest.main(verbosity=2)
