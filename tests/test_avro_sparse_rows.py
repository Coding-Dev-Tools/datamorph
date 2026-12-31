import json

import pytest

from datamorph.converters import convert


@pytest.mark.parametrize("rows", [
    [{"id": 1}, {"id": 2, "label": "beta"}],
    [{"id": 1, "label": "alpha"}, {"id": 2}],
    [{"id": 1}, {"id": 2, "label": None}],
])
def test_avro_sparse_rows_preserve_values(tmp_path, rows):
    source = tmp_path / "source.json"
    output = tmp_path / "converted.avro"
    roundtrip = tmp_path / "roundtrip.json"
    source.write_text(json.dumps(rows), encoding="utf-8")
    result = convert(source, output)
    assert not result.errors
    assert result.rows_written == 2
    result = convert(output, roundtrip)
    assert not result.errors
    assert json.loads(roundtrip.read_text(encoding="utf-8")) == [
        {"id": row["id"], "label": row.get("label")} for row in rows
    ]
