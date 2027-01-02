"""Regression checks for redirected Windows legacy-code-page output."""

import json
import os
import subprocess
import sys


def run_legacy_cli(*args):
    env = os.environ.copy()
    env.update(PYTHONUTF8="0", PYTHONIOENCODING="cp1252", NO_COLOR="1")
    return subprocess.run(
        [sys.executable, "-m", "datamorph", *map(str, args)],
        env=env,
        capture_output=True,
        text=True,
        encoding="cp1252",
    )


def test_legacy_cli_success_status_after_conversion(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text("value\ntext\n", encoding="ascii")
    target = tmp_path / "output.json"
    result = run_legacy_cli("convert", source, target)
    assert result.returncode == 0, result.stderr
    assert "Converted" in result.stdout
    assert "Traceback" not in result.stderr
    assert json.loads(target.read_text(encoding="utf-8")) == [{"value": "text"}]


def test_legacy_cli_valid_status(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text("value\ntext\n", encoding="ascii")
    result = run_legacy_cli("validate", source)
    assert result.returncode == 0, result.stderr
    assert "VALID" in result.stdout and "1 rows checked" in result.stdout
    assert "Traceback" not in result.stderr


def test_legacy_cli_invalid_status_and_details(tmp_path):
    source = tmp_path / "broken.json"
    source.write_text("[{", encoding="ascii")
    result = run_legacy_cli("validate", source)
    assert result.returncode == 1
    assert "INVALID" in result.stdout and "Errors:" in result.stdout
    assert "Traceback" not in result.stderr
