import json
from pathlib import Path

from datamorph.converters import CsvReader, convert


def test_csv_whitespace_and_empty_cells(tmp_path: Path):
    source = tmp_path / "source.csv"
    output = tmp_path / "output.json"
    source.write_text('name,description\nCaf\u00e9,"  keep spaces  "\n\u7a7a," "\nEmpty,\n', encoding="utf-8")
    original = source.read_bytes()
    expected = [
        {"name": "Caf\u00e9", "description": "  keep spaces  "},
        {"name": "\u7a7a", "description": " "},
        {"name": "Empty", "description": None},
    ]
    assert list(CsvReader().read_stream(source)) == expected
    result = convert(source, output)
    assert not result.errors and result.rows_written == 3
    assert json.loads(output.read_text(encoding="utf-8")) == expected
    assert source.read_bytes() == original
