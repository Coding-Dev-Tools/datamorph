"""Redirected CLI JSON must remain parseable and preserve literal data."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from datamorph.converters import get_reader, validate


def run_cli(tmp_path, *args, columns, encoding):
    env = os.environ.copy()
    source = Path(__file__).resolve().parents[1] / "src"
    env.update(
        PYTHONPATH=str(source),
        COLUMNS=str(columns),
        PYTHONUTF8="0" if encoding == "cp1252" else "1",
        PYTHONIOENCODING=encoding,
        NO_COLOR="1",
        TERM="dumb",
    )
    return subprocess.run(
        [sys.executable, "-m", "datamorph", *map(str, args)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding=encoding,
        check=False,
    )


def long_field_names():
    return (
        "column_" + "x" * 150 + " [red]literal[/red]",
        "column_" + "\u00e9\u6f22\U0001f642" * 30 + " [blue]literal[/blue]",
    )


def write_expected_schema(tmp_path):
    schema = [{"name": "expected", "type": "int64"}]
    path = tmp_path / "schema.json"
    path.write_text(json.dumps(schema), encoding="utf-8")
    return path, schema


@pytest.mark.parametrize("columns", [20, 80])
@pytest.mark.parametrize("encoding", ["utf-8", "cp1252"])
def test_validate_malformed_jsonl_json_stdout(tmp_path, columns, encoding):
    path = tmp_path / "input.jsonl"
    path.write_text('{"expected": 1}\n{"expected": ' + " " * 160 + "bad}\n", encoding="utf-8")
    schema_file, schema = write_expected_schema(tmp_path)
    expected = validate(path, expected_schema=schema, strict=True)
    result = run_cli(
        tmp_path, "validate", path, "--schema", schema_file, "--strict", "--json-output",
        columns=columns, encoding=encoding,
    )
    assert result.returncode == 1
    assert not result.stderr
    assert json.loads(result.stdout) == {
        "valid": False,
        "rows_checked": expected.rows_checked,
        "errors": expected.errors,
        "warnings": expected.warnings,
    }


@pytest.mark.parametrize("columns", [20, 80])
@pytest.mark.parametrize("encoding", ["utf-8", "cp1252"])
@pytest.mark.parametrize("valid", [True, False])
def test_validate_long_literal_diagnostics(tmp_path, columns, encoding, valid):
    names = long_field_names()
    path = tmp_path / "input.jsonl"
    row = {"expected": 1 if valid else "not an integer", names[0]: 1, names[1]: 2}
    path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    schema_file, schema = write_expected_schema(tmp_path)
    expected = validate(path, expected_schema=schema, strict=True)
    result = run_cli(
        tmp_path, "validate", path, "--schema", schema_file, "--strict", "--json-output",
        columns=columns, encoding=encoding,
    )
    assert result.returncode == (0 if valid else 1)
    assert not result.stderr
    assert json.loads(result.stdout) == {
        "valid": valid,
        "rows_checked": 1,
        "errors": expected.errors,
        "warnings": expected.warnings,
    }
    assert all(any(name in warning for warning in expected.warnings) for name in names)


@pytest.mark.parametrize("columns", [20, 80])
@pytest.mark.parametrize("encoding", ["utf-8", "cp1252"])
def test_schema_long_literal_field_names(tmp_path, columns, encoding):
    names = long_field_names()
    path = tmp_path / "input.jsonl"
    path.write_text(
        json.dumps({names[0]: 1, names[1]: "text"}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    expected = get_reader("jsonl").infer_schema(path)
    result = run_cli(
        tmp_path, "schema", path, "--json-output", columns=columns, encoding=encoding,
    )
    assert result.returncode == 0
    assert not result.stderr
    parsed = json.loads(result.stdout)
    assert parsed == expected
    assert {field["name"] for field in parsed} == set(names)


@pytest.mark.parametrize("command", ["schema", "validate"])
def test_json_output_preflight_errors_remain_on_stderr(tmp_path, command):
    path = tmp_path / "input.jsonl"
    path.write_text('{"expected": 1}\n', encoding="utf-8")
    args = [command, path, "--json-output"]
    if command == "validate":
        invalid_schema = tmp_path / "broken-schema.json"
        invalid_schema.write_text("{", encoding="utf-8")
        args += ["--schema", invalid_schema]
    else:
        args += ["--format", "unknown"]
    result = run_cli(tmp_path, *args, columns=80, encoding="utf-8")
    assert result.returncode == 1
    assert result.stdout == ""
    assert "ERROR" in result.stderr
    assert "Traceback" not in result.stderr
