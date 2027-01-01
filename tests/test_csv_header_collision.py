"""CSV-header collision regression through the native CLI and reader."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from datamorph.converters import CsvReader, convert


class HeaderCollisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-m", "datamorph", *map(str, args)],
            env={**os.environ, "PYTHONUTF8": "1"},
            capture_output=True, encoding="utf-8", errors="replace",
        )

    def test_cli_rejects_header_without_touching_output(self):
        for header in ("name,name\na,b\n", "name, name\na,b\n", "name,name\n", " , \na,b\n"):
            for extension in ("json", "jsonl", "csv", "parquet", "avro"):
                for existing in (False, True):
                    with self.subTest(header=header, extension=extension, existing=existing):
                        with tempfile.TemporaryDirectory(dir=self.root) as folder:
                            source = Path(folder) / "input.csv"
                            output = Path(folder) / f"output.{extension}"
                            source.write_text(header, encoding="utf-8")
                            before = source.read_bytes()
                            if existing:
                                output.write_bytes(b"preserve")
                            run = self.run_cli("convert", source, output)
                            self.assertEqual(run.returncode, 1)
                            self.assertIn("Duplicate CSV header", run.stdout + run.stderr)
                            self.assertNotIn("Traceback", run.stderr)
                            self.assertEqual(source.read_bytes(), before)
                            if existing:
                                self.assertEqual(output.read_bytes(), b"preserve")
                            else:
                                self.assertFalse(output.exists())

    def test_reader_rejects_exact_trimmed_and_header_only(self):
        for header in ("name,name\na,b\n", "name, name\na,b\n", "name,name\n"):
            with self.subTest(header=header):
                source = self.root / "input.csv"
                source.write_text(header, encoding="utf-8-sig")
                with self.assertRaisesRegex(ValueError, "Duplicate CSV header"):
                    CsvReader().read_all(source)

    def test_schema_and_validate_cli(self):
        source = self.root / "input.csv"
        source.write_text("name, name\na,b\n", encoding="utf-8")
        for command in ("schema", "validate"):
            with self.subTest(command=command):
                run = self.run_cli(command, source)
                self.assertEqual(run.returncode, 1)
                self.assertRegex(run.stdout + run.stderr, r"Duplicate\s+CSV\s+header")
                self.assertNotIn("Traceback", run.stderr)

    def test_custom_delimiter_and_normal_values(self):
        source = self.root / "input.csv"
        output = self.root / "output.json"
        source.write_text("name; name\na;b\n", encoding="utf-8")
        run = self.run_cli("convert", source, output, "--csv-delimiter", ";")
        self.assertEqual(run.returncode, 1)
        self.assertIn("Duplicate CSV header", run.stdout + run.stderr)
        self.assertFalse(output.exists())
        source.write_text("name ; count\n a ; 2 \n", encoding="utf-8-sig")
        run = self.run_cli("convert", source, output, "--csv-delimiter", ";")
        self.assertEqual(run.returncode, 0)
        self.assertEqual(json.loads(output.read_text()), [{"name": " a ", "count": " 2 "}])

    def test_duplicate_header_reports_no_rows(self):
        source = self.root / "input.csv"
        output = self.root / "output.json"
        source.write_text("name,name\na,b\n", encoding="utf-8")
        result = convert(source, output)
        self.assertTrue(result.errors)
        self.assertEqual((result.rows_read, result.rows_written), (0, 0))
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
