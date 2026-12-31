import json

import pytest

from datamorph.converters import convert


@pytest.mark.parametrize('row', [
    {'metadata': {'category': 'demo'}, 'total': 7},
    {'total': 7, 'metadata': {'category': 'demo'}},
])
def test_mixed_json_object_is_one_row(tmp_path, row):
    source = tmp_path / 'mixed.json'
    source.write_text(json.dumps(row), encoding='utf-8')
    target = tmp_path / 'output.jsonl'
    result = convert(source, target)
    assert not result.errors
    assert result.rows_written == 1
    assert [json.loads(line) for line in target.read_text(encoding='utf-8').splitlines()] == [row]
