import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from datamorph import convert, convert_batch


class PreserveInput(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)
        self.source = self.root / "data.csv"
        self.original = b"name,count\r\nalpha,1\r\nbeta,2\r\n"
        self.source.write_bytes(self.original)
    def assert_preserved(self, result):
        self.assertEqual(self.source.read_bytes(), self.original)
        self.assertTrue(result.errors)
        self.assertEqual((result.rows_read, result.rows_written), (0,0))
    def test_same_filename(self):
        self.assert_preserved(convert(self.source,self.source))
    def test_hardlink_alias(self):
        alias = self.root / "alias.json"
        os.link(self.source, alias)
        self.assert_preserved(convert(self.source, alias))
        self.assertEqual(alias.read_bytes(), self.original)
    def test_batch_same_directory(self):
        results = convert_batch(self.root, self.root, "csv", "csv")
        self.assertEqual(len(results.results), 1)
        self.assert_preserved(results.results[0])
    def test_symbolic_link_alias(self):
        alias = self.root / "alias.csv"
        try:
            alias.symlink_to(self.source)
        except OSError as exc:
            self.skipTest(str(exc))
        self.assert_preserved(convert(self.source, alias))
        self.assertTrue(alias.is_symlink())

    def test_cli_same_filename(self):
        run = subprocess.run(
            [sys.executable, "-B", "-m", "datamorph", "convert",
             str(self.source), str(self.source)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(self.source.read_bytes(), self.original)
        self.assertEqual(run.returncode, 1)
        self.assertIn("same file", run.stdout + run.stderr)
        self.assertNotIn("Traceback", run.stderr)

    def test_distinct_output(self):
        out=self.root / "out.json"
        result=convert(self.source,out)
        self.assertFalse(result.errors)
        self.assertEqual((result.rows_read,result.rows_written),(2,2))
        self.assertEqual(json.loads(out.read_text()),[{"name":"alpha","count":"1"},{"name":"beta","count":"2"}])
        self.assertEqual(self.source.read_bytes(), self.original)
if __name__=="__main__":
    unittest.main(verbosity=2)
