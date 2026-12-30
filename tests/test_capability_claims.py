"""The shipping help and metadata must describe implemented capabilities."""

import json
import re
from pathlib import Path

from click.testing import CliRunner

from datamorph.cli import cli
from datamorph.converters import supported_formats

FORMATS = {"csv", "json", "jsonl", "yaml", "parquet", "avro"}


def test_help_names_only_registered_formats_and_limits():
    assert set(supported_formats()) == FORMATS
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    output = " ".join(result.output.split())
    assert "Supports CSV, JSON, JSONL, YAML, Parquet, and Avro." in output
    assert "Protobuf conversion is not implemented." in output
    assert "Memory use depends on both input and output formats." in output


def test_formats_reports_streaming_read_and_write_separately():
    result = CliRunner().invoke(cli, ["formats"])
    assert result.exit_code == 0
    assert "Streaming read" in result.output
    assert "Streaming write" in result.output
    rows = {}
    for line in result.output.splitlines():
        cells = [cell.strip() for cell in re.split(r"[|\u2502]", line)[1:-1]]
        if cells and cells[0] in FORMATS:
            rows[cells[0]] = cells[1:]
    assert rows == {
        "avro": ["yes", "yes", "yes", ""],
        "csv": ["yes", "yes", "yes", "yes"],
        "json": ["yes", "yes", "", ""],
        "jsonl": ["yes", "yes", "yes", "yes"],
        "parquet": ["yes", "yes", "yes", ""],
        "yaml": ["yes", "yes", "", ""],
    }


def test_current_marketing_matches_registry_and_documents_buffering():
    root = Path(__file__).resolve().parents[1]
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert not re.search(r"10\s*GB|5\s*GB\+|never OOM|no OOM", readme, re.I)
    assert "**Six formats**: CSV, JSON, JSONL, YAML, Parquet, Avro" in readme
    assert "Protobuf conversion is not implemented" in readme
    assert "JSON and YAML readers load the whole document" in readme
    assert "JSON, YAML, Parquet and Avro writers buffer all rows" in readme
    project = (root / "pyproject.toml").read_text(encoding="utf-8")
    description = next(line for line in project.splitlines() if line.startswith("description = "))
    assert "Protobuf" not in description and "large files" not in description
    npm = json.loads((root / "package.json").read_text(encoding="utf-8"))
    assert "protobuf" not in npm["keywords"]
    assert "stream files" not in npm["description"]
