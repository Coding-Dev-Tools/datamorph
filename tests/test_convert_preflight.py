import json
import subprocess
import sys

import pytest

from datamorph import convert, convert_batch


@pytest.mark.parametrize("extension", ["csv", "parquet", "avro"])
@pytest.mark.parametrize("existing", [True, False])
def test_preflight_error_is_value_not_exception(tmp_path, extension, existing):
    source = tmp_path / "broken.json"
    original = b"[{"
    source.write_bytes(original)
    dest = tmp_path / f"output.{extension}"
    if existing:
        dest.write_bytes(b"previous output")
    result = convert(source, dest)
    assert result.errors
    assert "Conversion failed:" in result.errors[0]
    assert (result.rows_read, result.rows_written) == (0, 0)
    assert source.read_bytes() == original
    if existing:
        assert dest.read_bytes() == b"previous output"
    else:
        assert not dest.exists()


def test_native_cli_preflight_error(tmp_path):
    source = tmp_path / "broken.json"
    source.write_bytes(b"[{")
    dest = tmp_path / "output.csv"
    dest.write_bytes(b"old")
    result = subprocess.run(
        [sys.executable, "-m", "datamorph", "convert", str(source), str(dest)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 1
    assert "Conversion failed:" in result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    assert dest.read_bytes() == b"old"


def test_batch_preflight_failure_keeps_independent_rows(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    dst = tmp_path / "dst"
    (src / "broken.json").write_bytes(b"[{")
    (src / "good.json").write_text(json.dumps([{"name": "ok"}]), encoding="utf-8")
    outcome = convert_batch(src, dst, "json", "csv")
    assert len(outcome.results) == 2
    assert sum(bool(r.errors) for r in outcome.results) == 1
    assert not (dst / "broken.csv").exists()
    assert (dst / "good.csv").read_text().splitlines() == ["name", "ok"]
